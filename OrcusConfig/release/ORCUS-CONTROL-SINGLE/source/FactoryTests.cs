using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Windows.Forms;

namespace OrcusFactory140 {
internal sealed class FactoryMock:IWire {
    internal int Schema,Profile=2,Rate=64,Lod=0x87,Stage=2,Sensor=4,Angle=0,Sleep=300,Speed=0,Writes,Requests,Polls,IdentityGets;
    internal int[] X={400,800,1600},Y={400,800,1600};
    internal bool[] Flags=new bool[6];
    internal bool DropSetAck,IgnoreWrite,WrongTarget,BadIdentityNonce,RejectIdentity,OtherSchemaAfterWrite,BadOptional,ToggleProfileDuringRead,QueueNativeEcho;
    internal bool IsSet,AltCode,Drift,WrongSleep,SensorIo,CorruptSpeed;
    internal int CurrentReads,ProfileReads;
    public string Identity {get;set;}
    readonly byte[] fixture;
    byte[] response,request;
    internal FactoryMock(int schema=FactoryWire.W112){
        Schema=schema;Identity="mock device path";
        string name=schema==FactoryWire.W134?"W134-mock.bin":schema==FactoryWire.W131?"W131-mock.bin":schema==FactoryWire.W127?"W127-mock.bin":schema==FactoryWire.W118?"W118-mock.bin":"W112-mock.bin";
        using(var stream=typeof(FactoryMock).Assembly.GetManifestResourceStream(name)){
            if(stream==null||stream.Length!=64)throw new IOException("Embedded ordinary mock fixture missing: "+name);
            using(var memory=new MemoryStream()){stream.CopyTo(memory);fixture=memory.ToArray();}
        }
    }
    public void Dispose(){}
    byte[] Ack(byte[] q,params byte[] payload){
        var a=new byte[65];
        // Exercise existing native decoder's two HID framing forms.
        int p=Requests%2;
        a[p]=0xa1;a[p+2]=(byte)(WrongTarget?3:2);a[p+3]=(byte)payload.Length;a[p+4]=q[5];a[p+5]=q[6];
        Buffer.BlockCopy(payload,0,a,p+6,payload.Length);return a;
    }
    byte[] Reject(byte[] q) {var a=Ack(q);a[a[0]==0?1:0]=0xa3;return a;}
    public void Send(byte[] q){
        FactoryWire.Validate(q);Requests++;CurrentReads=0;request=(byte[])q.Clone();
        if(q[3]==0){
            IsSet=false;IdentityGets++;
            response=new byte[65];Buffer.BlockCopy(fixture,0,response,1,64);response[1]=0xa1;
            Buffer.BlockCopy(q,9,response,9,6);response[15]=(byte)Schema;response[16]=(byte)(Schema>>8);
            if(BadIdentityNonce)response[9]^=0x40;
            if(RejectIdentity){response[1]=0xa3;response[4]=0;}
            return;
        }
        byte g=q[5],c=q[6],p=q[7];IsSet=c<128;
        if(!IsSet){
            if(g==0&&c==0x85){ProfileReads++;if(ToggleProfileDuringRead&&ProfileReads==2)Profile=Profile==2?1:2;response=Ack(q,(byte)Profile);return;}
            if(g==1&&c==0x8f){if(SensorIo)throw new IOException("sensor read failed");response=BadOptional?Reject(q):Ack(q,(byte)Sensor,0);return;}
            if(p!=Profile)throw new Exception("non-active profile mock request");
            if(g==0&&c==0x87){if(WrongSleep)p=0;response=BadOptional?Reject(q):Ack(q,p,(byte)(Sleep>>8),(byte)Sleep);return;}
            if(g==0&&c==0x9a){if(CorruptSpeed){response=Ack(q,p,0,2);return;}response=BadOptional?Reject(q):Ack(q,p,(byte)(Speed&1),(byte)(Speed>>1));return;}
            if(g==1&&c==0x80){response=Ack(q,p,(byte)Rate);return;}
            if(g==1&&c==0x88){response=Ack(q,p,(byte)Lod);return;}
            if(g==1&&c==0x82){response=Ack(q,p,(byte)Stage);return;}
            if(g==1&&c==0x94){response=Ack(q,p,(byte)(sbyte)Angle);return;}
            if(g==1&&c==0x81){
                var d=new byte[2+4*X.Length];d[0]=p;d[1]=(byte)X.Length;
                for(int i=0;i<X.Length;i++){d[2+i*4]=(byte)(X[i]>>8);d[3+i*4]=(byte)X[i];d[4+i*4]=(byte)(Y[i]>>8);d[5+i*4]=(byte)Y[i];}
                response=Ack(q,d);return;
            }
            int f=Array.IndexOf(FactoryWire.Flags,(byte)(c-0x80));
            if(g==1&&f>=0){response=Ack(q,p,(byte)(Flags[f]?1:0));return;}
            throw new Exception("Unknown mock read");
        }
        Writes++;
        if(!IgnoreWrite) {
            if(g==0&&c==5)Profile=p;
            else {
                if(p!=Profile)throw new Exception("non-active profile mock write");
                if(g==0&&c==7)Sleep=q[8]*256+q[9];
                else if(g==0&&c==26)Speed=q[8]+q[9]*2;
                else if(g==1&&c==0)Rate=q[8];
                else if(g==1&&c==2)Stage=q[8];
                else if(g==1&&c==8)Lod=q[8];
                else if(g==1&&c==20)Angle=(sbyte)q[8];
                else if(g==1&&c==1){
                    if(q[8]!=X.Length)throw new Exception("DPI count differs");
                    for(int i=0;i<X.Length;i++){X[i]=q[9+i*4]*256+q[10+i*4];Y[i]=q[11+i*4]*256+q[12+i*4];}
                }else{
                    int k=Array.IndexOf(FactoryWire.Flags,c);
                    if(g!=1||k<0)throw new Exception("Unexpected mock write");
                    Flags[k]=q[8]==1;
                }
            }
        }
        if(AltCode)Rate=16;
        if(Drift)Stage=1;
        if(OtherSchemaAfterWrite)Schema=0x0108;
        response=Ack(q,p,q[8]);
    }
    public byte[] Read(){
        Polls++;CurrentReads++;
        if(DropSetAck&&IsSet)return new byte[65];
        if(QueueNativeEcho&&request[3]==2&&CurrentReads==1){
            var a=(byte[])response.Clone();a[a[0]==0?1:0]=0xa0;return a;
        }
        return (byte[])response.Clone();
    }
}
internal static class FactoryTests {
    static int count;
    static void Assert(bool yes,string name){if(!yes)throw new Exception(name);count++;}
    static void Refuse(Action a,string name){bool bad=false;try{a();}catch(IOException){bad=true;}Assert(bad,name);}
    static FactorySession Session(FactoryMock m){uint n=0;return new FactorySession(m,_=>{},()=>++n);}
    internal static FactoryState Fixture(){var m=new FactoryMock();return Session(m).Read();}
    internal static string Run(){
        count=0;
        foreach(int schema in new[]{FactoryWire.W112,FactoryWire.W118,FactoryWire.W127,FactoryWire.W131,FactoryWire.W134}){
            foreach(var bad in new[]{new FactoryMock(schema){SensorIo=true},new FactoryMock(schema){CorruptSpeed=true},new FactoryMock(schema){WrongSleep=true}}){
                Refuse(()=>Session(bad).Read(),"optional corruption must abort");
                Assert(bad.Writes==0,"no writes after corrupt optional read");
            }
            var alt=new FactoryMock(schema){Rate=1};var altSession=Session(alt);var old=altSession.Read();alt.Rate=16;
            Refuse(()=>altSession.Change(old,"stage",1),"different raw rate with same display");
            Assert(alt.Writes==0,"rate drift must not write");
            var alias=new FactoryMock(schema){AltCode=true};var altWire=Session(alias);var orig=altWire.Read();
            Refuse(()=>altWire.Change(orig,"rate",1000),"readback alias differs from actual request");
            Assert(alias.Writes==1,"rate mismatch never auto-retries");
            var mixed=new FactoryMock(schema){Drift=true};var session=Session(mixed);var snapshot=session.Read();
            Refuse(()=>session.Change(snapshot,"rate",2000),"unexpected active stage change");
            Assert(mixed.Writes==1,"no retry after unrelated change");
            var m=new FactoryMock(schema);var f=Session(m);var s=f.Read();
            Assert(s.Schema==schema&&s.Profile==2&&s.Rate==4000&&s.Lod==0x87&&s.X[1]==800&&s.Sensor==4,"version and factory read");
            Assert(m.Writes==0&&m.IdentityGets==2,"no automatic setting writes");
            int before=m.Writes;
            s=f.Change(s,"rate",4000);
            Assert(m.Writes==before,"no-op set does not write");
            foreach(int r in FactoryWire.Rates){s=f.Change(s,"rate",r);Assert(s.Rate==r,"five native rates");}
            foreach(byte l in FactoryWire.Lods){s=f.Change(s,"lod",l);Assert(s.Lod==l,"five LOD codes");}
            s=f.Change(s,"stage",3);Assert(s.Stage==3,"stage");
            s=f.Change(s,"dpi",0,new[]{50,1000,50000},new[]{50,1000,50000});
            Assert(s.X.SequenceEqual(new[]{50,1000,50000})&&s.Stage==3,"DPI boundary readback");
            int n=m.Writes;
            Refuse(()=>f.Change(s,"dpi",0,new[]{800},new[]{800}),"cannot change DPI stage count");
            Refuse(()=>f.Change(s,"dpi",0,new[]{50,1000,50000},new[]{50,900,50000}),"XY disabled");
            Refuse(()=>f.Change(s,"rate",125),"125 Hz unsupported");
            Refuse(()=>f.Change(s,"lod",2),"unknown LOD");
            Refuse(()=>f.Change(s,"reset",0),"reset omitted");
            Refuse(()=>f.Change(s,"SensorLock",1),"experiment omitted");
            Assert(m.Writes==n,"rejected values not sent");
            s=f.Change(s,"f4",1);s=f.Change(s,"dpi",0,new[]{400,1100,1600},new[]{400,980,1600});
            Assert(s.X[1]==1100&&s.Y[1]==980,"independent XY");
            foreach(int i in new[]{0,1,2,3,5}){s=f.Change(s,"f"+i,1);Assert(s.Flags[i],"native flags");}
            foreach(int v in new[]{-30,0,30}){s=f.Change(s,"angle",v);Assert(s.Angle==v,"angle signed");}
            foreach(int v in FactoryWire.Sleeps){s=f.Change(s,"sleep",v);Assert(s.Sleep==v,"sleep preset");}
            foreach(int v in new[]{3,2,1,0}){s=f.Change(s,"speed",v);Assert(s.Speed==v,"native rapid slots");}
            s=f.Change(s,"profile",3);Assert(s.Profile==3,"profile switch");
            m.Stage=1;n=m.Writes;Refuse(()=>f.Change(s,"rate",1000),"external state changed");Assert(m.Writes==n,"stale no write");
            s=f.Read();m.Identity="another mock path";Refuse(()=>f.Change(s,"rate",1000),"different physical path");Assert(m.Writes==n,"different path no write");
        }
        {
            var m=new FactoryMock();var f=Session(m);var s=f.Read();m.DropSetAck=true;
            int n=m.Writes;Refuse(()=>f.Change(s,"rate",2000),"lost SET ACK");Assert(m.Writes==n+1&&m.Rate==32,"lost ACK never resends even if device applied");
        }
        {
            var m=new FactoryMock();var f=Session(m);var s=f.Read();m.IgnoreWrite=true;
            Refuse(()=>f.Change(s,"rate",2000),"readback wrong");Assert(m.Writes==1,"wrong readback no retry");
        }
        {
            var m=new FactoryMock();var f=Session(m);var s=f.Read();m.OtherSchemaAfterWrite=true;
            Refuse(()=>f.Change(s,"rate",2000),"schema changed after write");Assert(m.Writes==1,"schema drift no retry");
        }
        foreach(int schema in new[]{0x0108,0x0113,0x1234}){
            var m=new FactoryMock();m.Schema=schema;Refuse(()=>Session(m).Read(),"unknown schema refused");
            Assert(m.Requests==1&&m.Writes==0,"no native requests with unknown schema");
        }
        {
            var m=new FactoryMock{BadIdentityNonce=true};Refuse(()=>Session(m).Read(),"stale nonce");
            Assert(m.Requests==1&&m.Polls==8&&m.Writes==0,"bounded nonce retry");
            m=new FactoryMock{RejectIdentity=true};Refuse(()=>Session(m).Read(),"negative identity response");Assert(m.Writes==0,"rejected status no write");
        }
        {
            var m=new FactoryMock{WrongTarget=true};Refuse(()=>Session(m).Read(),"wrong factory target refused");Assert(m.Writes==0,"wrong target no writes");
            m=new FactoryMock{QueueNativeEcho=true};var s=Session(m).Read();Assert(s.Profile==2&&m.Writes==0,"queued A0 not accepted; only actual completion");
        }
        {
            var m=new FactoryMock{BadOptional=true};var f=Session(m);var s=f.Read();
            Assert(s.Sensor==-1&&s.Sleep==-1&&s.Speed==-1,"unavailable optional reads preserved");
            Refuse(()=>f.Change(s,"lod",1),"unknown sensor LOD denied");Refuse(()=>f.Change(s,"sleep",600),"unknown sleep denied");Refuse(()=>f.Change(s,"speed",3),"unknown speed denied");
            Assert(m.Writes==0,"optional fields not written");
        }
        {
            var m=new FactoryMock{ToggleProfileDuringRead=true};Refuse(()=>Session(m).Read(),"profile changed during read");
            Assert(m.Writes==0,"profile read drift no setting writes");
        }
        // Packet allowlist includes only known stock operations and ID GET page 0.
        foreach(byte c in new byte[]{0x16,0x96,0x55,0xfe}){
            Refuse(()=>FactoryWire.Pack(1,c,2,2,0x56),"no experimental or unknown command");
        }
        Refuse(()=>FactoryWire.Pack(0,13,1,2),"no factory reset");
        Refuse(()=>FactoryWire.Pack(1,0,2,2,16),"no undocumented rate selector");
        Refuse(()=>FactoryWire.Pack(1,8,2,2,2),"no unknown LOD selector");
        var q=FactoryWire.Pack(1,0,2,2,128);q[3]=1;Refuse(()=>FactoryWire.Validate(q),"no receiver target");
        q=FactoryWire.Identity(0x12345678);q[13]=0x4b;Refuse(()=>FactoryWire.Validate(q),"no diagnostic route page");
        q=FactoryWire.Identity(0x12345678);q[13]=0x4c;Refuse(()=>FactoryWire.Validate(q),"no diagnostic sample page");
        q=FactoryWire.Pack(1,0,2,2,128);q[40]=1;Refuse(()=>FactoryWire.Validate(q),"nonzero unrecognized padding");
        FactoryForm.TestPreview(Fixture(),null);Assert(true,"UI disconnected/loaded/stale mocked gates");
        return "PASS "+count+" assertions; exact W112/W118/W127/W131/W134 diagnostic fixtures, known native setting mock round trips, stale/no-op/unknown schema/target/queued ACK/missing ACK/readback mismatch, exact whitelist, UI gating. No real HID or device operation.";
    }
}
internal static class Program {
    [STAThread]static int Main(string[] args){
        Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
        try{
            if(args.Length==2&&args[0]=="--test"){File.WriteAllText(args[1],FactoryTests.Run()+"\n"+W140Tests.Run()+"\n"+BatteryTests.Run()+"\n"+SingleTests.Run()+"\n");return 0;}
            if(args.Length==2&&args[0]=="--preview"){FactoryForm.TestPreview(FactoryTests.Fixture(),args[1]);return 0;}
            if(args.Length==2&&args[0]=="--startup-test"){File.WriteAllText(args[1],SingleTests.Startup()+"\n");return 0;}
            if(args.Length!=0)return 2;
            Application.Run(new FactoryForm());return 0;
        }catch(Exception e){if(args.Length==2)File.WriteAllText(args[1]+".error",e.ToString());else if(args.Length==0)MessageBox.Show("ORCUS Control 无法启动。请确认 Windows .NET Framework 4.8 可用。\n"+e.Message,"ORCUS Control",MessageBoxButtons.OK,MessageBoxIcon.Error);return 1;}
    }
}
}

