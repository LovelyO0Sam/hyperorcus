// ORCUS H20 factory settings; new protocol observed in LAMZU public Aurora model table/UI.
// Independent implementation for the ORCUS wired app collection only.
// Non-commercial derivative, Qiye-Theideamaker / ViperV4Pro-OpenConfig (LICENSE).
using System;
using System.IO;
using System.Threading;
using System.Linq;

namespace OrcusConfig {
internal partial class Orcus {
    public sealed class NativeSnapshot {
        public int Profile, Poll, Lod, Stage, Sensor, Angle, Sleep, Speed;
        public bool ViaReceiver;
        public int[] X,Y;
        public bool[] Flags;
        public bool Same(NativeSnapshot v){
            return v!=null && Profile==v.Profile && Poll==v.Poll && Lod==v.Lod && Stage==v.Stage && Sensor==v.Sensor &&
                Angle==v.Angle && Sleep==v.Sleep && Speed==v.Speed && ViaReceiver==v.ViaReceiver && X.SequenceEqual(v.X) && Y.SequenceEqual(v.Y) && Flags.SequenceEqual(v.Flags);
        }
    }
    internal static readonly int[] NativeRates={500,1000,2000,4000,8000};
    internal static readonly byte[] NativeRateCodes={2,1,32,64,128};
    internal static readonly byte[] NativeLodCodes={0x87,1,0x13,0x15,0x17};
    internal static readonly byte[] NativeFlagOps={4,9,10,11,13,19};
    internal static int NativeHz(byte code){
        if(code==16)return 1000;int p=Array.IndexOf(NativeRateCodes,code);
        if(p>=0)return NativeRates[p];
        if(code==8)return 125;if(code==4)return 250;return 0;
    }
    internal static byte[] NativePacket(byte group,byte command,byte length,byte[] data,byte target=2){
        Check(data!=null && data.Length<=58 && length<=58 && group<=1,"无效原厂报告");
        var report=new byte[65];report[3]=target;report[4]=length;report[5]=group;report[6]=command;
        Array.Copy(data,0,report,7,data.Length);return report;
    }
    internal static byte[] NativeDecode(byte[] response,byte group,byte cmd,int target=-1){
        if(response==null || response.Length!=65)return null;
        int p=response[0]==0?1:0;
        if(response[p+4]!=group || response[p+5]!=cmd || (target>=0 && response[p+2]!=target))return null;
        if(group==1 && cmd==0x16 && (response[p]==0xa2 || response[p]==0xa3))
            throw new IOException("实验请求被固件拒绝。请核对连接方式、8000 Hz、传感器就绪状态和实验状态。");
        Check(response[p]!=0xa2 && response[p]!=0xa3,"原厂配置接口拒绝该命令。");
        // Accept raw A0 only for a complete, versioned experimental session.
        if(response[p]==0xa0){
            if(group!=1 || (cmd!=0x16 && cmd!=0x96) || response[p+3]!=50 ||
               response[p+6]!=0 || response[p+7]!=0x56 ||
               (response[p+24]<49 || response[p+24]>63))return null;
        }else if(response[p]!=0xa1 && response[p]!=2)return null;
        int count=response[p+3];
        Check(count<=58 && p+6+count<=response.Length,"原厂回复长度无效。");
        var result=new byte[count];Array.Copy(response,p+6,result,0,count);return result;
    }
#if EMULATE
    internal static Func<byte[],byte[]> NativeMock=null;
#endif
    byte[] NativeCall(byte group,byte cmd,byte length,params byte[] payload){
        return NativeCallTarget(2,group,cmd,length,payload);
    }
    byte[] NativeCallTarget(byte target,byte group,byte cmd,byte length,params byte[] payload){
        Check(target==2 || (ViaReceiver && group==0 && (target==1&&cmd==0x8b || target==0&&cmd==0x81)),
            "禁止使用未经验证的目标/配置命令。");
        var q=NativePacket(group,cmd,length,payload,target);
        int wantTarget=ViaReceiver?target:-1;
#if EMULATE
        Check(NativeMock!=null,"EMULATE 原厂接口未安装测试桩。");
        var parsed=NativeDecode(NativeMock(q),group,cmd,wantTarget);
        Check(parsed!=null,"原厂接口模拟回复无效。");return parsed;
#else
        Check(HidD_SetFeature(handle,q,65),"原厂配置请求失败；请重新读取。");
        // Exactly one send: a lost acknowledgement is not permission to repeat a write.
        for(int i=0;i<32;i++){
            Thread.Sleep(20);var a=new byte[65];
            Check(HidD_GetFeature(handle,a,65),"原厂回复读取失败。");
            var data=NativeDecode(a,group,cmd,wantTarget);if(data!=null)return data;
        }
        throw new IOException("原厂回复等待超时。若刚写入，请先重新读取，勿盲目重试。");
#endif
    }
    internal NativeSnapshot ReadExperimentRate(){
        int profile=NativeProfile();
        int hz=NativeHz(ProfileByte(profile,0x80));
        Check(profile==NativeProfile(),"读取期间配置档发生变化，请重新读取。");
        return new NativeSnapshot{Profile=profile,Poll=hz,ViaReceiver=ViaReceiver};
    }
    int NativeProfile(){
        var p=NativeCall(0,0x85,1);
        Check(p.Length==1 && p[0]>=1 && p[0]<=3,"无法验证活动配置档（必须为1–3）。");
        return p[0];
    }
    byte ProfileByte(int profile,byte op){
        var value=NativeCall(1,op,2,(byte)profile);
        Check(value.Length==2 && value[0]==profile,"原厂回复的配置档/长度不一致。");
        return value[1];
    }
    int NativeOptionalSleep(int profile){
        try{
            var d=NativeCall(0,0x87,3,(byte)profile);
            if(d.Length!=3 || d[0]!=profile)return -1;
            return d[1]*256+d[2];
        }catch(IOException){return -1;}
    }
    int NativeOptionalSensor(){
        try{var raw=NativeCall(1,0x8f,1);return raw.Length==1 || raw.Length==2 ? raw[0] : -1;}
        catch(IOException){return -1;}
    }
    // Crystal receiver must explicitly report paired ORCUS identity, compatible base versions,
    // and a responding mouse; never pair/re-pair or send ZERO advanced commands through it.
    void CheckRelay(){
        if(!ViaReceiver)return;
        var model=NativeCallTarget(1,0,0x8b,6,2);
        Check(model.Length==6 && model[2]==0x37 && model[3]==0xb0 && model[4]==0 && model[5]==0x42,
            "接收器未报告配对 ORCUS H20 (37B0:0042)。禁止读写其他目标。");
        foreach(byte t in new byte[]{0,2}){
            var v=NativeCallTarget(t,0,0x81,16);
            Check(v.Length>=4 && v.Take(4).SequenceEqual(new byte[]{0,0,1,9}),
                "接收器或配对鼠标版本未确认 0.0.1.9 基线。禁止写入。");
        }
        var battery=NativeCallTarget(2,0,0x83,2);
        Check(battery.Length==2 && battery[1]<=100,"鼠标未可靠响应电量查询，请唤醒后重读。");
    }
    int NativeOptionalSpeed(int profile){
        try{
            var v=NativeCall(0,0x9a,3,(byte)profile);
            return v.Length==3 && v[0]==profile && v[1]<=1 && v[2]<=1 ? v[1]|(v[2]<<1):-1;
        }catch(IOException){return -1;}
    }
    public NativeSnapshot ReadNative(){
        CheckRelay();
        int profile=NativeProfile();int poll=NativeHz(ProfileByte(profile,0x80));
        int lod=ProfileByte(profile,0x88),stage=ProfileByte(profile,0x82);
        var d=NativeCall(1,0x81,10,(byte)profile,6);
        Check(d.Length>=6 && d[0]==profile && d[1]>=1 && d[1]<=5 && d.Length==2+4*d[1],"DPI 配置档返回数量或格式无效。");
        Check(stage>=1 && stage<=d[1],"活动 DPI 档超出已读取的档数。");
        var state=new NativeSnapshot{Profile=profile,Poll=poll,Lod=lod,Stage=stage,ViaReceiver=ViaReceiver,
            X=new int[d[1]],Y=new int[d[1]],Flags=new bool[NativeFlagOps.Length]};
        for(int i=0;i<d[1];i++){
            int x=d[2+4*i]*256+d[3+4*i],y=d[4+4*i]*256+d[5+4*i];
            Check(x>=1 && x<=50000 && y>=1 && y<=50000,"设备返回未确认的 DPI 范围。");
            state.X[i]=x;state.Y[i]=y;
        }
        for(int i=0;i<state.Flags.Length;i++){
            int value=ProfileByte(profile,(byte)(0x80+NativeFlagOps[i]));
            Check(value==0 || value==1,"原厂选项状态无效。");state.Flags[i]=value==1;
        }
        byte angle=ProfileByte(profile,0x94);state.Angle=angle>127?angle-256:angle;
        state.Sensor=NativeOptionalSensor();state.Sleep=NativeOptionalSleep(profile);state.Speed=NativeOptionalSpeed(profile);
        Check(NativeProfile()==profile,"读取期间活动配置档已切换。");
        CheckRelay();
        return state;
    }
    // Factory setters schedule their own profile persistence. There is no temporary native SET.
    public NativeSnapshot NativeChange(NativeSnapshot previous,string field,int value,int[] x=null,int[] y=null){
        Check(previous!=null,"请先重新读取原厂配置。");
        var before=ReadNative();Check(before.Same(previous),"配置已经变化，请重新读取后再编辑。");
        byte p=(byte)before.Profile;
        CheckRelay();
        switch(field){
        case "rate":{
            int i=Array.IndexOf(NativeRates,value);Check(i>=0 && (!ViaReceiver || value!=500),"有线允许500–8000Hz，Crystal无线仅1000/2000/4000/8000Hz。");
            NativeCall(1,0,2,p,NativeRateCodes[i]);break;}
        case "lod":{
            Check(before.Sensor==4 && Array.IndexOf(NativeLodCodes,(byte)value)>=0 && value>=0 && value<=255,"当前传感器型号或 LOD 代码无证据，未写入。");
            NativeCall(1,8,2,p,(byte)value);break;}
        case "stage":
            Check(value>=1 && value<=before.X.Length,"DPI 档位不存在。");NativeCall(1,2,2,p,(byte)value);break;
        case "dpi":{
            Check(x!=null && y!=null && x.Length==before.X.Length && y.Length==x.Length,"DPI 档位数必须保留（1–5）。");
            byte[] data=new byte[26];data[0]=p;data[1]=(byte)x.Length;
            for(int i=0;i<x.Length;i++){
                Check(x[i]>=50 && x[i]<=50000 && y[i]>=50 && y[i]<=50000,"DPI 输入须为50–50000整数。");
                Check(before.Flags[4] || x[i]==y[i],"未启用独立 XY 时，编辑的 DPI 需要 X/Y 一致。");
                data[2+4*i]=(byte)(x[i]>>8);data[3+4*i]=(byte)x[i];data[4+4*i]=(byte)(y[i]>>8);data[5+4*i]=(byte)y[i];
            }
            NativeCall(1,1,26,data);break;}
        case "angle":
            Check(value>=-30 && value<=30,"角度须为 -30 至 30 度。");NativeCall(1,20,2,p,unchecked((byte)value));break;
        case "sleep":
            Check(before.Sleep>=0 && new[]{60,300,600,900,1200,1500}.Contains(value),"该休眠值或接口未获支持。");
            NativeCall(0,7,3,p,(byte)(value>>8),(byte)value);break;
        case "profile":
            Check(value>=1&&value<=3,"原厂活动配置档仅1–3。");NativeCall(0,5,1,(byte)value);break;
        case "speed":
            Check(before.Speed>=0 && value>=0&&value<=3,"快速触发槽未获证实。");NativeCall(0,26,3,p,(byte)(value&1),(byte)(value>>1));break;
        case "reset":
            Check(!ViaReceiver,"接收器模式不允许整个配置档重置，请使用有线连接。");NativeCall(0,13,1,p);break;
        default:
            Check(field!=null && field.Length==2 && field[0]=='f',"无效原厂编辑命令。");
            int n=field[1]-'0';Check(n>=0 && n<NativeFlagOps.Length && (value==0 || value==1),"原厂选项值无效。");
            NativeCall(1,NativeFlagOps[n],2,p,(byte)value);break;
        }
#if !EMULATE
        Thread.Sleep(field=="reset"?700:120);
#endif
        var after=ReadNative();Check(after.Profile==(field=="profile"?value:before.Profile),"写入后活动配置档未按预期验证。");
        bool ok;
        // Verify requested change and preserve read-only truth. Do not silently rewrite another field.
        switch(field){
        case "rate":ok=after.Poll==value;break;
        case "lod":ok=after.Lod==value;break;
        case "stage":ok=after.Stage==value;break;
        case "dpi":ok=after.X.SequenceEqual(x)&&after.Y.SequenceEqual(y)&&after.Stage==before.Stage;break;
        case "angle":ok=after.Angle==value;break;
        case "sleep":ok=after.Sleep==value;break;
        case "profile":ok=after.Profile==value;break;
        case "speed":ok=after.Speed==value;break;
        case "reset":ok=true;break;
        default:ok=after.Flags[field[1]-'0']==(value==1);break;
        }
        Check(ok,"原厂设置回读不符。停止写入，重新读取当前设备状态。");
        return after;
    }
}
}
