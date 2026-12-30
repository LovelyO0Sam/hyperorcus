using System;
using System.Drawing;
using System.IO;
using System.Windows.Forms;

namespace OrcusH20Config {
    sealed partial class SensorCfg {
        public int Phase, Period, Gain, Run;
        public int LegacyFlags, LegacyHighDpi;
        public int[] Words;
        public bool R1 { get { return IsR1(Schema); } }
        public static bool IsR1(int schema) { return schema>=0x230 && schema<=0x235; }
        public string R1Name { get { return "W"+(235+Schema-0x230); } }
        public static byte[] PackR1(int schema,int phase,int period,int gain,int run) {
            if (!IsR1(schema) || phase<0 || phase>124 || period<80 || period>105 || gain<0 || gain>4 ||
                (schema==0x230 ? run!=0 : run<8 || run>248 || run%8!=0))
                throw new InvalidDataException("R1 参数越界，请重新读取");
            return new byte[]{(byte)phase,(byte)period,(byte)(gain | (run==40 ? 0 : run))};
        }
        public static byte[] PackR1Ex(int schema,int phase,int period,int gain,int run,int legacyFlags,int highDpi) {
            var p=PackR1(schema,phase,period,gain,run);
            if (schema<0x234) return p;
            if (legacyFlags<0 || legacyFlags>255 || highDpi<0 || highDpi>4)
                throw new InvalidDataException("W239/W240 旧调节参数越界");
            return new byte[]{p[0],p[1],p[2],(byte)legacyFlags,(byte)highDpi};
        }
        public static SensorCfg ParseR1(int schema,int[] w) {
            if (w==null || w.Length!=12) throw new InvalidDataException("R1 数据长度不符");
            int high=(int)((uint)w[0]>>24);
            var c=new SensorCfg { Supported=true, Schema=schema, Words=w, Phase=(w[0]>>8)&255,
                Period=(w[0]>>16)&255,Gain=high&7, Run=schema==0x230 ? 0 : high<8 ? 40 : high&248,
                Mode=w[1]&255,Status=(int)((uint)w[1]>>24),MaxCpi=40000 };
            if ((schema==0x230 && high>4) || (c.Mode!=0 && c.Mode!=2 && c.Mode!=3))
                throw new InvalidDataException("R1 状态异常");
            PackR1(schema,c.Phase,c.Period,c.Gain,c.Run);
            return c;
        }
        public static int[] R1ReferenceFromPage8(int[] w) {
            if (w==null || w.Length!=12) throw new InvalidDataException("W240 参考数据长度不符");
            var r=new int[12];
            // W240 dropped page 7. Page 8 keeps the counters at w2/w9 and
            // moves accepted to w3; normalize to the old page-7 layout.
            r[1]=w[2]; r[3]=w[2]; r[5]=w[9]; r[8]=w[3];
            return r;
        }
        public bool SameR1(SensorCfg c) {
            return Schema==c.Schema && Phase==c.Phase && Period==c.Period && Gain==c.Gain && Run==c.Run;
        }
    }

    sealed partial class OrcusDevice {
        public int[] R1Reference() {
            if (!SensorCfg.IsR1(lastSchema)) throw new InvalidOperationException();
            if (lastSchema>=0x235) {
                int[] w=Diag(8,false,null);
                return SensorCfg.R1ReferenceFromPage8(w);
            }
            return Diag(7,false,null);
        }
        public int R1LegacyWord() {
            if (lastSchema < 0x234) throw new DeviceError("旧调节字需要 W239",0);
            if (lastSchema>=0x235) return Diag(8,false,null)[11] & 0xFFFF;
            return Diag(7,false,null)[9] & 0xFFFF;
        }
        // W238 exposes reference/empty-read diagnostics in page 7:
        // w0 retransmissions ignored, w2 cadence rejects, w6 all empty reads,
        // w7 last cadence residual in microseconds (signed).
        public int[] R1Diagnostics() {
            if (!SensorCfg.IsR1(lastSchema)) throw new InvalidOperationException();
            if (lastSchema>=0x235) throw new DeviceError("W240 使用页 8，没有页 7 诊断",0);
            if (lastSchema < 0x233) throw new DeviceError("参考诊断需要 W238",0);
            return Diag(7,false,null);
        }
        public void WriteR1(byte[] data) {
            var c=ReadSensorCfg();
            if (!c.R1 || c.Mode!=0 || (Receiver && c.Schema<0x232) || !(data.Length==3 || (data.Length==5 && c.Schema>=0x234)))
                throw new DeviceError("需要先停止接管，无线改参需要 W237 或更高",0);
            int word=data[0]<<8 | data[1]<<16 | data[2]<<24;
            var requested=SensorCfg.ParseR1(c.Schema,new int[]{word,0,0,0,0,0,0,0,0,0,0,0});
            Diag(8,true,data);
            var after=ReadSensorCfg();
            if (!after.SameR1(requested) || after.Mode!=0) throw new DeviceError("R1 参数读回不符",0);
            if (data.Length==5) {
                int legacy=R1LegacyWord();
                if (legacy != (data[3] | (data[4]<<8)))
                    throw new DeviceError("W239 旧调节参数读回不符",0);
            }
        }
    }

