using System;
using System.Threading;

namespace OrcusConfig {
partial class Orcus {
    public class Settings {
        public byte Id,U,Slow,Fast;
        public bool Lock,Lock8,Tracking,Direct,Abs;
        public int Lead,UsbLead;
        public bool SameTiming(Settings other) {
            return Id==other.Id && (Id!=255 || (U==other.U && Slow==other.Slow && Fast==other.Fast));
        }
        public bool SameRadio(Settings other) {
            return Lead==other.Lead && Lock==other.Lock && Lock8==other.Lock8 && Direct==other.Direct &&
                   Abs==other.Abs && Tracking==other.Tracking;
        }
        public bool MatchesRecord(byte[] r) {
            if(r==null) return false;
            int bits=(Tracking?1:0)|(Direct?2:0)|(Abs?4:0)|(Lock8?8:0);
            return r[9]==Id && (r[10]&1)==Bit(Lock) && (r[14]&15)==bits &&
                   BitConverter.ToUInt16(r,15)==(Lead | (UsbLead<<9)) &&
                   (Id!=255 || (r[11]==U && r[12]==Slow && r[13]==Fast));
        }
    }
    static byte Bit(bool b) {return (byte)(b?1:0);}
    static bool Applied(byte[] a) {
        if(a[2]==38 || a[2]==39) {
            int m=a[9], max=a[2]==38?32:16;
            if(a[11]!=1 || a[8]!=25 || m!=a[10] || m<max/8 || m>max || (m&(m-1))!=0)return false;
        }
        return a[4]==0 && a[2]==a[3] && (a[2]!=255 ||
               (a[11]==1 && a[5]==a[8] && a[6]==a[9] && a[7]==a[10]));
    }
    public State FollowWired(Settings target,bool save) {
        Check(target.Id==38 || target.Id==39,"请选择帧率跟随。");
        var state=Change(target,true,false);
        var result=ConfigureUsb(state.Values.UsbLead==0?48:state.Values.UsbLead,save);
        Check(!result.Pending && target.SameTiming(result.Values),"跟随时序已变化，请重新读取。");
        return result;
    }
    static void CanSave(State s) {
        Check(!s.Pending,"FPS 尚未生效或读回不符，未保存。");
        Check(!s.Zero || s.Flags==0 || s.Flags==16,"手感档尚未校验通过，未保存。");
    }
    void SetOption(byte op,bool enabled) {
        Check(Command(op,3,Bit(enabled))[2]==Bit(enabled),"无线选项写入失败。");
    }
    public State Change(Settings target,bool timing,bool save,bool absConfirmed=false) {
        var before=Run();
        Check(before.Supported && before.Zero,"请连接兼容的 ZERO 鼠标。");
        if(timing) {
            if(target.Id==255) {
                Check(target.U>0 && target.Fast>0 && target.Slow>=target.Fast,"需要 U ≥ 1 且 Slow ≥ Fast ≥ 1。");
                Command(5,12,target.U,target.Slow,target.Fast);
            } else {
                Check(target.Id<(before.Beta5?Presets.Length:38),"帧率跟随需要 ZERO β5。");
                Command(2,6,target.Id);
            }
            for(int i=0;i<60;i++) {
                var a=Command(5,12);
                if(Applied(a) && a[2]==target.Id) break;
                Thread.Sleep(30);
            }
        } else {
            var old=before.Values;
            Check(target.Lead>=0 && target.Lead<=499,"提前量须为 0–499 μs。");
            Check(!target.Abs || old.Abs || absConfirmed,"启用 ABS 需确认接收器固件。");
            Check(!target.Lock8 || (before.Beta4 && target.Lock && target.Lead>=16 && target.Lead<=54),
                  "8K LOCK 需要 β4 和 16–54 μs 提前量。");
            if(target.Lock8!=old.Lock8 || target.Lock!=old.Lock || target.Lead!=old.Lead)
                Command(3,7,target.Lock8?(byte)2:Bit(target.Lock),(byte)target.Lead,(byte)(target.Lead>>8));
            if(target.Tracking!=old.Tracking) SetOption(9,target.Tracking);
            if(target.Direct!=old.Direct) SetOption(10,target.Direct);
            if(target.Abs!=old.Abs) SetOption(11,target.Abs);
        }
        var after=Run();
        Check(timing ? (!after.Pending && target.SameTiming(after.Values)) : target.SameRadio(after.Values),
              "未确认全部设置生效，请重新读取。");
        if(timing) Check(after.Flags==0 || after.Flags==16,"手感档校验失败，请检查传感器。");
        if(save) {
            CanSave(after);
            Check(Stored(true)==after.Mode && after.SameFeel(lastRecord) && after.Values.MatchesRecord(lastRecord),"高级设置保存应答不符。");
            after=Run();
            Check(after.Values.MatchesRecord(after.Record) && after.SameFeel(after.Record) &&
                  (timing ? target.SameTiming(after.Values) : target.SameRadio(after.Values)),"板载记录回读不符。");
        }
        return after;
    }
    public State SetDebounce(byte profile,byte[] values) {
        Check(profile>=1 && profile<=3 && values.Length==4,"请选择配置档 1–3。");
        Check(Run().Supported,"固件不支持消抖配置。");
        var reply=Transfer(profile,1,5,values);
        var after=Run();
        for(int i=0;i<4;i++)
            Check(reply[i+1]==values[i] && after.Debounce[profile-1][i+1]==values[i],"消抖回读不符，请重新读取。");
        return after;
    }
}
}
