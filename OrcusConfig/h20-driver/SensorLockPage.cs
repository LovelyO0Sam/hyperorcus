using System;
using System.Drawing;
using System.IO;
using System.Windows.Forms;

namespace OrcusH20Config {
    sealed partial class SensorCfg {
        public int Phase, Period, Gain, Run;
        public bool Gate,Adaptive;
        public int LegacyFlags, LegacyHighDpi;
        public int[] Words;
        public bool R1 { get { return IsR1(Schema); } }
        public static bool IsR1(int schema) { return schema>=0x230 && schema<=0x268; }
        // W271-W290 adaptive guard cbz / edge pop faults.
        public static bool FaultAdaptiveSchema(int schema) { return schema>=0x253 && schema<=0x265; }
        public string R1Name { get { return Schema==0x268 ? "W293" : Schema==0x267 ? "W292" : Schema==0x266 ? "W291" : Schema==0x265 ? "W290" : Schema==0x264 ? "W289" : Schema==0x263 ? "W288" : Schema==0x262 ? "W287" : Schema==0x261 ? "W286" : Schema==0x260 ? "W285" : Schema==0x25f ? "W284" : Schema==0x25e ? "W283" : Schema==0x25d ? "W282" : Schema==0x25c ? "W281" : Schema==0x25b ? "W280" : Schema==0x25a ? "W279" : Schema==0x259 ? "W278" : Schema==0x258 ? "W277" : Schema==0x257 ? "W276" : Schema==0x256 ? "W274" : Schema==0x255 ? "W273" : Schema==0x254 ? "W272" : Schema==0x253 ? "W271" : Schema==0x252 ? "W270" : Schema==0x251 ? "W269" : Schema==0x250 ? "W268" : Schema==0x24f ? "W267" : Schema==0x24e ? "W266" : Schema==0x24d ? "W265" : Schema==0x24c ? "W264" : Schema==0x24b ? "W263" : Schema==0x24a ? "W262" : Schema==0x249 ? "W261" : Schema==0x248 ? "W260" : Schema==0x247 ? "W259" : Schema==0x246 ? "W258" : Schema==0x245 ? "W257" : Schema==0x244 ? "W256" : Schema==0x243 ? "W255" : Schema==0x242 ? "W254" : Schema==0x241 ? "W253" : Schema==0x240 ? "W252" : Schema==0x23F ? "W251" : Schema==0x23E ? "W250" : Schema>0x268 ? "W"+(293+Schema-0x268) : "W"+(235+Schema-0x230); } }
        public int WatchStreak;
        public static byte[] PackR1(int schema,int phase,int period,int gain,int run) {
            if (!IsR1(schema) || phase<0 || phase>124 || period<80 || period>105 || gain<0 || gain>4 ||
                (schema==0x230 ? run!=0 : run<8 || run>248 || run%8!=0))
                throw new InvalidDataException("R1 参数越界，请重新读取");
            return new byte[]{(byte)phase,(byte)period,(byte)(gain | (run==40 ? 0 : run))};
        }
        public static byte[] PackR1Ex(int schema,int phase,int period,int gain,int run,int legacyFlags,int highDpi) {
            var p=PackR1(schema,phase,period,gain,run);
            if (schema<0x234) return p;
            if (legacyFlags<0 || legacyFlags>255 || (legacyFlags&(schema>=0x25d?0x03:0x13))!=0 || (legacyFlags&12)==12 || (legacyFlags&192)==192 || highDpi<0 || highDpi>4)
                throw new InvalidDataException("高级调节参数越界");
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
            if (schema>=0x238) {
                c.Gate=(c.Phase&128)!=0;
                c.Phase&=127;
                if (schema>=0x239 && (c.Period&128)!=0) {
                    if (!c.Gate) throw new InvalidDataException("自适应模式需要逐拍门控");
                    c.Adaptive=true;
                    c.Period&=127;
                }
            }
            PackR1(schema,c.Phase,c.Period,c.Gain,c.Run);
            if (schema>=0x235) {
                // Sanitize the persisted legacy record on
                // read: a record written by newer firmware
                // (e.g. idle-probe bit4 before a downgrade)
                // or corruption must not make the device
                // unreadable. PackR1Ex stays strict for
                // writes; APPLY rewrites the cleaned value.
                int lf=w[11]&255, lh=(w[11]>>8)&255;
                lf&=~3;
                if ((lf&12)==12) lf&=~12;
                if ((lf&192)==192) lf&=~192;
                if (schema<0x25d) lf&=~0x10;
                if (lh>4) lh=0;
                c.SetLegacy(lf|lh<<8);
            }
            // W250: reply word 4 is repointed to HW+116 (live gate stall
            // depth); the busy counter that used to sit there is unused.
            if (schema==0x23E) c.WatchStreak=(int)((uint)w[4]&0xffff);
            return c;
        }
        public void SetLegacy(int word) {
            int flags=word&255, high=(word>>8)&255;
            PackR1Ex(Schema,Phase,Period,Gain,Run,flags,high);
            LegacyFlags=flags; LegacyHighDpi=high;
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
            return c!=null && Schema==c.Schema && Gate==c.Gate && Adaptive==c.Adaptive && Phase==c.Phase && Period==c.Period && Gain==c.Gain && Run==c.Run &&
                LegacyFlags==c.LegacyFlags && LegacyHighDpi==c.LegacyHighDpi;
        }
    }

    sealed partial class OrcusDevice {
        internal int[] ProbePage(int page) {
            // Read-only probe surface: GET only, pages 4/8 only.
            if (page!=4 && page!=8) throw new InvalidOperationException();
            if (page==4 && lastSchema<0x24c)
                throw new DeviceError("页 4 需要 W264 及以上",0);
            return Diag(page,false,null);
        }
        internal int[] DeliveryCounters() {
            if (lastSchema<0x24c || !SensorCfg.IsR1(lastSchema)) throw new InvalidOperationException();
            return Diag(4,false,null);
        }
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
        public static bool ReadyForR1(int profile, byte[] active, byte[] rate) {
            return profile>=1 && profile<=5 && active!=null && active.Length>=1 && active[0]==profile &&
                rate!=null && rate.Length>=2 && CodeToHz(rate[1])==8000;
        }
        public void CheckR1Profile(int profile) {
            if (!ReadyForR1(profile,Read(0,0x85,1),Read(1,0x80,2,profile)))
                throw new DeviceError("活动配置档已变化或未确认 8000 Hz，未启动接管",0);
        }
        public void RestoreR1Axis(SensorCfg expected,int profile) {
            var before=ReadSensorCfg();
            if (!before.R1 || before.Schema<0x241 || !before.SameR1(expected) || before.Mode!=expected.Mode ||
                (before.Mode!=0 && before.Mode!=3))
                throw new InvalidDataException("接管状态已变化，请重新读取");
            // CFG189: restore-axis re-arms when already
            // armed; refuse the all-mode hang/jump fault
            // schemas before the sensor reset so the
            // device is left untouched (manual APPLY and
            // AutoRecovery already refuse, CFG188/187).
            if (before.Mode==3 && (before.Schema==0x249 ||
                (before.Schema>=0x255 && before.Schema<=0x257)))
                throw new DeviceError(before.Schema==0x249 ?
                    "W261 启用 SensorLock 即死机（全模式），已拒绝重新接管，请升级 W293。" :
                    "W273/W274/W276 合并分支误编码跳野（全模式），已拒绝重新接管，请升级 W293。",0);
            if (before.Mode==3) CheckR1Profile(profile);
            // SET 15 forces the native sensor reset even in idle mode.
            Diag(15,true,null);
            System.Threading.Thread.Sleep(250);
            var idle=ReadSensorCfg();
            if (idle.Mode!=0 || !idle.SameR1(before))
                throw new InvalidDataException("未确认传感器已恢复空闲");
            if (before.Mode==3) {
                CheckR1Profile(profile);
                SensorArm();
                var after=ReadSensorCfg();
                if (after.Mode!=3 || !after.SameR1(before))
                    throw new InvalidDataException("重新接管未确认，请重新读取");
            }
        }
        public void WriteR1(byte[] data) {
            var c=ReadSensorCfg();
            if (!c.R1 || c.Mode!=0 || (Receiver && c.Schema<0x232) || data==null || data.Length!=(c.Schema>=0x234 ? 5 : 3))
                throw new DeviceError("需要先停止接管，无线改参需要 W237 或更高",0);
            int word=data[0]<<8 | data[1]<<16 | data[2]<<24;
            var requested=SensorCfg.ParseR1(c.Schema,new int[]{word,0,0,0,0,0,0,0,0,0,0,0});
            if (data.Length==5) requested.SetLegacy(data[3] | data[4]<<8);
            Diag(8,true,data);
            var after=ReadSensorCfg();
            if (!after.SameR1(requested) || after.Mode!=0) throw new DeviceError("R1 参数读回不符",0);
        }
    }