    sealed partial class DriverForm {
        NumericUpDown rPhase,rPeriod,rGain;
        ComboBox rRun;
        CheckBox rEnable;
        Label rHeader,rNote,rStats,rState;
        Button rMeasure;
        bool rSync;
        NumericUpDown NumberAt(Control p,int x,string title,int min,int max,int value) {
            LabelAt(p,title,x,27,145,22);
            var n=new NumericUpDown {Minimum=min,Maximum=max,Value=value};
            n.SetBounds(x,54,124,26);
            n.ValueChanged+=delegate {MarkDirty();};
            p.Controls.Add(n);
            return n;
        }
        TabPage BuildR1() {
            var p=new TabPage("SensorLock") {BackColor=Theme.Bg};
            rHeader=LabelAt(p,"R1   /   W235 – W240",30,12,595,30);
            rHeader.Font=new Font("Segoe UI",12,FontStyle.Bold);
            rEnable=CheckAt(p,"允许接管  ·  8000 Hz",30,50,218,23);
            rEnable.CheckedChanged+=delegate {
                if(!loading && !rSync) chkSensorLock.Checked=rEnable.Checked;
            };
            rState=LabelAt(p,"",261,48,368,26);
            var g=GroupAt(p,"帧周期与相位",28,86,608,101);
            rPhase=NumberAt(g,18,"读 END 相位 (µs)",0,124,20);
            rPeriod=NumberAt(g,166,"周期基值 U",80,105,90);
            rGain=NumberAt(g,314,"增益 (0 为固定 U)",0,4,1);
            LabelAt(g,"连续位移门槛 (拍)",462,27,140,22);
            rRun=ComboAt(g,462,54,124,26);
            for(int i=8;i<=248;i+=8) rRun.Items.Add(i);
            rRun.SelectedIndex=4;
            rRun.SelectedIndexChanged+=delegate {MarkDirty();};
            rNote=LabelAt(p,"",32,191,596,42);
            rNote.ForeColor=Theme.Muted;
            var stats=GroupAt(p,"相位参考与运动计数",28,242,608,153);
            rMeasure=ButtonAt(stats,"采样 2 秒",466,20,120,28);
            rMeasure.Click+=delegate {MeasureR1();};
            rStats=LabelAt(stats,"",18,22,438,116);
            rStats.Font=new Font("Microsoft YaHei UI",9);
            LabelAt(p,"接管和参考计数不能证明每拍一帧。参数断电恢复默认，重新上电会尝试自动接管。",32,400,610,34).ForeColor=Theme.Muted;
            ClearR1();
            return p;
        }
        void ClearR1() {
            rEnable.Enabled=rPhase.Enabled=rPeriod.Enabled=rGain.Enabled=rRun.Enabled=rMeasure.Enabled=false;
            rState.Text=""; if(chkSensorLock!=null) chkSensorLock.Text="SensorLock (硬件五相)";
            rHeader.Text="R1   /   W235 – W240";
            rStats.Text="请连接支持 R1 的鼠标并重新读取。";
            rNote.Text="有线优先。使用无线时保留 Crystal 接收器并拔掉鼠标线。";
        }
        void SyncR1(bool active) {
            if (rEnable==null) return;
            rSync=true;
            rEnable.Checked=st.Cfg.R1 && active;
            rEnable.Enabled=st.Cfg.R1 && chkSensorLock.Enabled && canWrite;
            rSync=false;
        }
        void LoadR1(SensorCfg c) {
            if (!c.R1) return;
            SyncR1(chkSensorLock.Checked);
            bool edit=canWrite && (!dev.Receiver || c.Schema>=0x232);
            rHeader.Text=c.R1Name+"   /   "+(dev.Receiver ? "Crystal 8K   ·   2.4 GHz" : "USB   ·   有线");
            chkSensorLock.Text="SensorLock (R1)";
            tip.SetToolTip(chkSensorLock,"单次 7B 读取，参数见 SensorLock 页。");
            rState.Text=c.LockState+"    ·    "+st.PollingHz+" Hz";
            rPhase.Value=c.Phase; rPeriod.Value=c.Period; rGain.Value=c.Gain;
            rRun.SelectedIndex=c.Run==0 ? -1 : c.Run/8-1;
            rPhase.Enabled=rPeriod.Enabled=rGain.Enabled=edit;
            rRun.Enabled=edit && c.Schema>=0x231;
            if (c.Schema>=0x234) {
                try {
                    int lw=dev.IsOpen ? dev.R1LegacyWord() : 0;
                    c.LegacyFlags=lw&0xff; c.LegacyHighDpi=(lw>>8)&0xff;
                    cboDownshift.SelectedIndex=Math.Min(2,Math.Max(0,(c.LegacyFlags>>2)&3));
                    cboSmoothFix.SelectedIndex=(c.LegacyFlags&0x20)!=0 ? 1 : 0;
                    cboDead.SelectedIndex=Math.Min(2,Math.Max(0,(c.LegacyFlags>>6)&3));
                    cboHigh.SelectedIndex=Math.Min(4,Math.Max(0,c.LegacyHighDpi));
                } catch {
                    c.LegacyFlags=0; c.LegacyHighDpi=0;
                    cboDownshift.SelectedIndex=cboSmoothFix.SelectedIndex=cboDead.SelectedIndex=cboHigh.SelectedIndex=0;
                }
            } else { c.LegacyFlags=0; c.LegacyHighDpi=0; }
            rNote.Text=dev.Receiver && c.Schema<0x232 ?
                "当前版本可无线读取、启动和停止。调整参数请接线，或将鼠标升级至 W237。" :
                c.Schema>=0x235 ? "旧调节由固件持久化到 MRAM，断电后由固件在接管时恢复。固定传感器 FPS 在 R1 下仍禁用。" :
                c.Schema>=0x234 ? "旧调节可用：CPI 降档、Set-down 平滑、死区、高 DPI 滤波随 APPLY 一起写入。固定传感器 FPS 在 R1 下仍禁用。" :
                "修改后点击 APPLY。相位指读取完成的目标时刻。增益为 0 时保持周期基值。";
            rMeasure.Enabled=c.Mode==3;
            rStats.Text=c.Mode==3 ? "已解码 "+(uint)c.Words[10]+" 次    ·    "+
                (c.Schema>=0x235 ? "接受参考 "+(uint)c.Words[3]+" 次" : "传输错误 "+(uint)c.Words[3]+" 次")+
                "\n点击采样并持续移动，查看参考来源和命中率。" : "当前未接管。选择 8000 Hz，勾选允许接管并应用。";
            UpdateSensorAvailability();
        }
        int LegacyFlagsFromUi() {
            int f=0;
            f |= (Math.Min(2,Math.Max(0,cboDownshift.SelectedIndex))&3)<<2;
            if (cboSmoothFix.SelectedIndex==1) f|=0x20;
            f |= (Math.Min(2,Math.Max(0,cboDead.SelectedIndex))&3)<<6;
            return f;
        }
        byte[] R1Payload() {
            int schema=st.Cfg.Schema;
            int run=schema==0x230 ? 0 : (rRun.SelectedIndex+1)*8;
            if (schema>=0x234)
                return SensorCfg.PackR1Ex(schema,(int)rPhase.Value,(int)rPeriod.Value,(int)rGain.Value,
                    run,LegacyFlagsFromUi(),Math.Min(4,Math.Max(0,cboHigh.SelectedIndex)));
            return SensorCfg.PackR1(schema,(int)rPhase.Value,(int)rPeriod.Value,(int)rGain.Value,run);
        }
        bool MatchesR1(SensorCfg c) {
            bool ok=c.R1 && c.Schema==st.Cfg.Schema && c.Phase==rPhase.Value && c.Period==rPeriod.Value &&
                c.Gain==rGain.Value && (c.Schema==0x230 || c.Run==(rRun.SelectedIndex+1)*8);
            if (ok && c.Schema>=0x234)
                ok=c.LegacyFlags==LegacyFlagsFromUi() &&
                   c.LegacyHighDpi==Math.Min(4,Math.Max(0,cboHigh.SelectedIndex));
            return ok;
        }
        static uint Delta(int[] a,int[] b,int k) { return unchecked((uint)(b[k]-a[k])); }
        async void MeasureR1() {
            if (dirty || loading) {rStats.Text="请先应用更改或重新读取。";return;}
            rMeasure.Enabled=btnReload.Enabled=btnFactory.Enabled=tabs.Enabled=false;
            try {
                var a=dev.ReadSensorCfg();var p=dev.R1Reference();
                rStats.Text="正在采样，请持续移动鼠标…";
                await System.Threading.Tasks.Task.Delay(2000);
                if (IsDisposed || Disposing) return;
                var z=dev.ReadSensorCfg();var q=dev.R1Reference();
                var reads=Delta(a.Words,z.Words,2);var frames=Delta(p,q,1);
                if (a.Mode!=3 || z.Mode!=3 || !z.SameR1(a) || reads==0 || frames==0 || reads>60000 || frames>60000)
                    throw new IOException("接管中断或计数异常，请重新读取");
                var hit=Delta(a.Words,z.Words,6);var miss=Delta(a.Words,z.Words,5);
                int source=(q[5]>>8)&255;
                uint refs=Delta(p,q,8);
                string name=source==2 ? "RF ACK" : source==1 ? "USB SOF" : "未知";
                bool live=refs>0 && refs<=frames && source==(dev.Receiver?2:1) && ((p[5]>>8)&255)==source && p[3]!=q[3];
                rStats.Text=(live ? name+" 参考已更新" : "未确认有效参考")+"    ·    "+refs+" 次 / "+frames+" 拍\n"+
                    "最近 END "+((uint)q[5]>>24)+" µs    ·    当前 U "+(z.Words[8]&255)+"    ·    "+
                    (z.Schema>=0x235 ? "接受参考 "+Delta(a.Words,z.Words,3)+" 次" : "错误 "+Delta(a.Words,z.Words,3))+"\n"+
                    "运动命中 "+(hit+miss==0 ? "—" : (100.0*hit/(hit+miss)).ToString("F2")+"%")+"    ·    活动空读 "+miss+" 次\n"+
                    (dev.Receiver ? "无线参考每 4 拍一次。静止时请移动后再测。" : "USB 端点忙 "+(100.0*Delta(a.Words,z.Words,4)/reads).ToString("F2")+"%");
                if (z.Schema==0x233) {
                    try {
                        int[] g=dev.R1Diagnostics();
                        rStats.Text+="\nW238 诊断：重传忽略 "+(uint)g[0]+" / 节拍拒绝 "+(uint)g[2]+
                            " / 全空读 "+(uint)g[6]+" / 残差 "+(int)g[7]+" µs";
                    } catch (Exception dx) { rStats.Text+="\nW238 诊断读取失败："+dx.Message; }
                } else if (z.Schema>=0x235) {
                    try {
                        int lw=dev.R1LegacyWord();
                        rStats.Text+="\nW240 旧调节字 0x"+lw.ToString("X4")+"（降档 "+(((lw>>2)&3))+
                            " / 平滑 "+(((lw&0x20)!=0)?1:0)+" / 死区 "+(((lw>>6)&3))+" / 高DPI "+(lw>>8&255)+"）";
                    } catch (Exception dx) { rStats.Text+="\nW240 旧调节读取失败："+dx.Message; }
                } else if (z.Schema>=0x234) {
                    try {
                        int[] g=dev.R1Diagnostics();
                        int lw=(int)((uint)g[9]&0xFFFF);
                        rStats.Text+="\nW239 旧调节字 0x"+lw.ToString("X4")+"（降档 "+(((lw>>2)&3))+
                            " / 平滑 "+(((lw&0x20)!=0)?1:0)+" / 死区 "+(((lw>>6)&3))+" / 高DPI "+(lw>>8&255)+"）";
                    } catch (Exception dx) { rStats.Text+="\nW239 旧调节读取失败："+dx.Message; }
                }
            } catch(Exception ex) { if(!IsDisposed) rStats.Text=ex.Message; }
            finally { if(!IsDisposed) {tabs.Enabled=rMeasure.Enabled=btnReload.Enabled=true;btnFactory.Enabled=st.HasFw && st.ProfileOk;} }
        }
    }
}
