/*
 Qiye-Theideamaker/ViperV4Pro-OpenConfig derivative, noncommercial research.
 Standard stock factory settings plus already implemented W112/W118/W127/W131/W134 identity GET.
 No experimental selector, arbitrary register, reset, RF, bootloader or updater operation.
*/
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Security.Cryptography;
using System.Threading;

namespace OrcusFactory140 {
internal interface IWire : IDisposable {
    string Identity {get;}
    void Send(byte[] q);
    byte[] Read();
}
internal sealed class UnsupportedSetting:IOException { internal UnsupportedSetting():base("Factory command refused"){} }
internal static class FactoryWire {
    internal static readonly int[] Rates={500,1000,2000,4000,8000};
    internal static readonly byte[] RateCodes={2,1,32,64,128};
    internal static readonly byte[] Lods={0x87,1,0x13,0x15,0x17};
    internal static readonly byte[] Flags={4,9,10,11,13,19};
    internal static readonly int[] Sleeps={60,300,600,900,1200,1500};
    internal static readonly string[] FlagNames={"Angle snap","Motion Sync (factory)","Ripple control","Hyper mode","Separate X/Y DPI","Tracking mode (factory)"};
    internal const int W112=0x0112,W118=0x0118,W127=0x0127,W131=0x0131,W134=0x0134;
    internal static bool Known(int s){return s==W112||s==W118||s==W127||s==W131||s==W134;}
    internal static string Version(int s){return s==W112?"W112 / 0x0112":s==W118?"W118 / 0x0118":s==W127?"W127 / 0x0127":s==W134?"W134 / 0x0134":s==W131?"W131 / 0x0131":"Unknown";}
    internal static void Check(bool ok,string reason){if(!ok)throw new IOException(reason);}
    internal static int Rate(byte v){int i=Array.IndexOf(RateCodes,v);if(i>=0)return Rates[i];return v==16?1000:v==8?125:v==4?250:0;}
    internal static byte[] Identity(uint nonce){
        Check(nonce!=0,"Zero nonce");
        var q=new byte[65];q[4]=8;q[5]=1;q[6]=0x96;q[8]=0x7a;
        Buffer.BlockCopy(BitConverter.GetBytes(nonce),0,q,9,4);q[13]=0x4a;q[14]=0x7f;
        return q;
    }
    internal static byte[] Pack(byte g,byte c,byte length,params byte[] data){
        Check(data!=null&&data.Length<=58,"Malformed factory payload");
        var q=new byte[65];q[3]=2;q[4]=length;q[5]=g;q[6]=c;
        Buffer.BlockCopy(data,0,q,7,data.Length);Validate(q);return q;
    }
    static bool Profile(byte p){return p>=1&&p<=3;}
    static bool Bit(byte b){return b==0||b==1;}
    static bool Tail(byte[] q,int used){for(int i=7+used;i<65;i++)if(q[i]!=0)return false;return true;}
    // Defense in depth: exact allowlist on every locally constructed request
    // and again at production transport. No generic command send exposed.
    internal static void Validate(byte[] q){
        Check(q!=null&&q.Length==65,"HID packet size");
        if(q[3]==0){
            Check(q.SequenceEqual(Identity(BitConverter.ToUInt32(q,9))),"Only nonce-bound status page 0 GET allowed");
            return;
        }
        Check(q[0]==0&&q[1]==0&&q[2]==0&&q[3]==2,"Only wired mouse target");
        byte g=q[5],c=q[6],n=q[4],p=q[7];bool ok=false;
        if(g==0){
            if(c==0x85)ok=n==1&&Tail(q,0);
            else if(c==0x83)ok=n==2&&Tail(q,0); // Existing Studio V3 ordinary battery GET, no payload
            else if(c==0x87||c==0x9a)ok=n==3&&Profile(p)&&Tail(q,1);
            else if(c==5)ok=n==1&&Profile(p)&&Tail(q,1);
            else if(c==7)ok=n==3&&Profile(p)&&Sleeps.Contains(q[8]*256+q[9])&&Tail(q,3);
            else if(c==26)ok=n==3&&Profile(p)&&Bit(q[8])&&Bit(q[9])&&Tail(q,3);
        }else if(g==1){
            if(c==0x8f)ok=n==1&&Tail(q,0);
            else if(c==0x81)ok=n==10&&Profile(p)&&q[8]==6&&Tail(q,2);
            else if(c==0x80||c==0x88||c==0x82||c==0x94||Flags.Any(f=>c==f+0x80))ok=n==2&&Profile(p)&&Tail(q,1);
            else if(c==0)ok=n==2&&Profile(p)&&RateCodes.Contains(q[8])&&Tail(q,2);
            else if(c==8)ok=n==2&&Profile(p)&&Lods.Contains(q[8])&&Tail(q,2);
            else if(c==2)ok=n==2&&Profile(p)&&q[8]>=1&&q[8]<=5&&Tail(q,2);
            else if(c==20)ok=n==2&&Profile(p)&&(sbyte)q[8]>=-30&&(sbyte)q[8]<=30&&Tail(q,2);
            else if(Flags.Contains(c))ok=n==2&&Profile(p)&&Bit(q[8])&&Tail(q,2);
            else if(c==1&&n==26&&Profile(p)&&q[8]>=1&&q[8]<=5&&Tail(q,2+4*q[8])){
                ok=true;
                for(int i=0;i<q[8]*2;i++){
                    int v=q[9+2*i]*256+q[10+2*i];if(v<50||v>50000)ok=false;
                }
            }
        }
        Check(ok,"Not a verified ordinary factory command or value");
    }
    // Return 0 only for unrelated/stale response; a matched rejection aborts.
    internal static int DecodeIdentity(byte[] a,byte[] q){
        Validate(q);Check(a!=null&&a.Length==65,"Identity reply length");
        if(BitConverter.ToUInt32(a,9)!=BitConverter.ToUInt32(q,9)||a[13]!=q[13]||a[14]!=q[14])return 0;
        Check(a[0]==0&&a[3]==0&&a.Skip(5).Take(10).SequenceEqual(q.Skip(5).Take(10)),"Identity response header");
        Check((a[1]==161||a[1]==2)&&a[4]==58,"Identity GET rejected or malformed");
        int s=a[15]+256*a[16];Check(Known(s),"Supported W112/W118/W127/W131/W134 diagnostic schema not confirmed");
        uint lo=BitConverter.ToUInt32(a,17),high=BitConverter.ToUInt32(a,21),end=BitConverter.ToUInt32(a,25),meta=BitConverter.ToUInt32(a,49);
        Check((high>>21)==0&&unchecked(end-lo)<=8&&(meta>>24)==0,"Identity status bounds");
        return s;
    }
    internal static byte[] DecodeNative(byte[] a,byte[] q){
        Validate(q);Check(q[3]==2&&a!=null&&a.Length==65,"Factory reply length");
        int p=a[0]==0?1:0;
        if(a[p+4]!=q[5]||a[p+5]!=q[6])return null;
        Check(a[p+2]==2,"Factory response target mismatch");
        if(a[p]==0xa0)return null; // queued/request echo is not a completed acknowledgement
        if(a[p]==0xa2||a[p]==0xa3)throw new UnsupportedSetting();
        if(a[p]!=0xa1&&a[p]!=2)return null;
        int n=a[p+3];Check(n<=58&&p+6+n<=a.Length,"Factory response bounds");
        var d=new byte[n];Buffer.BlockCopy(a,p+6,d,0,n);return d;
    }
}
internal sealed class FactoryState {
    internal int Schema,Profile,Rate,RawRate,Lod,Stage,Sensor,Angle,Sleep,Speed;
    internal string Identity;
    internal int[] X,Y;
    internal bool[] Flags;
    internal bool OnlyRequestedChange(FactoryState after,string field){
        if(field=="profile")return Sensor==after.Sensor;
        var expected=(FactoryState)MemberwiseClone();
        expected.Flags=(bool[])Flags.Clone();
        switch(field){
            case "stage":expected.Stage=after.Stage;break;
            case "rate":expected.RawRate=after.RawRate;expected.Rate=after.Rate;break;
            case "lod":expected.Lod=after.Lod;break;
            case "sleep":expected.Sleep=after.Sleep;break;
            case "speed":expected.Speed=after.Speed;break;
            case "angle":expected.Angle=after.Angle;break;
            case "dpi":expected.X=after.X;expected.Y=after.Y;break;
            default:int i=field[1]-'0';expected.Flags[i]=after.Flags[i];break;
        }
        return expected.Same(after);
    }
    internal bool Same(FactoryState s){
        return s!=null&&Identity==s.Identity&&Schema==s.Schema&&Profile==s.Profile&&RawRate==s.RawRate&&Rate==s.Rate&&
               Lod==s.Lod&&Stage==s.Stage&&Sensor==s.Sensor&&Angle==s.Angle&&Sleep==s.Sleep&&
               Speed==s.Speed&&X.SequenceEqual(s.X)&&Y.SequenceEqual(s.Y)&&Flags.SequenceEqual(s.Flags);
    }
}
// This result deliberately contains no first/status byte and no freshness claim.
internal sealed class BatteryReadout {
    internal readonly int? Percent;
    internal readonly string Note;
    internal BatteryReadout(int? percent,string note){Percent=percent;Note=note;}
}
internal sealed class FactorySession {
    readonly IWire wire;
    readonly Action<int> delay;
    readonly Func<uint> nonceSource;
    OperationGate operation;
    readonly bool externallyOwnedGate;
    readonly HashSet<uint> nonces=new HashSet<uint>();
    internal FactorySession(IWire w,Action<int> d=null,Func<uint> n=null,OperationGate op=null){wire=w;delay=d??Thread.Sleep;nonceSource=n??NewNonce;externallyOwnedGate=op!=null;operation=op??new OperationGate();}
    void CheckActive(){operation.Check();}
    byte[] Poll(){CheckActive();var bytes=wire.Read();CheckActive();return bytes;}
    static uint NewNonce(){var b=new byte[4];using(var r=RandomNumberGenerator.Create())r.GetBytes(b);return BitConverter.ToUInt32(b,0);}
    int Probe(int expected){
        CheckActive();
        uint nonce=0;
        for(int i=0;i<32;i++){uint n=nonceSource();if(n!=0&&nonces.Add(n)){nonce=n;break;}}
        FactoryWire.Check(nonce!=0,"Cannot obtain a fresh identity nonce");
        var q=FactoryWire.Identity(nonce);FactoryWire.Validate(q);CheckActive();wire.Send(q);
        for(int i=0;i<8;i++){
            CheckActive();delay(20);int s=FactoryWire.DecodeIdentity(Poll(),q);
            if(s==0)continue;
            FactoryWire.Check(expected==0||s==expected,"Firmware schema changed; no further commands");
            return s;
        }
        throw new IOException("No current W112/W118/W127/W131/W134 identity response");
    }
    byte[] Call(byte g,byte c,byte n,params byte[] data){
        var q=FactoryWire.Pack(g,c,n,data);
        CheckActive();
        if(c<0x80)operation.AdmitSet();
        CheckActive();wire.Send(q);
        // One send only; polls never resend a lost SET or GET.
        for(int i=0;i<32;i++){CheckActive();delay(20);byte[] d=FactoryWire.DecodeNative(Poll(),q);if(d!=null)return d;}
        throw new IOException("No matching factory response; do not retry a write before readback");
    }
    int Profile(){var d=Call(0,0x85,1);FactoryWire.Check(d.Length==1&&d[0]>=1&&d[0]<=3,"Current profile not confirmed");return d[0];}
    byte PByte(byte p,byte op){var d=Call(1,op,2,p);FactoryWire.Check(d.Length==2&&d[0]==p,"Profile or response length mismatch");return d[1];}
    int OptionalSensor(){
        try{var d=Call(1,0x8f,1);FactoryWire.Check(d.Length==1||d.Length==2,"Sensor response malformed");return d[0];}
        catch(UnsupportedSetting){return -1;}
    }
    int OptionalSleep(byte p){
        try{var d=Call(0,0x87,3,p);FactoryWire.Check(d.Length==3&&d[0]==p,"Sleep profile or length mismatch");return 256*d[1]+d[2];}
        catch(UnsupportedSetting){return -1;}
    }
    int OptionalSpeed(byte p){
        try{var d=Call(0,0x9a,3,p);FactoryWire.Check(d.Length==3&&d[0]==p&&d[1]<=1&&d[2]<=1,"Speed profile or flags malformed");return d[1]+2*d[2];}
        catch(UnsupportedSetting){return -1;}
    }
    // Explicit user-requested ordinary read only; never part of Read()/Change().
    // The old public normal Studio V3 operation is NativeCallTarget(2,0,0x83,2).
    // Cache freshness and the first returned byte are not established.
    internal BatteryReadout ReadBattery(FactoryState expected){
        CheckActive();
        FactoryWire.Check(expected!=null&&FactoryWire.Known(expected.Schema)&&
            !string.IsNullOrEmpty(expected.Identity)&&wire.Identity==expected.Identity,
            "Battery read requires a current matching device snapshot");
        string identity=expected.Identity;
        Probe(expected.Schema);
        CheckActive();FactoryWire.Check(wire.Identity==identity,"Device changed before battery GET");
        BatteryReadout result;
        try {
            var d=Call(0,0x83,2);
            result=d.Length==2&&d[1]<=100
                ?new BatteryReadout((int)d[1],"缓存值，刷新时机未知")
                :new BatteryReadout(null,"回复长度或百分比无效");
        }catch(UnsupportedSetting){
            result=new BatteryReadout(null,"当前设备未提供可用电量");
        }catch(IOException){
            result=new BatteryReadout(null,"电量查询无有效回复");
        }
        // Distinguish an unavailable battery value with a still-verified connection
        // from stale/disconnected snapshots. Never send a second battery request.
        CheckActive();FactoryWire.Check(wire.Identity==identity,"Device changed during battery GET");
        Probe(expected.Schema);
        CheckActive();FactoryWire.Check(wire.Identity==identity,"Device changed after battery GET");
        return result;
    }
    internal FactoryState Read(int expected=0){
        CheckActive();string identity=wire.Identity;FactoryWire.Check(!string.IsNullOrEmpty(identity),"设备标识不可用");
        int schema=Probe(expected);
        byte p=(byte)Profile();
        var s=new FactoryState{Schema=schema,Identity=identity,Profile=p,RawRate=PByte(p,0x80),Lod=PByte(p,0x88),Stage=PByte(p,0x82)};
        s.Rate=FactoryWire.Rate((byte)s.RawRate);
        var d=Call(1,0x81,10,p,6);
        FactoryWire.Check(d.Length>=6&&d[0]==p&&d[1]>=1&&d[1]<=5&&d.Length==2+4*d[1]&&s.Stage>=1&&s.Stage<=d[1],"DPI state not confirmed");
        s.X=new int[d[1]];s.Y=new int[d[1]];
        for(int i=0;i<d[1];i++){
            s.X[i]=256*d[2+4*i]+d[3+4*i];s.Y[i]=256*d[4+4*i]+d[5+4*i];
            FactoryWire.Check(s.X[i]>=1&&s.X[i]<=50000&&s.Y[i]>=1&&s.Y[i]<=50000,"DPI outside decoded range");
        }
        s.Flags=new bool[6];
        for(int i=0;i<6;i++){byte b=PByte(p,(byte)(FactoryWire.Flags[i]+0x80));FactoryWire.Check(b<=1,"Invalid feature flag");s.Flags[i]=b==1;}
        s.Angle=(sbyte)PByte(p,0x94);s.Sensor=OptionalSensor();s.Sleep=OptionalSleep(p);s.Speed=OptionalSpeed(p);
        FactoryWire.Check(Profile()==p,"Profile changed during read");
        Probe(schema);
        CheckActive();FactoryWire.Check(wire.Identity==identity,"读取期间设备标识变化，结果无效");
        return s;
    }
    internal FactoryState Change(FactoryState previous,string field,int value,int[] x=null,int[] y=null){
        if(!externallyOwnedGate)operation=new OperationGate();
        CheckActive();
        FactoryWire.Check(previous!=null&&wire.Identity==previous.Identity,"Device or snapshot changed, read again");
        var before=Read(previous.Schema);
        FactoryWire.Check(before.Same(previous),"Configuration changed; read again before applying");
        var p=(byte)before.Profile;
        byte g=0,c=0,n=0;byte[] data=null;
        switch(field){
            case "profile":FactoryWire.Check(value>=1&&value<=3,"Profile range");g=0;c=5;n=1;data=new[]{(byte)value};break;
            case "rate":int i=Array.IndexOf(FactoryWire.Rates,value);FactoryWire.Check(i>=0,"Only known wired rates");g=1;c=0;n=2;data=new[]{p,FactoryWire.RateCodes[i]};break;
            case "lod":FactoryWire.Check(before.Sensor==4&&value>=0&&value<=255&&FactoryWire.Lods.Contains((byte)value),"LOD requires identified sensor and preset");g=1;c=8;n=2;data=new[]{p,(byte)value};break;
            case "stage":FactoryWire.Check(value>=1&&value<=before.X.Length,"DPI stage range");g=1;c=2;n=2;data=new[]{p,(byte)value};break;
            case "dpi":
                FactoryWire.Check(x!=null&&y!=null&&x.Length==before.X.Length&&y.Length==x.Length,"Preserve existing DPI stage count");
                data=new byte[26];data[0]=p;data[1]=(byte)x.Length;
                for(int j=0;j<x.Length;j++){
                    FactoryWire.Check(x[j]>=50&&x[j]<=50000&&y[j]>=50&&y[j]<=50000&&(before.Flags[4]||x[j]==y[j]),"DPI range or separate X/Y disabled");
                    data[2+j*4]=(byte)(x[j]>>8);data[3+j*4]=(byte)x[j];data[4+j*4]=(byte)(y[j]>>8);data[5+j*4]=(byte)y[j];
                }
                g=1;c=1;n=26;break;
            case "angle":FactoryWire.Check(before.Angle>=-30&&before.Angle<=30&&value>=-30&&value<=30,"Angle range or unknown state");g=1;c=20;n=2;data=new[]{p,(byte)(sbyte)value};break;
            case "sleep":FactoryWire.Check(FactoryWire.Sleeps.Contains(before.Sleep)&&FactoryWire.Sleeps.Contains(value),"Sleep preset not supported");g=0;c=7;n=3;data=new[]{p,(byte)(value>>8),(byte)value};break;
            case "speed":FactoryWire.Check(before.Speed>=0&&value>=0&&value<=3,"Rapid slots unavailable");g=0;c=26;n=3;data=new[]{p,(byte)(value&1),(byte)(value>>1)};break;
            default:
                FactoryWire.Check(field!=null&&field.Length==2&&field[0]=='f'&&field[1]>='0'&&field[1]<='5'&&(value==0||value==1),"Unsupported factory setting");
                g=1;c=FactoryWire.Flags[field[1]-'0'];n=2;data=new[]{p,(byte)value};break;
        }
        // Do not perform a SET for an already-matching value; avoid needless persistence.
        if(Has(before,field,value,x,y)){CheckActive();return before;}
        // Fresh schema barrier immediately before one SET. Native SET itself does not
        // have a nonce. The full state reread is required; never resend on error.
        Probe(before.Schema);
        FactoryWire.Check(Profile()==before.Profile&&wire.Identity==before.Identity,"Profile or device changed before write");
        Call(g,c,n,data);CheckActive();delay(120);CheckActive();
        var after=Read(before.Schema);
        FactoryWire.Check(after.Profile==(field=="profile"?value:before.Profile)&&after.Identity==before.Identity&&
                          Has(after,field,value,x,y),"Requested value not verified; read current state, no automatic retry");
        if(field=="rate")FactoryWire.Check(after.RawRate==data[1],"回报率显示相同，但原始码与本次请求不符。请重新读取。");
        FactoryWire.Check(before.OnlyRequestedChange(after,field),"其他读回字段发生变化，请重新读取并检查。");
        CheckActive();return after;
    }
    static bool Has(FactoryState s,string f,int v,int[] x,int[] y){
        switch(f){case "profile":return s.Profile==v;case "rate":return s.Rate==v;case "lod":return s.Lod==v;
            case "stage":return s.Stage==v;case "dpi":return s.X.SequenceEqual(x)&&s.Y.SequenceEqual(y);case "angle":return s.Angle==v;
            case "sleep":return s.Sleep==v;case "speed":return s.Speed==v;default:return s.Flags[f[1]-'0']==(v==1);}
    }
}
}