    sealed partial class DriverForm {
        NumericUpDown rPhase,rPeriod,rGain;
        ComboBox rRun;
        CheckBox rEnable,rGate,rAdaptive,rIdle;
        Label rHeader,rNote,rStats,rState,rPeriodTitle,rRunTitle;
        Button rMeasure,rRestoreAxis,rPreset,rPresetCont,rPresetGate,rPresetSafe,rProbe;
        // Preset cards (configurator 1.67): gate, adaptive, phase,
        // period U, gain, run threshold. Fill-only; APPLY writes.
        static readonly int[][] R1PresetTable=new int[][]{
            new int[]{0,0,20,91,2,24},  // continuous steady
            new int[]{1,1,20,91,2,24},  // adaptive recommended
            new int[]{1,0,20,91,2,24},  // gate default lead
            new int[]{1,0,20,88,2,24}}; // gate conservative lead
        bool rSync;
        NumericUpDown NumberAt(Control p,int x,string title,int min,int max,int value,bool periodField=false) {
            var label=LabelAt(p,title,x,27,145,22);
            if (periodField) rPeriodTitle=label;
            var n=new NumericUpDown {Minimum=min,Maximum=max,Value=value};
            n.SetBounds(x,54,124,26);
            n.ValueChanged+=delegate {MarkDirty();};
            p.Controls.Add(n);
            return n;
        }
        TabPage BuildR1() {
            var p=new TabPage("SensorLock") {BackColor=Theme.Bg};
            rHeader=LabelAt(p,"R1   /   W235 – W293",30,12,190,30);
            rHeader.Font=new Font("Segoe UI",12,FontStyle.Bold);
            rEnable=CheckAt(p,"允许接管  ·  8000 Hz",30,50,194,23);
            rEnable.CheckedChanged+=delegate {
                if(!loading && !rSync) chkSensorLock.Checked=rEnable.Checked;
            };
            rGate=CheckAt(p,"逐拍门控（实验）",231,50,168,23);
            rIdle=CheckAt(p,"空闲流探针（实验）",231,15,168,23);
            rIdle.CheckedChanged+=delegate { UpdateGateNote(); MarkDirty(); };
            rAdaptive=CheckAt(p,"自适应窗口（实验）",418,15,211,24);
            rAdaptive.CheckedChanged+=delegate {
                if (rAdaptive.Checked) rGate.Checked=true;
                UpdateGateNote(); MarkDirty();
            };
            rGate.CheckedChanged+=delegate {
                if (!rGate.Checked) rAdaptive.Checked=false;
                UpdateGateNote(); MarkDirty();
            };
            tip.SetToolTip(rAdaptive,"W244 及以上。先释放再暂停，下一拍读取。探测边界时可能空读。增益 0 固定窗口。");
            tip.SetToolTip(rGate,"W243 及以上。若无法移动，完全断电后重连。");
            tip.SetToolTip(rIdle,"W282 及以上，默认关。连续模式空闲拍发零位移空报告探针；接收器是否转发未实机验证，可能被丢弃/合并/限速或改变唤醒与报告节奏。降级前先关闭。");
            rState=LabelAt(p,"",402,48,230,26);
            var g=GroupAt(p,"帧周期与相位",28,86,608,101);
            rPhase=NumberAt(g,18,"读 END 相位 (µs)",0,124,20);
            rPeriod=NumberAt(g,166,"周期基值 U",80,105,90,true);
            rGain=NumberAt(g,314,"增益 (0 为固定 U)",0,4,1);
            rRunTitle=LabelAt(g,"连续位移门槛 (拍)",462,27,140,22);
            rRun=ComboAt(g,462,54,124,26);
            for(int i=8;i<=248;i+=8) rRun.Items.Add(i);
            rRun.SelectedIndex=4;
            rRun.SelectedIndexChanged+=delegate {MarkDirty();};
            rNote=LabelAt(p,"",32,191,596,42);
            rNote.ForeColor=Theme.Muted;
            rPeriod.ValueChanged+=delegate { if (rGate.Checked) UpdateGateNote(); };
            rGain.ValueChanged+=delegate { UpdateRunAvailability(); if (rGate.Checked) UpdateGateNote(); };
            var stats=GroupAt(p,"相位参考与运动计数",28,242,608,189);
            rMeasure=ButtonAt(stats,"采样 2 秒",466,20,120,28);
            tip.SetToolTip(rMeasure,"W255 及以上支持主机计数。保持窗口在前台并持续快速移动。主机位移只统计这只鼠标的非零 Raw Input，不能直接测量 USB 轮询频率。");
            rMeasure.Click+=delegate {MeasureR1();};
            rRestoreAxis=ButtonAt(stats,"恢复方向",466,58,120,28);
            tip.SetToolTip(rRestoreAxis,"重新初始化传感器。已接管时按当前参数重新接管，不写配置档。");
            rRestoreAxis.Click+=delegate { RestoreAxis(); };
            rProbe=ButtonAt(stats,"只读探针",466,96,120,28);
            tip.SetToolTip(rProbe,"手动读取诊断页 4（delivery 计数）与页 8（配置字）并以十六进制转储。只读、无写入、不自动轮询。");
            rProbe.Click+=delegate { ProbeR1(); };
            rPresetCont=ButtonAt(stats,"预设：连续稳妥",330,20,120,28);
            tip.SetToolTip(rPresetCont,"关闭逐拍门控与自适应，填入 20 µs、U 91、增益 2、门槛 24，空闲流探针关闭。保留高级调节和接管开关。点击 APPLY 后写入。");
            rPresetCont.Click+=delegate { FillR1Preset(0); };
            rPreset=ButtonAt(stats,"预设：自适应建议",330,58,120,28);
            tip.SetToolTip(rPreset,"启用逐拍和自适应，填入 20 µs、U 91、增益 2、门槛 24，空闲流探针关闭。保留高级调节和接管开关。点击 APPLY 后写入。");
            rPreset.Click+=delegate { FillR1Preset(1); };
            rPresetGate=ButtonAt(stats,"预设：门控默认",330,96,120,28);
            tip.SetToolTip(rPresetGate,"只启用逐拍门控（默认 lead U 91），填入 20 µs、增益 2、门槛 24，空闲流探针关闭。点击 APPLY 后写入。");
            rPresetGate.Click+=delegate { FillR1Preset(2); };
            rPresetSafe=ButtonAt(stats,"预设：门控保守",330,134,120,28);
            tip.SetToolTip(rPresetSafe,"只启用逐拍门控，提前释放（U 88，lead 更大、迟到容忍更高），填入 20 µs、增益 2、门槛 24，空闲流探针关闭。点击 APPLY 后写入。");
            rPresetSafe.Click+=delegate { FillR1Preset(3); };
            rStats=LabelAt(stats,"",18,19,300,160);
            tip.SetToolTip(rStats,"W264 及以上自适应模式显示本机 RF 接口返回 1 和其他返回值的次数，包含其他业务，不代表接收器确认。跨拍为辅助操作越过周期的次数。跳过后的阶段名是最近一次超时位置。END/服务为最近一次位移读取的两个计时器读数，每微秒 16 tick。");
            rStats.Font=new Font("Microsoft YaHei UI",9);
            LabelAt(p,"帧标记用于估计相位，无法直接测量曝光。W244 起断电后需重新应用时序参数并手动接管。",32,436,610,34).ForeColor=Theme.Muted;
            BuildAutoRecoveryControls(p);
            ClearR1();
            return p;
        }
        void ClearR1() {

            rProbe.Visible=rProbe.Enabled=false;
            rRestoreAxis.Visible=rRestoreAxis.Enabled=rPreset.Visible=rPreset.Enabled=rPresetCont.Visible=rPresetCont.Enabled=rPresetGate.Visible=rPresetGate.Enabled=rPresetSafe.Visible=rPresetSafe.Enabled=false;
            rAdaptive.Visible=false; rAdaptive.Checked=false;
            rGate.Visible=false; rGate.Checked=false;
            rIdle.Visible=false; rIdle.Checked=false;
            rEnable.Enabled=rPhase.Enabled=rPeriod.Enabled=rGain.Enabled=rRun.Enabled=rMeasure.Enabled=false;
            rState.Text=""; if(chkSensorLock!=null) chkSensorLock.Text="SensorLock (硬件五相)";
            rHeader.Text="R1   /   W235 – W293";
            rStats.Text="请连接支持 R1 的鼠标并重新读取。";
            rNote.Text="有线优先。使用无线时保留 Crystal 接收器并拔掉鼠标线。";
        }
        void SyncR1(bool active) {
            if (rEnable==null) return;
            rSync=true;
            rEnable.Checked=st.Cfg.R1 && active;
            rEnable.Enabled=st.Cfg.R1 && chkSensorLock.Enabled && canWrite;
            rGate.Enabled=rEnable.Enabled && st.Cfg.Schema>=0x238;
            rAdaptive.Enabled=rEnable.Enabled && st.Cfg.Schema>=0x239 && !SensorCfg.FaultAdaptiveSchema(st.Cfg.Schema);
            rIdle.Enabled=rEnable.Enabled && st.Cfg.Schema>=0x25d && st.Cfg.Schema!=0x260;
            // Presets/probe must not inherit the adaptive fault
            // block: on W271-W290 the adaptive preset fills
            // gate-only and the read-only probe still works.
            rPreset.Enabled=rPresetCont.Enabled=rPresetGate.Enabled=rPresetSafe.Enabled=rProbe.Enabled=rEnable.Enabled && st.Cfg.Schema>=0x241;
            rSync=false;
        }
        void FillR1Preset(int which) {
            if (!rPreset.Enabled || st.Cfg.Schema<0x241 || loading) return;
            int[] v=R1PresetTable[which];
            if (v[1]!=0 && !SensorCfg.FaultAdaptiveSchema(st.Cfg.Schema)) { rGate.Checked=true; rAdaptive.Checked=true; }
            else if (v[1]!=0) { rAdaptive.Checked=false; rGate.Checked=true; }
            else { rAdaptive.Checked=false; rGate.Checked=v[0]!=0; }
            rIdle.Checked=false;
            rPhase.Value=v[2]; rPeriod.Value=v[3]; rGain.Value=v[4];
            rRun.SelectedItem=v[5];
            string[] names=new string[]{"连续稳妥","自适应建议","门控默认","门控保守"};
            rStats.Text="已填入预设："+names[which]+"。确认允许接管后点击 APPLY。";
        }
        void ProbeR1() {
            // Read-only register probe (configurator 1.68): manual
            // click only, GET pages 4/8, zero writes, no polling.
            if (!rProbe.Enabled || loading) return;
            try {
                string text="只读探针（手动触发，无写入）";
                foreach (int page in new int[]{4,8}) {
                    int[] w=dev.ProbePage(page);
                    text+="\n页"+page+":";
                    for (int i=0;i<w.Length;i++)
                        text+=(i%4==0 ? "\n" : " ")+w[i].ToString("X8");
                }
                rStats.Text=text;
            } catch (Exception ex) { rStats.Text="只读探针失败："+ex.Message; }
        }
        void UpdateRunAvailability() {
            // Preserve the selected threshold in the payload even while gain is zero.
            rRun.Enabled=rGain.Enabled && st.Cfg.Schema>=0x231 && rGain.Value!=0;
            tip.SetToolTip(rRun,rGain.Value==0 ? "增益为 0 时保留门槛，恢复增益后生效。" :
                st.Cfg.Schema>=0x24c && rAdaptive.Checked ? "同向前 3 票每票 1 分，此后每票 4 分，回到起始 U 的方向每票 8 分。净分达到门槛时中心 U 调整一级。" :
                st.Cfg.Schema>=0x243 && rAdaptive.Checked ? "同向前 5 票各 1 分，之后每票 4 分。净分达到门槛时中心 U 调整一级。跨过早标记时单独重新捕获。" :
                st.Cfg.Schema==0x242 && rAdaptive.Checked ? "同向前 3 票各 1 分，之后每票 4 分，向起始 U 回调时每票 8 分。净分达门槛后中心 U 调整一级。" :
                st.Cfg.Schema==0x241 && rAdaptive.Checked ? "同向第 6 次起每次计 4 分，反向重新计次。净分达到门槛后中心 U 调整一级。" :
                st.Cfg.Schema==0x240 && rAdaptive.Checked ? "早晚差达到此值，中心 U 调整一级。" : "连续强位移达到此拍数后允许反馈调节。");
        }
        void UpdateGateNote() {
            // Fault warnings must show in every mode, not only
            // adaptive: dispatcher-dead and adaptive-fault
            // schemas otherwise look healthy in gate/continuous.
            string warn=(st.Cfg.Schema==0x249 ? "警告：W261 启用 SensorLock 即死机（守卫覆写 ISR 未保存的 r7，全模式），不要刷/不要用，请升级 W293。" : "")+(st.Cfg.Schema>=0x25b && st.Cfg.Schema<=0x267 ? "警告：W280–W292 arm 时 BUSY 占用门控失效，请升级 W293。" : "")+(st.Cfg.Schema>=0x25d && st.Cfg.Schema<=0x262 ? "警告：W282–W287 分发页号提取错误，GET/APPLY 路由失效，请升级 W293。" : "")+
                (SensorCfg.FaultAdaptiveSchema(st.Cfg.Schema) ? "警告：W271–W290 自适应守卫 cbz 截断且 edge pop 返回栈字，自适应请升级 W293；连续/门控不受影响。" : "")+(st.Cfg.Schema>=0x255 && st.Cfg.Schema<=0x257 ? "警告：W273/W274/W276 深度≥2 合并分支误编码跳野（全模式），不要刷/不要用，请升级 W293。" : "");
            bool edge=st.Cfg.Schema>=0x240 && rAdaptive.Checked;
            rRunTitle.Text=edge && st.Cfg.Schema>=0x241 ? "净偏差门槛 (分)" : edge ? "净偏差门槛 (拍)" : "连续位移门槛 (拍)";
            UpdateRunAvailability();
            if (edge) {
                rPeriodTitle.Text="起始周期 U";
                if (st.Cfg.Schema>=0x244) {
                    rNote.Text=(st.Cfg.Schema>=0x255 && st.Cfg.Schema<=0x257 ? "警告：W273/W274/W276 深度≥2 合并分支误编码跳野（全模式），不要刷/不要用，请升级 W293。" : "")+(st.Cfg.Schema>=0x25b && st.Cfg.Schema<=0x267 ? "警告：W280–W292 arm 时若 SPI BUSY 被占用会忽略门控并发写同步表，请升级 W293。" : "")+(st.Cfg.Schema>=0x253 && st.Cfg.Schema<=0x265 ? "警告：W271–W290 自适应守卫 phase0 cbz 截断（W290 已修）且 W276–W290 自适应 edge pop 返回栈字（W291 修复），自适应请升级 W293；连续/门控不受影响。" : "")+(st.Cfg.Schema==0x268 ? "每拍一次位移、两组帧标记。W293 sync BUSY 占用门控修复版：W280–W292 的 occupied cbnz 被汇编器截断，arm 时 BUSY 被占用仍并发写同步表；本版改 cmp/bne，池 33B。delivery primask/edge pop/守卫 cbz/空样本 XY 清零/分发修复/合并屏障/分桶/lead/空闲探针（默认关）继承 W292，接收器转发未实机验证。曝光尚未实测。" : st.Cfg.Schema==0x267 ? "每拍一次位移、两组帧标记。W292 delivery primask 修复版：W276 瘦身删 mrs/cpsid 却保留 msr primask,r7，r7 为调用者任意值（现调用方 r7=4 偶数潜伏，奇数会关中断返回）；本版删除 msr，池 37B。自适应 edge pop/守卫 cbz/空样本 XY 清零/分发修复/合并屏障/分桶/lead/空闲探针（默认关）继承 W291，接收器转发未实机验证。曝光尚未实测。" : st.Cfg.Schema==0x266 ? "每拍一次位移、两组帧标记。W291 自适应 edge pop 返回修复版：W276 slim edge 只 push r7 却 pop {r7,pc}，返回调用者栈字（ISR 保存的 r0）且 sp 偏移；本版 push {r7,lr} 同码长修复。守卫 cbz/空样本 XY 清零/分发修复/合并屏障/分桶/lead/空闲探针（默认关）继承 W290，接收器转发未实机验证。曝光尚未实测。" : st.Cfg.Schema==0x265 ? "每拍一次位移、两组帧标记。W290 自适应守卫 phase0 cbz 截断修复版：cbz 够不到 ok274 且汇编器静默截断偏移，W271 起准时 phase0 事件落入守卫中段；本版改 cmp/beq 同码长修复。空样本 XY 清零/分发修复/合并屏障/分桶/lead/空闲探针（默认关）继承 W289，接收器转发未实机验证。曝光尚未实测。" : st.Cfg.Schema==0x264 ? "每拍一次位移、两组帧标记。W289 空首样本/探针 XY 清零版：存入样本不再携带空帧 XY，合并基与探针报告由构造为零；分发修复/合并屏障/分桶/lead/空闲探针（默认关）继承 W288，接收器转发未实机验证。曝光尚未实测。" : st.Cfg.Schema==0x263 ? "每拍一次位移、两组帧标记。W288 分发页号提取修复版：W282–W287 的 GET/APPLY 路由失效（页号未减 magic），本版恢复；空 spare XY 清零/合并屏障/分桶/lead/空闲探针（默认关）继承 W287，接收器转发未实机验证。曝光尚未实测。" : st.Cfg.Schema==0x262 ? "警告：W282–W287 分发页号提取错误，GET/APPLY 路由失效，请升级 W293。每拍一次位移、两组帧标记。W287 空 spare XY 清零版：深度1 空样本存入时 XY 清零，运动合并基由构造为零；合并屏障/分桶/lead/空闲探针（默认关）继承 W286，接收器转发未实机验证。曝光尚未实测。" : st.Cfg.Schema==0x261 ? "警告：W282–W287 分发页号提取错误，GET/APPLY 路由失效，请升级 W293。每拍一次位移、两组帧标记。W286 空闲探针移位回退版：恢复 W284 的 gate 位检查，探针只在连续模式触发；W285 探针移位错误不要开启。合并屏障/分桶/lead 继承 W284，接收器转发未实机验证。曝光尚未实测。" : st.Cfg.Schema==0x260 ? "警告：W282–W287 分发页号提取错误，GET/APPLY 路由失效，请升级 W293。警告：W285 空闲探针移位错误，门控/自适应下会误触发、连续模式会被看门狗计数抑制，不要开启空闲探针（本配置器已禁用勾选，APPLY 会清除），请升级 W293。每拍一次位移、两组帧标记。曝光尚未实测。" : st.Cfg.Schema==0x25f ? "警告：W282–W287 分发页号提取错误，GET/APPLY 路由失效，请升级 W293。每拍一次位移、两组帧标记。W284 合并屏障版：深度≥2 的空/抬鼠样本不再合并进 spare 位移，屏障命中计数（饱和字节，采样显示）；点击/滚轮走原厂独立路径不经合并。空闲流探针（默认关）/分桶/lead 继承 W283，接收器转发未实机验证。曝光尚未实测。" : st.Cfg.Schema==0x25e ? "警告：W282–W287 分发页号提取错误，GET/APPLY 路由失效，请升级 W293。每拍一次位移、两组帧标记。W283 stall 纪元重置版：arm 时 stall streak 与其他门控计数同纪元清零，64 拍看门狗不再跨 arm 提前重开；空闲流探针（默认关）/分桶/lead 继承 W282，接收器转发未实机验证。曝光尚未实测。" : st.Cfg.Schema==0x25d ? "警告：W282–W287 分发页号提取错误，GET/APPLY 路由失效，请升级 W293。每拍一次位移、两组帧标记。W282 空闲流探针版（默认关）：连续模式空闲拍可发零位移空报告并计数，接收器转发未实机验证，开启风险见探针提示；跳过分桶、lead 调节与看门狗继承 W281。自适应采样不再显示跳过阶段名。曝光尚未实测。" : st.Cfg.Schema==0x25c ? "每拍一次位移、两组帧标记。W281 跳过分桶版：门控丢失拍按迟到关门/迟到释放/极端迟到/其他分桶计数（饱和字节，采样页显示增量），计数恒等式与迟到强制释放、lead 调节、64 拍看门狗继承 W280；自适应采样阶段首/末地址细化取消。曝光尚未实测。" : st.Cfg.Schema==0x25b ? "每拍一次位移、两组帧标记。审计修复版：自适应守卫迟到/跨拍路径修复（W276–W279 自适应模式不要刷，存在 INVSTATE fault）；门控关门 256 tick、迟到段强制释放不再永久暂停；门控 Period 改为释放 lead 调节（91=101.8 µs，有效 80–92，U 固定 91）；计数恒等式与 64 拍帧进度看门狗。曝光尚未实测。" : (st.Cfg.Schema>=0x257 && st.Cfg.Schema<=0x25a ? "警告：W276–W279 自适应模式不要刷/不要用，守卫迟到/跨拍路径存在 INVSTATE fault，请升级 W293。" : "")+(st.Cfg.Schema==0x25a ? "每拍一次位移、两组帧标记。行为与 W278 相同（PureSync 快门门控/自适应/连续三模式不变），仅回收代码池空间（总剩余 142B、最大连续 64B）为 lead 可调预留。曝光尚未实测。" : st.Cfg.Schema==0x259 ? "每拍一次位移、两组帧标记（自适应模式同 W277）。取消自适应、只保留逐拍门控即 PureSync 快门门控：关门 288 tick、释放 400 tick（下一读前 101.8 µs），U 固定 91、投票冻结。曝光尚未实测。" : st.Cfg.Schema==0x258 ? "每拍一次位移、两组帧标记。行为与 W276 相同（worker 排空合并、三合并计数可读），仅回收代码池空间并修复深度2 合并分支编码。stale 保中心、carryover 关闭、阈值 1984、领先 +48 继承。曝光尚未实测。" : st.Cfg.Schema==0x257 ? "每拍一次位移、两组帧标记。worker 排空合并：接管中队列积压的同 token 样本合并为一报，消除停滞后的背靠背突发；深度2/投票失效/worker 合并计数可在采样中读出。stale 保中心、carryover 关闭、阈值 1984、领先 +48 继承。曝光尚未实测。" : "")+(st.Cfg.Schema==0x256 ? "每拍一次位移、两组帧标记。静止后保留已学习帧相位中心，不再跳回种子；投票失效有计数。carryover 关闭、阈值 1984、领先 +48、队列合并继承。曝光尚未实测。" : st.Cfg.Schema==0x255 ? "每拍一次位移、两组帧标记。大救援偏移的标记端点不再被下一拍继承投票；生产者合并尾拆分抗碎片。阈值 1984、领先 +48、队列合并继承。曝光尚未实测。" : st.Cfg.Schema==0x254 ? "每拍一次位移、两组帧标记。守卫救援阈值与领先量按发布延迟分析收紧（phase0 阈值 1984、领先 +48），慢性延迟上限提高；极端迟到改写下一拍早期、大救援偏移不投票、队列满合并位移均继承。曝光尚未实测。" : st.Cfg.Schema==0x253 ? "每拍一次位移、两组帧标记。极端迟到辅助相位改写到下一拍早期（96）而非封顶过期值；大救援偏移的样本不参与帧相位投票；投票 TARGET 钳制非对称（1448–1736）；深度2队列满时合并位移而非丢弃。守卫不中止链路、停启对不可达、07:42 隔拍限频均继承。曝光尚未实测。" :
                    st.Cfg.Schema==0x252 ? "每拍一次位移、两组帧标记。迟到的辅助相位在本拍内救援：比较值改写到捕获时刻 +64 tick（封顶 1920）再发布，不再发布已过期比较值滑到下一拍造成精确 4 kHz；跨拍辅助 END 同样救援。守卫不中止链路、停启对不可达、待解码缓存、07:42 隔拍限频与投票映射均继承。曝光尚未实测。" :
                    st.Cfg.Schema==0x251 ? "每拍一次位移、两组帧标记。截止守卫不再中止链路：捕获超时、跨拍或迟到只计入诊断计数（读取照常 8 kHz 送出，跳过不再导致丢拍）；首个有线 SOF 参考直接锚定，参考闭环可自举。停启对不可达、待解码缓存、07:42 隔拍限频、捕获等待 8 次读取与投票映射均继承。曝光尚未实测。" :
                    st.Cfg.Schema==0x250 ? "每拍一次位移、两组帧标记。逐帧/门控模式不再发送 07:40 停启对（W234 实测重启延迟 L≈100-105 µs，是此前 4 kHz 与冻结的根源）；标记读在所有模式下可用，投票映射与 W267 一致。待解码缓存保留非抬鼠样本，07:42 写入隔拍限频，捕获等待 8 次读取。曝光尚未实测。" :
                    st.Cfg.Schema==0x24f ? "每拍一次位移、两组帧标记。待解码缓存保留非抬鼠样本，07:42 写入隔拍限频，捕获等待放宽至 8 次读取；跨拍时优先恢复位移。标记用于估算相位，曝光尚未实测。" :
                        st.Cfg.Schema==0x24e ? "每拍一次位移、两组帧标记。跨拍时优先恢复位移。标记用于估算相位，曝光尚未实测。" :
                        st.Cfg.Schema>=0x24c ? "每拍先读位移，再读两组帧标记。超时跳过辅助操作。" :
                        st.Cfg.Schema==0x24b ? "每拍先读一次位移，再读三组帧标记。错过窗口时丢弃本组观测，下一拍重试周期写入。" :
                        st.Cfg.Schema==0x24a ? "每拍一次位移、三次帧标记。SPI 中断保持 0x20。修复 W261：守卫误用了 ISR 未保存的 r7，启用锁定后第一拍就会打崩被打断代码导致整机死机。现在守卫只用保存集内的寄存器，回绕感知推进语义不变。" :
                        st.Cfg.Schema==0x249 ? "W261 帧标记模式启用接管可能导致死机。请先升级鼠标固件。" :
                        st.Cfg.Schema==0x248 ? "每拍一次位移、三次帧标记。SPI 中断保持 0x20，接管中断出口按原厂顺序恢复射频泵与调度 poke（先处理后泵+poke），读样不被泵拖延且 RTOS 调度不受影响。" :
                        st.Cfg.Schema==0x247 ? "每拍一次位移、三次帧标记。SPI 中断保持 0x20，接管中断出口按原厂顺序恢复射频泵（先处理后泵），读样不再被泵拖延。" :
                        st.Cfg.Schema==0x246 ? "每拍一次位移、三次帧标记。SPI 中断保持 0x20，接管中断恢复原厂射频泵与调度 poke，无线发送环不再积压。" :
                        st.Cfg.Schema==0x245 ? "每拍一次位移、三次帧标记。无线时 SPI 中断保持原厂优先级，优先射频，辅助跳过可能增加。" : "每拍一次位移、三次帧标记。时间不足时跳过剩余辅助操作。"))+
                        (rGain.Value==0 ? "固定 U，仍统计标记。" :
                        st.Cfg.Schema>=0x256 ? "同向第 4 票起增益加 1，连续 12 拍无法判向时保留已学习中心 U（不重置）。" :
                        st.Cfg.Schema>=0x24c ? "同向第 4 票起增益加 1，连续 12 拍无法判向时重置中心 U。" :
                        "前 3 拍将起始 U 降一级。连续 20 拍无法判向时重置中心 U。");
                    return;
                }
                if (st.Cfg.Schema==0x243) {
                    rNote.Text="每拍读取三次帧标记、一次位移。"+
                        (rGain.Value==0 ? "固定 U，仍统计标记。" :
                         "小偏差时减小首次修正，偏差大时加快追踪。连续 16 拍无法判向时重置中心 U。");
                    return;
                }
                if (st.Cfg.Schema==0x242) {
                    rNote.Text="双帧标记 · 每拍一次位移读取。"+
                        (rGain.Value==0 ? "固定 U，仍统计标记。" :
                        "同向第 4 票起加大修正，向起始 U 回调时加快。标记重复时最多维持 2 拍。");
                    return;
                }
                if (st.Cfg.Schema==0x241) {
                    rNote.Text="双帧标记 · 补偿周期写入延迟。建议 U 91、增益 2、门槛 24。"+
                        (rGain.Value==0 ? "增益 0 固定 U，保留观测。" :
                         "同向第 6 次起按 4 分计，修正量加 1。");
                    return;
                }
                rNote.Text="每拍读两次帧标记，不暂停。建议 U 91、增益 2、门槛 24。"+
                    (rGain.Value==0 ? "增益 0 仅观测，固定 U。" :
                    "早晚次数差达到门槛时调整中心 U。");
                return;
            }
            if (st.Cfg.Schema>=0x25b && rGate.Checked && !rAdaptive.Checked) {
                rPeriodTitle.Text="释放 lead（门控）";
                double lead=(1629+16*(Math.Min(92,(int)rPeriod.Value)-91))/16.0;
                rNote.Text=warn+"PureSync 快门门控（实验）：每拍读后关门 256 tick，释放 lead "+lead.ToString("F1")+" µs（Period 91=101.8 µs，有效 80–92，越大 lead 越大，>92 固件钳制；U 固定 91）。迟到段强制释放，不再永久暂停；连续 64 拍无运动看门狗重开门（静止时恢复计数也会增长）。采样看关门/释放/跳过/恢复增量与 pending"+(st.Cfg.Schema>=0x25c ? "，跳过按迟到关门/迟到释放/极端迟到/其他分桶" : "")+"；若无法移动，完全断电后重连。曝光尚未实测。";
                return;
            }
            if (st.Cfg.Schema>=0x259 && rGate.Checked && !rAdaptive.Checked) {
                rPeriodTitle.Text="固定 U（门控）";
                rNote.Text=warn+"PureSync 快门门控（实验）：每拍读后关门 07:40=41（288 tick），释放 07:40=40（400 tick，下一读前 101.8 µs）；U 固定 91，标记读跳过、投票冻结。迟到段跳过并计数。采样看关门/释放/跳过增量；若无法移动，完全断电后重连。曝光尚未实测。";
                return;
            }
            if (st.Cfg.Schema>=0x23F) {
                rPeriodTitle.Text=rAdaptive.Checked ? "初始窗口 U" : rGate.Checked ? "释放时刻 U" : "周期基值 U";
                double release=((st.Cfg.Schema>=0x24b ? 576 : 304)+(rAdaptive.Checked ? 210-2*(int)rPeriod.Value : 2*(int)rPeriod.Value-160))/16.0;
                rNote.Text=warn+(!rGate.Checked ? "连续模式 · 倍率 1。U 越大，帧周期越长。增益 0 固定周期。"+(st.Cfg.Schema>=0x25d ? (st.Cfg.Schema==0x260 ? "W285 空闲探针移位错误，已禁用，不要开启，请升级 W293。" : rIdle.Checked ? "空闲流探针已开：空闲拍发零位移空报告，接收器转发未实机验证，可能被丢弃/合并/限速。" : "空闲流探针默认关。") : "") :
                    "读后短暂停顿，初始释放点 "+release.ToString("F2")+" µs。空读或抬鼠后连续 4 拍有效运动再恢复。"+
                    (rGain.Value==0 ? "增益 0 固定释放点。" : rAdaptive.Checked ?
                    "达标后缩窗，失败回退等待 "+(rGain.Value==1 ? "32" : "16")+" 组。" : "达标后孤立空读会提前释放。"));
                return;
            }
            if (rAdaptive.Checked) {
                rPeriodTitle.Text="初始窗口 U";
                if (st.Cfg.Schema>=0x23B && rGain.Value>0) {
                    if (st.Cfg.Schema>=0x23C) {
                        rNote.Text="初始 "+(2*(int)rPeriod.Value-103)+" µs。达标缩 "+(4*(int)rGain.Value)+
                            " µs，连续运动每 8 拍再缩。失败回退后等 "+(rGain.Value==1 ? "32" : "16")+
                            " 组，上限等 8 组，上限仍空读则等 1 组。";
                        return;
                    }
                    rNote.Text="初始 "+(2*(int)rPeriod.Value-103)+" µs。强位移达门槛后缩 "+(4*(int)rGain.Value)+
                        " µs，连续运动每 8 拍再缩。缩窗空读后回退，等 "+(rGain.Value==1 ? "32" : "8 或 16")+
                        " 组再试。无位移不等于漏帧。";
                    return;
                }
                rNote.Text="先释放再暂停 · 初始窗口 "+(2*(int)rPeriod.Value-103)+" µs。"+
                    (rGain.Value==0 ? "增益 0 固定窗口，门槛不参与调节。" :
                     "位移达门槛后缩短 "+(4*(int)rGain.Value)+" µs。"+(rGain.Value==1 ? "空读后扩大并保持。" : "空读后扩大，每 8 组连续位移重新探测。"))+
                    "依赖暂停后保留位移，探测可能漏帧。";
                return;
            }
            rPeriodTitle.Text=rGate.Checked ? "门控 U（越大越晚）" : "周期基值 U";
            if(st.Cfg.Schema<0x238) return;
            rNote.Text=rGate.Checked ?
                "逐拍门控 · 读后暂停，定时释放。U 控制释放点（U − 48）µs，增益决定空读后提前量。断电回连续模式。门控次数不能证明曝光锁定。" :
                "连续模式 · U 调节传感器周期。勾选逐拍门控后点击 APPLY，可对比两种模式。高级调节断电保留。";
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
            rPhase.Enabled=edit;
            rPeriod.Enabled=rGain.Enabled=edit && c.Schema!=0x236;
            UpdateRunAvailability();
            if (c.Schema>=0x234) {
                cboDownshift.SelectedIndex=(c.LegacyFlags>>2)&3;
                cboSmoothFix.SelectedIndex=(c.LegacyFlags&0x20)!=0 ? 1 : 0;
                cboDead.SelectedIndex=(c.LegacyFlags>>6)&3;
                cboHigh.SelectedIndex=c.LegacyHighDpi;
            } else { c.LegacyFlags=0; c.LegacyHighDpi=0; }
            rNote.Text=dev.Receiver && c.Schema<0x232 ?
                "当前版本可无线读取、启动和停止。调整参数请接线，或将鼠标升级至 W237。" :
                c.Schema==0x237 ? "W242 实验版 · 持续移动达门槛后，单次空读再恢复运动时降低 U，持续 14 个连续运动拍。U 下限 80，增益 0 固定 U。高级调节断电保留。" :
                c.Schema==0x236 ? "W241 固件未执行 U、增益和门槛设置，当前仅可调整读相位与高级调节。" :
                c.Schema==0x235 ? "高级调节保存在鼠标 MRAM，接管时恢复。固定 FPS 与动态 U 互斥。" :
                c.Schema>=0x234 ? "旧调节可用：CPI 降档、Set-down 平滑、死区、高 DPI 滤波随 APPLY 一起写入。固定传感器 FPS 在 R1 下仍禁用。" :
                "修改后点击 APPLY。相位指读取完成的目标时刻。增益为 0 时保持周期基值。";
            rAdaptive.Text=c.Schema>=0x240 ? "自适应帧同步（实验）" : "自适应窗口（实验）";
            rGate.Text=c.Schema>=0x259 ? "逐拍门控 PureSync（实验）" : c.Schema>=0x240 ? "逐拍控制（实验）" : "逐拍门控（实验）";
            tip.SetToolTip(rAdaptive,c.Schema>=0x24c ? "早晚两次读帧标记估算相位。增益 0 固定周期。无有效标记时无法确认帧同步。" : c.Schema>=0x24a ?
                "每拍读三次标记。增益非零时，同向前两票减一级修正，最低一级。已有方向且变化落在早、中标记之间时，增益加 4。U 限于 80–105。" : c.Schema==0x249 ?
                "每拍读三次标记。增益非零时，同向前两票减一级修正，最低一级。已有方向且变化落在早、中标记之间时，增益加 4。U 限于 80–105。" : c.Schema==0x246 ?
                "每拍读三次标记。增益非零时，同向前两票减一级修正，最低一级。已有方向且变化落在早、中标记之间时，增益加 4。U 限于 80–105。" : c.Schema==0x245 ?
                "每拍读三次标记。无线时 SPI 中断保持原厂优先级避免抢占射频；增益非零时同向前两票减一级修正，最低一级。U 限于 80–105。" : c.Schema==0x244 ?
                "增益非零时，同向前两票减一级修正，最低一级。已有方向且变化落在早、中标记之间时，增益加 4。U 限于 80–105。" : c.Schema==0x243 ?
                "每拍读三次标记。增益非零且已有有效方向时，早、中标记间的有效变化额外加 6 级修正。连续 6 拍无法判向时尝试起始 U 附近的值。U 限于 80–105。" : c.Schema>=0x241 ? "每拍读取两次帧标记。连续 12 拍无法判断时，从起始 U 重新捕获。每拍只读一次位移。" : c.Schema==0x240 ? "启用后用帧标记调节周期，替代逐拍暂停。建议先试 U 91、增益 2、门槛 24。" : c.Schema==0x23F ? "自动调整释放时刻。U 越大，初始采集窗口越长。" : "先释放再暂停，下一拍读取。");
            rAdaptive.Visible=c.Schema>=0x239;
            rAdaptive.Checked=c.Adaptive;
            rGate.Visible=c.Schema>=0x238;
            rGate.Checked=c.Gate;
            rIdle.Visible=c.Schema>=0x25d;
            rIdle.Checked=c.Schema>=0x25d && c.Schema!=0x260 && (c.LegacyFlags&0x10)!=0;
            UpdateGateNote();
            rRestoreAxis.Visible=rPreset.Visible=rPresetCont.Visible=rPresetGate.Visible=rPresetSafe.Visible=rProbe.Visible=c.Schema>=0x241;
            rRestoreAxis.Enabled=c.Schema>=0x241 && edit && (c.Mode==0 || c.Mode==3);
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
            if (rIdle!=null && rIdle.Checked && st.Cfg.Schema>=0x25d && st.Cfg.Schema!=0x260) f|=0x10;
            f |= (Math.Min(2,Math.Max(0,cboDead.SelectedIndex))&3)<<6;
            return f;
        }
        byte[] R1Payload() {
            int schema=st.Cfg.Schema;
            int run=schema==0x230 ? 0 : (rRun.SelectedIndex+1)*8;
            if (schema>=0x234) {
                byte[] data=SensorCfg.PackR1Ex(schema,(int)rPhase.Value,(int)rPeriod.Value,(int)rGain.Value,
                    run,LegacyFlagsFromUi(),Math.Min(4,Math.Max(0,cboHigh.SelectedIndex)));
                if (schema>=0x238 && rGate.Checked) data[0]|=128;
                if (schema>=0x239 && rGate.Checked && rAdaptive.Checked && !SensorCfg.FaultAdaptiveSchema(schema)) data[1]|=128;
                if (schema>=0x259 && schema<=0x25a && rGate.Checked && !rAdaptive.Checked) data[1]=91;
                return data;
            }
            return SensorCfg.PackR1(schema,(int)rPhase.Value,(int)rPeriod.Value,(int)rGain.Value,run);
        }
        bool MatchesR1(SensorCfg c) {
            bool ok=c.R1 && c.Gate==rGate.Checked && c.Adaptive==(rAdaptive.Checked && !SensorCfg.FaultAdaptiveSchema(c.Schema)) && c.Schema==st.Cfg.Schema && c.Phase==rPhase.Value && c.Period==(c.Schema>=0x259 && c.Schema<=0x25a && rGate.Checked && !rAdaptive.Checked ? 91 : rPeriod.Value) &&
                c.Gain==rGain.Value && (c.Schema==0x230 || c.Run==(rRun.SelectedIndex+1)*8);
            if (ok && c.Schema>=0x234)
                ok=c.LegacyFlags==LegacyFlagsFromUi() &&
                   c.LegacyHighDpi==Math.Min(4,Math.Max(0,cboHigh.SelectedIndex));
            return ok;
        }
        public static int EndError(int measured,int target) {
            return (measured-target+187)%125-62;
        }
        public static int DeadlineSkips(int first,int last) {
            return ((last>>16)-(first>>16))&65535;
        }
        // Merge-barrier counter is a saturating byte at HW+145
        // (delivery word6 byte1); mask the delta like the gate
        // buckets so an arm-epoch reset cannot display negative.
        public static int BarrierDelta(int first,int last) {
            return ((last>>8)-(first>>8))&255;
        }
        static uint Delta(int[] a,int[] b,int k) { return unchecked((uint)(b[k]-a[k])); }
        void RestoreAxis() {
            if (dirty || loading || preview || !canWrite || !dev.IsOpen) {
                rStats.Text="请先应用更改或重新读取。"; return;
            }
            try {
                dev.RestoreR1Axis(st.Cfg,st.Profile);
                rStats.Text="传感器已重新初始化，配置保留。请移动鼠标确认方向。";
            } catch (Exception ex) {
                LoadFromDevice();
                rStats.Text="恢复方向未完成，"+ex.Message;
            }
        }
        public static string DeliverySummary(int[] first,int[] last,double seconds,bool rf) {
            if (first==null || last==null || first.Length!=12 || last.Length!=12 ||
                (first[0]&255)!=3 || (last[0]&255)!=3 || (first[10]>>8)!=(last[10]>>8) ||
                !(seconds>0 && seconds<7)) throw new IOException("采样期间配置改变");
            uint reads=Delta(first,last,1),decode=Delta(first,last,2),calls=Delta(first,last,3);
            uint wrap=Delta(first,last,4),reset=Delta(first,last,5);
            // The interval may start with two bursts and eight queued callbacks.
            if (reads==0 || reads>60000 || decode>reads+2 || calls>decode+9 ||
                wrap>reads+1 || reset>60000) throw new IOException("链路计数异常");
            int ok=(last[11]-first[11])&65535, busy=DeadlineSkips(first[11],last[11]);
            return String.Format("读取 {0:F0} · 解码 {1:F0} · 回调 {2:F0} Hz",reads/seconds,decode/seconds,calls/seconds)+
                "\n"+(rf ? "RF 提交 "+ok+" · 非 1 "+busy+" · " : "")+"跨拍 "+wrap+" · 重同步 "+reset;
        }
        async void MeasureR1() {
            if (dirty || loading) {rStats.Text="请先应用更改或重新读取。";return;}
            bool factoryEnabled=btnFactory.Enabled;
            rMeasure.Enabled=btnReload.Enabled=btnFactory.Enabled=tabs.Enabled=false;
            try {
                var sampleClock=System.Diagnostics.Stopwatch.StartNew();
                var a=dev.ReadSensorCfg();
                double firstMid=sampleClock.Elapsed.TotalSeconds/2;
                int[] linkFirst=null;
                double linkMid=0;
                if (a.Schema>=0x24c && (a.Adaptive || (a.Schema>=0x25b && a.Gate) || a.Schema>=0x25d)) {
                    double before=sampleClock.Elapsed.TotalSeconds;
                    linkFirst=dev.DeliveryCounters();
                    linkMid=(before+sampleClock.Elapsed.TotalSeconds)/2;
                }
                var p=a.Schema>=0x235 ? SensorCfg.R1ReferenceFromPage8(a.Words) : dev.R1Reference();
                rStats.Text="请保持窗口在前台，持续快速移动鼠标…";
                string hostRate=null,hostDelta=null;
                using (var rate=a.Schema>=0x243 ? new PulseStudy.MotionRate(this,dev.Receiver) : null) {
                    await System.Threading.Tasks.Task.Delay(2000);
                    if (IsDisposed || Disposing) return;
                    if (rate!=null) {hostRate=rate.Result();hostDelta=rate.Delta();}
                }
                double startLast=sampleClock.Elapsed.TotalSeconds;
                var z=dev.ReadSensorCfg();
                double seconds=(startLast+sampleClock.Elapsed.TotalSeconds)/2-firstMid;
                var q=z.Schema>=0x235 ? SensorCfg.R1ReferenceFromPage8(z.Words) : dev.R1Reference();
                var reads=Delta(a.Words,z.Words,2);var frames=Delta(p,q,1);
                if (!a.SameR1(st.Cfg) || a.Mode!=3 || z.Mode!=3 || !z.SameR1(a) || reads==0 || frames==0 || reads>60000 || frames>60000)
                    throw new IOException("接管中断或计数异常，请重新读取");
                var hit=Delta(a.Words,z.Words,6);var miss=Delta(a.Words,z.Words,5);
                if (hit>reads || miss>reads-hit) throw new IOException("运动计数异常，请重新采样");
                int source=(q[5]>>8)&255;
                uint refs=Delta(p,q,8);
                string name=source==2 ? "RF ACK" : source==1 ? "USB SOF" : "未知";
                bool live=refs>0 && refs<=frames && source==(dev.Receiver?2:1) && ((p[5]>>8)&255)==source && p[3]!=q[3];
                if (z.Schema>=0x23F) {
                    uint decode=Delta(a.Words,z.Words,10), releases=Delta(a.Words,z.Words,7);
                    if (decode>reads+(z.Schema>=0x24e ? 3u : 1u) || releases>reads+1) throw new IOException("计数已重置，请重新采样");
                    int u=z.Words[8]&255;
                    uint late=0;
                    string feedback=null;
                    if (z.Schema>=0x240 && z.Adaptive) {
                        late=Delta(a.Words,z.Words,4);
                        if (late>reads || releases>reads-late) throw new IOException("帧标记计数已重置");
                        feedback="\n标记偏早 "+releases+" · 偏晚 "+late+" · 未判定 "+(reads-late-releases)+
                            "（有效标记 "+(100.0*(late+releases)/reads).ToString("F1")+"%）"+
                            "\n中心 U "+((z.Words[8]>>8)&255)+(z.Schema>=0x244 && u==0 ? " · 周期待重试" : " · 当前 U "+u)+
                            (late+releases==0 ? " · 未检测到有效边沿" : " · 曝光未测");
                    }
                    if (z.Schema>=0x259 && z.Gate && !z.Adaptive) {
                        uint close=Delta(a.Words,z.Words,4);
                        uint release=Delta(a.Words,z.Words,7);
                        int skipped=DeadlineSkips(a.Words[8],z.Words[8]);
                        if (close>reads+1 || release>reads+1 || skipped>reads+1)
                            throw new IOException("门控计数异常，请重新采样");
                        string extra="";
                        if (z.Schema>=0x25b && linkFirst!=null) {
                            var linkLast=dev.DeliveryCounters();
                            int recovery=((linkLast[8]>>16)-(linkFirst[8]>>16))&65535;
                            int pending=(linkLast[9]>>16)&255;
                            long residual=(long)close-release-skipped;
                            extra="\n恢复 "+recovery+"（静止时看门狗重开也会增长）· pending "+pending+
                                (residual==pending ? " · 计数恒等式成立" : " · 计数差 "+residual+"，检查丢失/恢复");
                            if (z.Schema>=0x25f)
                                extra+="\n合并屏障 "+BarrierDelta(linkFirst[6],linkLast[6])+" 次（饱和字节增量，空/抬鼠样本未合并）";
                            if (z.Schema>=0x25c) {
                                int[] bk=new int[4];
                                for (int i=0;i<4;i++) bk[i]=((linkLast[7]>>(8*i))-(linkFirst[7]>>(8*i)))&255;
                                int bsum=bk[0]+bk[1]+bk[2]+bk[3];
                                extra+="\n跳过分桶 其他 "+bk[0]+" · 迟到关门 "+bk[1]+" · 迟到释放 "+bk[2]+" · 极端迟到 "+bk[3]+
                                    (bsum==skipped ? " · 分桶和=跳过" : " · 分桶和 "+bsum+"（饱和或跨纪元时为下限）");
                            }
                        }
                        rStats.Text="PureSync 门控 · 读取 "+(reads/seconds).ToString("F0")+" Hz · 解码 "+(decode/seconds).ToString("F0")+" Hz · 主机 "+hostRate+
                            "\n关门调度 "+close+" · 释放完成 "+release+" · 跳过/迟到 "+skipped+" / 读取 "+reads+
                            "\n命中 "+hit+" · 看门狗 "+((z.Words[0]-a.Words[0])&255)+" · 曝光未测"+extra+
                            (z.Schema<0x25b && release+skipped<close ? " · 有关门未释放，检查跳过" : "");
                        return;
                    }
                    int end=(int)((uint)q[5]>>24);
                    string endText=live && end<125 ? " · END "+end+" µs（偏差 "+EndError(end,z.Phase).ToString("+0;-0;0")+"）" : "";
                    if (z.Schema>=0x244 && z.Adaptive) {
                        int skipped=DeadlineSkips(a.Words[8],z.Words[8]);
                        if (skipped>reads+1) throw new IOException("辅助计数已重置，请重新采样");
                        if (linkFirst!=null) {
                            double before=sampleClock.Elapsed.TotalSeconds;
                            var linkLast=dev.DeliveryCounters();
                            string link=DeliverySummary(linkFirst,linkLast,(before+sampleClock.Elapsed.TotalSeconds)/2-linkMid,dev.Receiver);
                            int missed=z.Schema>=0x25d ? 0 : (linkLast[6]>>16)&255;  // W282 word6 = probe counter
                            bool second=z.Schema<0x25c && ((linkLast[7]>>8)&255)==2;
                            string stage=missed==1 ? "写 U" : missed==2 ? (z.Schema>=0x25c?"地址":second?"末地址":"首地址") :
                                missed==3 ? (z.Schema>=0x25c?"数据":second?"末数据":"首数据") : missed==4 ? "捕获或跨拍" : "";
                            string phaseName=live ? name : refs>0 ? "间歇参考" : "无参考";
                            string status=!live ? "参考未确认" : late+releases==0 ? "无有效边沿" :
                                z.Gain==0 ? "固定 U" : "曝光未测";
                            rStats.Text=phaseName+" "+refs+endText+" · 看门狗 "+((z.Words[0]-a.Words[0])&255)+
                                "\n"+link+
                                "\n命中 "+(hit/seconds).ToString("F0")+" Hz · 空 "+miss+" · 主机 "+hostRate+
                                (hostDelta=="不可用" ? "" : " · Δ "+hostDelta)+
                                "\n偏早 "+releases+" · 偏晚 "+late+" · 有效 "+(100.0*(late+releases)/reads).ToString("F1")+
                                "% · 跳过 "+skipped+"/"+reads+(skipped==0?"":" "+stage)+
                                "\n中心 U "+((z.Words[8]>>8)&255)+(u==0 ? " · 待写" : " · 当前 U "+u)+
                                " · "+status+(z.Schema>=0x257 ?
                                " · 合并 深度2 "+((linkLast[8]-linkFirst[8])&65535)+"/失效 "+(((linkLast[8]>>16)-(linkFirst[8]>>16))&65535)+"/排空 "+((linkLast[9]-linkFirst[9])&65535)+(z.Schema>=0x25f ? "/屏障 "+BarrierDelta(linkFirst[6],linkLast[6]) : "") :
                                " · END/服务 "+linkLast[8]+"/"+linkLast[9]+" tick");
                            return;
                        }
                        string warning = skipped==reads || skipped==reads+1 ? " · 全部超时" :
                            decode+1<reads ? " · 解码落后 "+(reads-decode) : "";
                        rStats.Text=(live ? name : "参考未确认")+" "+refs+" 次"+endText+
                            "\n读取 "+(reads/seconds).ToString("F0")+" Hz · 解码 "+(decode/seconds).ToString("F0")+" Hz"+
                            "\n运动命中 "+(hit/seconds).ToString("F0")+" Hz · 主机位移 "+hostRate+(hostDelta==null?"":" · 单事件Δ "+hostDelta)+
                            "\n辅助跳过 "+skipped+" 拍 · 无运动 "+miss+" 次 · 看门狗 "+((z.Words[0]-a.Words[0])&255)+warning+
                            feedback;
                        return;
                    }
                    string idleText="";
                    if (z.Schema>=0x25d && linkFirst!=null) {
                        int[] linkLast=dev.DeliveryCounters();
                        int probe=((linkLast[6]>>16)-(linkFirst[6]>>16))&65535;
                        idleText="\n空闲流探针 "+probe+" 次（"+((z.LegacyFlags&0x10)!=0 ? "已开" : "默认关")+"；接收器转发未实机验证）"+
                            (z.Schema>=0x25f ? "\n合并屏障 "+BarrierDelta(linkFirst[6],linkLast[6])+" 次（饱和字节增量，空/抬鼠样本未合并）" : "");
                    }
                    rStats.Text=(live ? name : "参考未确认")+" "+refs+" 次"+endText+
                        "\n读取 "+(reads/seconds).ToString("F0")+" Hz · 解码 "+(decode/seconds).ToString("F0")+" Hz"+
                        "\n运动命中 "+(hit/seconds).ToString("F0")+" Hz · 无运动 "+miss+" 次"+(hostRate==null ? "（非丢帧数）" : " · 主机位移 "+hostRate+(hostDelta==null?"":" · 单事件Δ "+hostDelta))+
                        (feedback ?? (z.Gate ? "\n释放 "+releases+" 次 · 恢复剩余 "+z.Words[4]+" 拍"+
                        "\n释放点 "+(((z.Schema>=0x24b ? 576 : 304)+(z.Adaptive ? 107-u : 2*(u-80)))/16.0).ToString("F2")+" µs"+
                        (z.Adaptive ? " · 等待 "+((z.Words[8]>>16)&255)+" 组" : "") : "\n调度 U "+u))+
                        "\n看门狗 "+((z.Words[0]-a.Words[0])&255)+" 次 · 高级调节 0x"+(z.Words[11]&65535).ToString("X4")+idleText;
                    return;
                }
                rStats.Text=(live ? name+" 参考已更新" : "未确认有效参考")+"    ·    "+refs+" 次 / "+frames+" 拍\n"+
                    "最近 END "+((uint)q[5]>>24)+" µs"+(live ? " ("+EndError((int)((uint)q[5]>>24),z.Phase).ToString("+0;-0;0")+")" : "")+(z.Schema==0x236 ? "" : z.Adaptive ? " · 窗口 "+(z.Words[8]&255)+" µs" : "    ·    调度 U "+(z.Words[8]&255))+"    ·    "+
                (z.Gate ? "估计读取 "+(reads/seconds).ToString("F0")+" Hz" : z.Schema>=0x235 ? "接受参考 "+Delta(a.Words,z.Words,3)+" 次" : "错误 "+Delta(a.Words,z.Words,3))+"\n"+
                    "运动命中 "+(hit+miss==0 ? "—" : (100.0*hit/(hit+miss)).ToString("F2")+"%")+(z.Adaptive ? " · 无运动读 " : "    ·    活动空读 ")+miss+" 次\n"+
                    (z.Schema==0x23E ? "停滞计数 "+z.WatchStreak : dev.Receiver ? "无线参考每 4 拍一次。静止时请移动后再测。" : "USB 端点忙 "+(100.0*Delta(a.Words,z.Words,4)/reads).ToString("F2")+"%");
                if (z.Schema>=0x23B && z.Adaptive && z.Gain>0) {
                    int hold=(z.Words[8]>>16)&255, fallback=(int)((uint)z.Words[8]>>24);
                    rStats.Text+="\n回退窗口 "+fallback+" µs · 等待 "+hold+" 组";
                }
                if (z.Gate) {
                    uint releases=Delta(a.Words,z.Words,7);
                    uint decoded=Delta(a.Words,z.Words,10);
                    int watchdog=(z.Words[0]-a.Words[0])&255;
                    if (releases>reads+1 || decoded>reads+1)
                        throw new IOException("门控或解码计数已重置，请重新采样");
                    if (watchdog!=0 || decoded+1<reads)
                        rStats.Text+="\n看门狗 "+watchdog+" 次 · 解码 "+decoded+" / "+reads+"，请检查中断";
                    if (hit==0) rStats.Text+=" · 无运动，移动后重测";
                    rStats.Text+=(z.Adaptive ? "\n暂停写完成 " : "\n释放写完成 ")+releases+" / 读取 "+reads+
                        (Math.Abs((long)releases-reads)>1 ? " · 检查门控中断" : " · 曝光未测量");
                }
                if (z.Schema==0x233) {
                    try {
                        int[] g=dev.R1Diagnostics();
                        rStats.Text+="\nW238 诊断：重传忽略 "+(uint)g[0]+" / 节拍拒绝 "+(uint)g[2]+
                            " / 全空读 "+(uint)g[6]+" / 残差 "+(int)g[7]+" µs";
                    } catch (Exception dx) { rStats.Text+="\nW238 诊断读取失败："+dx.Message; }
                } else if (z.Schema>=0x235) {
                    rStats.Text+="\n"+z.R1Name+" 高级调节 0x"+(z.Words[11]&65535).ToString("X4");
                } else if (z.Schema==0x234) {
                    rStats.Text+="\nW239 高级调节 0x"+(z.LegacyFlags|z.LegacyHighDpi<<8).ToString("X4");
                }
            } catch(Exception ex) { if(!IsDisposed) rStats.Text=ex.Message; }
            finally { if(!IsDisposed) {tabs.Enabled=rMeasure.Enabled=btnReload.Enabled=true;btnFactory.Enabled=factoryEnabled;} }
        }
    }
}
