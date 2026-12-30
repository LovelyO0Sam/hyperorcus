
// Non-commercial derivative of Qiye-Theideamaker / ViperV4Pro-OpenConfig.
// https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig (repository LICENSE).
using System;
using System.IO;
using System.Drawing;
using System.Linq;
using System.Threading.Tasks;
using System.Windows.Forms;
using System.Collections.Generic;
namespace OrcusConfig {
 internal sealed class Session29 {
  internal readonly byte[] P;
  internal Session29(byte[] p) {
   if(p==null||p.Length!=50||p[0]!=0||p[1]!=0x56||(p[18]<49||p[18]>63))throw new IOException("未确认 W49–W63 固件。");
   P=(byte[])p.Clone();
  }
  // W49-W51 returned identical status bytes for a clean capture failure
  // and an unresolved bank. W52 explicitly reports the latter in fault.
  internal bool RecoveryUnknown {get{return P[9]==4&&(P[18]<52||P[5]!=0);}}
  internal bool Idle {get{return !RecoveryUnknown&&P[2]==0&&P[3]==0&&P[4]==0&&P[5]==0&&P[6]==0&&P[7]==0&&P[8]==0;}}
  internal string Source {get{return P[37]==1?"ADDRESS 锚点估算 (+24µs)":P[37]==2?"CRC IRQ 对照（异常）":"尚未获得反馈";}}
  internal string State {get{return RecoveryUnknown?"恢复未确认，请关闭实验":P[5]!=0?"故障 "+P[5]:Idle?(P[9]==4?"启动失败，已退出":"实验已关闭"):P[2]!=0?"实验活动中":"请求或恢复处理中";}}
  internal uint U(int i){return BitConverter.ToUInt32(P,i);}
  internal string Detail {
   get{
    if(P[41]==1)return String.Format("MOTION 统计    LL {0}    LH {1}    HL {2}    HH {3}",BitConverter.ToUInt16(P,42),BitConverter.ToUInt16(P,44),BitConverter.ToUInt16(P,46),BitConverter.ToUInt16(P,48));
    if(P[41]>=2)return String.Format("检测 {0}   电平 {1}   {2}   预算 {3}/4   U 状态 {4}   fast/slow {5}/{6}",P[41]==2?"Probe 2W":"Track 2/3W",(P[42]>7?"invalid":Convert.ToString(P[42],2).PadLeft(3,'0')),(P[18]==63 && P[44]>=32 && (P[44]&31)<24 ? "冷却 "+(24-(P[44]&31)) : "投票 U "+(P[44]&31)),P[44]>>5,(P[45]==131?"待恢复":P[45]==132?"恢复写入":P[45]==133?"恢复关门":P[45]==134?"关门完成":P[45]==128?"校正写入":P[45]==129?"校正关门":P[45]==130?"校正关门完成":P[45].ToString()),BitConverter.ToUInt16(P,46),BitConverter.ToUInt16(P,48));
    return "尚无 MOTION 统计；手动读取状态，不进行后台轮询。";
   }
  }
 }
 internal static class Panel29Logic {
  internal static int Op(bool rf,int mode,int target){
   if(target<40||target>96||mode<0||mode>(rf?4:3))throw new IOException("实验参数越界。");
   return rf?new[]{2,target,12,14,16}[mode]:new[]{1,11,13,15}[mode];
  }
  internal static bool CanStart(Session29 s,Orcus.NativeSnapshot n,bool rf,bool pair){
   return s!=null&&s.Idle&&n!=null&&n.ViaReceiver==rf&&n.Poll==8000&&(!rf||pair);
  }
  internal static bool CanNative(Session29 s,Orcus.NativeSnapshot n,bool rf){
   return s!=null&&s.Idle&&n!=null&&n.ViaReceiver==rf&&n.X!=null&&n.Y!=null&&n.Flags!=null;
  }
  internal static Session29 Start(Orcus o,int mode,int target,int lead,bool pair){
   if(lead<0||lead>5)throw new IOException("Lead 必须在 0–5µs。");
   var s=new Session29(o.Session(-1));
   if(!s.Idle)throw new IOException(s.State+"。请先确认停止，旧版恢复不明时请重新上电。");
   var n=o.ReadExperimentRate();
   if(!CanStart(s,n,o.ViaReceiver,pair))throw new IOException("先关闭实验、确认 W49–W63 和 8000 Hz；无线需确认 R27。");
   int op=Op(o.ViaReceiver,mode,target);
   var ack=new Session29(o.Session(op,lead));
   if(ack.P[18]!=s.P[18])throw new IOException("固件版本变化，请重新读取。");
   return Confirm(o,ack,op,lead);
  }
  internal static Session29 Confirm(Orcus o,Session29 ack,int op,int lead){
   // A command response may only mean queued. Never reissue the write.
   for(int attempt=0;attempt<3;attempt++){
#if !EMULATE
    System.Threading.Thread.Sleep(35*(attempt+1));
#endif
    var s=new Session29(o.Session(-1));var p=s.P;
    if(p[18]!=ack.P[18])throw new IOException("设备版本变化，请确认连接。");
    if(op==0){if(s.Idle)return s;if(attempt==2&&s.RecoveryUnknown)throw new IOException("恢复未确认，请保持实验关闭并重新上电后核对。");continue;}
    if(p[5]!=0||p[9]==4||p[3]==2)throw new IOException("启动未完成，固件故障 "+p[5]+"，状态 "+p[9]+"。请先关闭实验。");
    if(p[3]!=0||p[4]!=0)continue;
    // A cached idle GET can precede the first fresh worker response.
    if(s.Idle&&ack.P[3]==1)continue;
    if(p[2]!=1||p[6]!=1||p[9]!=3)throw new IOException("未确认实验活动或传感器快照，请读取状态。");
    int detector=op>=11&&op<=16?(op-9)/2:0;
    int transport=!o.ViaReceiver?1:op==16||op>=40?3:2;
    if(p[19]!=transport||p[41]!=detector||p[36]!=(op>=40?op:64)||p[40]!=(o.ViaReceiver?lead:0))
      throw new IOException("读回的模式或相位参数不符，请关闭实验并核对连接。");
    return s;
   }
   throw new IOException("请求尚未确认，未重复写入。请稍后读取状态。");
  }
  internal static Orcus.NativeSnapshot Native(Orcus o,Orcus.NativeSnapshot n,string field,int value,int[] x=null,int[] y=null){
   if(!CanNative(new Session29(o.Session(-1)),n,o.ViaReceiver))throw new IOException("实验未完全关闭，禁止更改原厂参数。");
   return o.NativeChange(n,field,value,x,y);
  }
 }
 internal sealed class Panel29:Form {
  static readonly Color Bg=Color.FromArgb(18,21,28), Side=Color.FromArgb(24,29,38), Card=Color.FromArgb(32,39,50), Ink=Color.FromArgb(227,235,243), Muted=Color.FromArgb(157,175,194), Accent=Color.FromArgb(95,231,193), Warn=Color.FromArgb(255,193,108);
  readonly List<Button> nativeButtons=new List<Button>();
  readonly Panel[] pages=new Panel[3];readonly Button[] nav=new Button[3];
  Choice link,mode,profile,rate,lod,stage,sleep; NumericUpDown target,lead,angle;
  NumericUpDown[] dx=new NumericUpDown[5],dy=new NumericUpDown[5];CheckBox[] flags=new CheckBox[6];CheckBox rapid1,rapid2,pair;
  Button read,start,stop,rateWrite,lodWrite,stageWrite,dpiWrite,angleWrite,sleepWrite,speedWrite,profileWrite;
  Label badge,foot,phase,stats,detector,nativeInfo,title,modeHint;
  Session29 state;Orcus.NativeSnapshot native;
  bool busy,loading;int page;bool RF{get{return link.SelectedIndex==1;}}
  static Font F(float sz=10,bool bold=false){return new Font("Microsoft YaHei UI",sz,bold?FontStyle.Bold:FontStyle.Regular);}
  static C Put<C>(System.Windows.Forms.Control p,C c,int x,int y,int w,int h) where C:System.Windows.Forms.Control {p.Controls.Add(c);c.SetBounds(x,y,w,h);return c;}
  Label L(System.Windows.Forms.Control p,string t,int x,int y,int w,int h,Color col,float size=10,bool bold=false){return Put(p,new Label{Text=t,ForeColor=col,BackColor=Color.Transparent,Font=F(size,bold),TextAlign=ContentAlignment.MiddleLeft,AutoEllipsis=true,UseMnemonic=false},x,y,w,h);}
  Button B(System.Windows.Forms.Control p,string t,int x,int y,int w,Action fn,bool primary=false){
   var b=Put(p,new Button{Text=t,FlatStyle=FlatStyle.Flat,Font=F(10,true),ForeColor=primary?Bg:Ink,BackColor=primary?Accent:Side,Cursor=Cursors.Hand,UseVisualStyleBackColor=false},x,y,w,34);
   b.FlatAppearance.BorderColor=primary?Accent:Color.FromArgb(70,85,103);b.Click+=(s,e)=>fn();return b;
  }
  sealed class Choice: System.Windows.Forms.Control {
   internal readonly List<object> Items=new List<object>();
   int index=-1;
   internal event EventHandler SelectedIndexChanged;
   internal int SelectedIndex {get{return index;}set{if(value< -1||value>=Items.Count)throw new ArgumentOutOfRangeException("value");if(index==value){Invalidate();return;}index=value;Invalidate();if(SelectedIndexChanged!=null)SelectedIndexChanged(this,EventArgs.Empty);}}
   internal string TextValue{get{return index>=0&&index<Items.Count?Convert.ToString(Items[index]):"—";}}
   public override string Text{get{return TextValue;}set{}}
   internal Choice(){SetStyle(ControlStyles.UserPaint|ControlStyles.AllPaintingInWmPaint|ControlStyles.OptimizedDoubleBuffer|ControlStyles.Selectable,true);TabStop=true;Cursor=Cursors.Hand;AccessibleRole=AccessibleRole.ComboBox;Font=F();}
   protected override void OnPaint(PaintEventArgs e){
    e.Graphics.Clear(Side);using(var pen=new Pen(Focused?Accent:Color.FromArgb(70,85,103)))e.Graphics.DrawRectangle(pen,0,0,Width-1,Height-1);
    TextRenderer.DrawText(e.Graphics,TextValue,Font,new Rectangle(8,0,Math.Max(8,Width-35),Height),Enabled?Ink:Muted,TextFormatFlags.VerticalCenter|TextFormatFlags.Left|TextFormatFlags.EndEllipsis|TextFormatFlags.NoPrefix);
    int x=Width-15,y=Height/2;using(var brush=new SolidBrush(Enabled?Accent:Muted))e.Graphics.FillPolygon(brush,new[]{new Point(x-4,y-2),new Point(x+4,y-2),new Point(x,y+3)});
   }
   protected override void OnEnabledChanged(EventArgs e){base.OnEnabledChanged(e);Invalidate();}
   protected override void OnGotFocus(EventArgs e){base.OnGotFocus(e);Invalidate();}
   protected override void OnLostFocus(EventArgs e){base.OnLostFocus(e);Invalidate();}
   protected override void OnClick(EventArgs e){base.OnClick(e);Focus();Open();}
   protected override bool IsInputKey(Keys k){return k==Keys.Up||k==Keys.Down||base.IsInputKey(k);}
   protected override void OnKeyDown(KeyEventArgs e){base.OnKeyDown(e);if(e.KeyCode==Keys.Space||e.KeyCode==Keys.Enter){Open();e.Handled=true;}else if(e.KeyCode==Keys.Up||e.KeyCode==Keys.Down){if(Items.Count>0)SelectedIndex=Math.Max(0,Math.Min(Items.Count-1,index+(e.KeyCode==Keys.Up?-1:1)));e.Handled=true;}}
   // Keep the dropdown alive until the owner control is disposed. Closing
   // a WinForms ToolStrip is re-entrant: its modal filter can access its
   // HWND after the Closed event. Never dispose from Closed.
   ContextMenuStrip menu;
   internal bool PopupVisible{get{return menu!=null&&menu.Visible;}}
   internal bool PopupAlive{get{return menu!=null&&!menu.IsDisposed;}}
   internal void ClosePopup(){if(PopupVisible)menu.Close(ToolStripDropDownCloseReason.AppClicked);}
   internal void SelectPopup(int n){if(menu==null||!menu.Visible)throw new InvalidOperationException("menu not open");((ToolStripMenuItem)menu.Items[n]).PerformClick();}
   internal void Open(){
    if(!Enabled||Items.Count==0||PopupVisible||IsDisposed||Disposing)return;
    if(menu==null)menu=new ContextMenuStrip{Font=F(),BackColor=Side,ForeColor=Ink,ShowImageMargin=false};
    menu.MinimumSize=new Size(Width,0);
    while(menu.Items.Count>0){var old=menu.Items[0];menu.Items.RemoveAt(0);old.Dispose();}
    for(int i=0;i<Items.Count;i++){
     int n=i;var item=new ToolStripMenuItem(Convert.ToString(Items[i])){ForeColor=Ink,BackColor=Side,Checked=i==index};
     item.Click+=(o,e)=>{if(n<Items.Count&&!IsDisposed&&!Disposing)SelectedIndex=n;};
     menu.Items.Add(item);
    }
    menu.Show(this,new Point(0,Height));
   }
   protected override void Dispose(bool disposing){
    if(disposing&&menu!=null){var old=menu;menu=null;if(!old.IsDisposed){if(old.Visible)old.Close(ToolStripDropDownCloseReason.CloseCalled);old.Dispose();}}
    base.Dispose(disposing);
   }
  }
  Choice C(System.Windows.Forms.Control p,int x,int y,int w,params object[] v){var c=Put(p,new Choice(),x,y,w,29);c.Items.AddRange(v);return c;}
  NumericUpDown N(System.Windows.Forms.Control p,int x,int y,int w,int lo,int hi,int val){return Put(p,new NumericUpDown{Minimum=lo,Maximum=hi,Value=val,BackColor=Side,ForeColor=Ink,BorderStyle=BorderStyle.FixedSingle,Font=new Font("Consolas",10),TextAlign=HorizontalAlignment.Center},x,y,w,28);}
  CheckBox Ch(System.Windows.Forms.Control p,string t,int x,int y,int w){return Put(p,new CheckBox{Text=t,BackColor=Color.Transparent,ForeColor=Ink,Font=F(),AutoSize=false},x,y,w,29);}
  Panel Box(System.Windows.Forms.Control p,string t,string hint,int x,int y,int w,int h){var c=Put(p,new Panel{BackColor=Card},x,y,w,h);L(c,t,18,12,w-36,29,Ink,13,true);L(c,hint,18,42,w-36,23,Muted,9);return c;}
  internal Panel29(){
   Text="ORCUS Control Studio / W63 · R27"; AutoScaleMode=AutoScaleMode.None;
   ClientSize=new Size(1090,713);MinimumSize=new Size(800,520);AutoScroll=true;AutoScrollMinSize=new Size(1090,713);StartPosition=FormStartPosition.CenterScreen;BackColor=Bg;DoubleBuffered=true;
   var side=Put(this,new Panel{BackColor=Side},0,0,190,713);
   L(side,"ORCUS",17,19,164,45,Ink,25,true);L(side,"CONTROL / 4.40",20,64,154,24,Accent,10,true);
   string[] names={"相位与同步","原厂参数","验证与回退"};
   for(int i=0;i<3;i++){int j=i;nav[i]=B(side,names[i],15,117+i*49,160,()=>ShowPage(j));}
   L(side,"W63 鼠标 / R27 接收器\n实验候选 · 默认关闭",17,622,160,70,Muted,9);
   var h=Put(this,new Panel{BackColor=Side},190,0,900,91);
   title=L(h,names[0],22,12,375,35,Ink,21,true);badge=L(h,"未连接",23,54,390,25,Muted,10,true);
   link=C(h,442,17,164,"USB 有线","Crystal 接收器");link.SelectedIndex=0;
   read=B(h,"读取设备",620,14,124,()=>ReadAll(),true);stop=B(h,"关闭实验",755,14,124,()=>Apply(false));
   L(h,"操作后核验 · 无后台 HID 轮询",442,52,429,29,Muted,9);
   for(int i=0;i<pages.Length;i++)pages[i]=Put(this,new Panel{BackColor=Bg},190,91,900,565);
   foot=L(this,"请先选择连接方式，点击读取设备。",211,661,858,43,Muted,10);
   BuildPhase();BuildNative();BuildEvidence();
   link.SelectedIndexChanged+=(s,e)=>{if(!busy){state=null;native=null;pair.Checked=false;Modes();Render();foot.Text="连接方式已切换；重新读取设备。";}};
   Modes();ShowPage(0);Render();
   FormClosing+=(s,e)=>{if(busy)e.Cancel=true;};
  }
  void ShowPage(int i){page=i;string[] names={"相位与同步","原厂参数","验证与回退"};for(int j=0;j<3;j++){pages[j].Visible=i==j;nav[j].BackColor=i==j?Card:Side;nav[j].ForeColor=i==j?Accent:Ink;}title.Text=names[i];}
  void Modes(){loading=true;mode.Items.Clear();mode.Items.AddRange(RF?new object[]{"Observe · 只观察无线反馈","PLL · 无线相位调节","Sense · MOTION 观察","Probe · 名义两写观察","Track · 两写双环 + 强制恢复"}:new object[]{"有线 SOF · 精确定时","Sense · MOTION 观察","Probe · 名义两写观察","Track · 两写窗口 + 强制恢复"});mode.SelectedIndex=0;pair.Visible=RF;loading=false;}
  void BuildPhase(){
   var p=Box(pages[0],"实验控制","选项仅在 W49–W63、8 kHz 且完全关闭时启用",18,15,407,337);
   L(p,"运行模式",18,82,118,28,Muted);mode=C(p,18,113,371);mode.SelectedIndexChanged+=(s,e)=>{if(!loading)Render();};
   L(p,"RF 目标相位 (µs)",18,155,215,27,Muted);target=N(p,18,186,150,40,96,64);
   L(p,"调度提前量 (µs)",238,155,150,27,Muted);lead=N(p,238,186,151,0,5,3);
   pair=Ch(p,"已手动确认接收器刷入 R27",18,225,371);pair.CheckedChanged+=(s,e)=>Render();
   modeHint=L(p,"",18,256,371,32,Warn,9);start=B(p,"启用所选实验",18,292,371,()=>Apply(true),true);
   var q=Box(pages[0],"相位状态","手动读取；数值不是端到端延迟",439,15,443,337);
   phase=L(q,"—",18,80,407,48,Accent,21,true);
   stats=L(q,"等待读取",18,136,407,179,Ink,11);
   var d=Box(pages[0],"MOTION / 停帧恢复","观察传感器运动相关信号，不等于曝光锁定",18,366,864,180);
   detector=L(d,"—",18,73,828,62,Ink,11);
   L(d,"无真实曝光反馈证明。若异常、卡帧或误触，关闭实验并读取确认。",18,135,828,29,Warn,9);
  }
  void BuildNative(){
   var p=Box(pages[1],"设备参数","只编辑当前原厂配置档；写入后读取校验",18,13,864,169);
   nativeInfo=L(p,"等待读取设备",18,68,828,25,Accent,10,true);
   L(p,"配置档",18,96,88,24,Muted);profile=C(p,18,122,92,"档 1","档 2","档 3");profileWrite=B(p,"切换",116,119,72,()=>NativeWrite("profile",profile.SelectedIndex+1));
   L(p,"回报率",213,96,104,24,Muted);rate=C(p,213,122,110,"500","1000","2000","4000","8000");rateWrite=B(p,"应用",330,119,77,()=>{if(rate.SelectedIndex>=0)NativeWrite("rate",Orcus.NativeRates[rate.SelectedIndex]);});
   L(p,"LOD (mm)",432,96,108,24,Muted);lod=C(p,432,122,100,"0.7","1.0","1.3","1.5","1.7");lodWrite=B(p,"应用",540,119,77,()=>{if(lod.SelectedIndex>=0)NativeWrite("lod",Orcus.NativeLodCodes[lod.SelectedIndex]);});
   L(p,"活动 DPI 档",642,96,126,24,Muted);stage=C(p,642,122,111);stageWrite=B(p,"应用",761,119,85,()=>{if(stage.SelectedIndex>=0)NativeWrite("stage",stage.SelectedIndex+1);});
   var g=Box(pages[1],"DPI / X-Y","保持原厂档数；独立 XY 需开启相应选项",18,193,430,354);
   L(g,"档",18,75,37,29,Muted);L(g,"X",71,75,110,29,Muted);L(g,"Y",222,75,110,29,Muted);
   for(int i=0;i<5;i++){int y=109+i*39;L(g,(i+1).ToString(),18,y,37,28,Accent,10,true);dx[i]=N(g,71,y,126,1,50000,800);dy[i]=N(g,222,y,126,1,50000,800);}
   dpiWrite=B(g,"保存 DPI 数值",18,309,394,()=>{if(native!=null&&native.X!=null)NativeWrite("dpi",0,dx.Take(native.X.Length).Select(v=>(int)v.Value).ToArray(),dy.Take(native.X.Length).Select(v=>(int)v.Value).ToArray());},true);
   var o=Box(pages[1],"原厂功能","每项单独提交，禁止实验期间修改",462,193,420,354);
   string[] fn={"直线修正","Motion Sync","Ripple","Hyper","独立 X/Y","Tracking"};
   for(int i=0;i<6;i++){int a=i,y=73+i*32;flags[i]=Ch(o,fn[i],18,y,230);var button=B(o,"应用",295,y,107,()=>NativeWrite("f"+a,flags[a].Checked?1:0));button.Height=29;nativeButtons.Add(button);}
   L(o,"角度",18,269,49,27,Muted);angle=N(o,69,269,54,-30,30,0);angleWrite=B(o,"应用",130,266,70,()=>NativeWrite("angle",(int)angle.Value));
   sleep=C(o,210,269,111,"1 分","5 分","10 分","15 分","20 分","25 分");sleepWrite=B(o,"应用",329,266,73,()=>{if(sleep.SelectedIndex>=0)NativeWrite("sleep",new[]{60,300,600,900,1200,1500}[sleep.SelectedIndex]);});
   rapid1=Ch(o,"快触 1",18,310,98);rapid2=Ch(o,"快触 2",126,310,98);speedWrite=B(o,"应用快触",267,308,135,()=>NativeWrite("speed",(rapid1.Checked?1:0)|(rapid2.Checked?2:0)));
   nativeButtons.AddRange(new[]{profileWrite,rateWrite,lodWrite,stageWrite,dpiWrite,angleWrite,sleepWrite,speedWrite});
   rate.SelectedIndexChanged+=(s,e)=>Render();lod.SelectedIndexChanged+=(s,e)=>Render();
  }
  void BuildEvidence(){
   var p=Box(pages[2],"R27 硬件参考","离线验证，不是实机测量",18,15,864,218);
   L(p,"原厂 RADIO.ADDRESS → TIMER020 清零；CRC / RXMATCH / 新包确认后复用捕获 5。\nTrack 常规帧两写，校正与恢复帧三写。欠恢复时暂停无线调节，保留有效运动上报。\n无新增 DPPI 资源、无 CPUAPP 修改。启动和关闭后自动核对状态，最多读取三次。",18,77,828,112,Ink,11);
   var q=Box(pages[2],"研究边界","不要将时序反馈当做光学 SensorLock",18,246,864,126);
   L(q,"纯硬件 SOF、跨核资源仲裁及真实曝光锁定尚未确认。W63/R27 是默认关闭的实验固件。",18,70,828,43,Warn,11);
   var r=Box(pages[2],"恢复步骤","本软件不包含自动刷写",18,385,864,158);
   L(r,"关闭实验 → 读取状态 → 确认停止。若异常，断电后按 W63-R27-RECOVERY.zip 的说明手动回退至 W62/R27 或原厂固件。",18,70,828,66,Ink,11);
  }
  void LoadNative(){
   if(native==null||native.X==null)return;loading=true;
   profile.SelectedIndex=native.Profile-1;rate.SelectedIndex=Array.IndexOf(Orcus.NativeRates,native.Poll);
   lod.SelectedIndex=native.Sensor==4?Array.IndexOf(Orcus.NativeLodCodes,(byte)native.Lod):-1;
   stage.Items.Clear();for(int i=0;i<native.X.Length;i++){stage.Items.Add("档 "+(i+1));dx[i].Value=native.X[i];dy[i].Value=native.Y[i];}stage.SelectedIndex=native.Stage-1;
   for(int i=0;i<6;i++)flags[i].Checked=native.Flags[i];
   angle.Value=Math.Max(-30,Math.Min(30,native.Angle));sleep.SelectedIndex=Array.IndexOf(new[]{60,300,600,900,1200,1500},native.Sleep);
   rapid1.Checked=native.Speed>=0&&(native.Speed&1)!=0;rapid2.Checked=native.Speed>=0&&(native.Speed&2)!=0;loading=false;
  }
  void Render(){
   if(loading||start==null||nativeInfo==null)return;
   badge.Text=busy?"正在通信...":state==null?"等待确认固件":("W"+state.P[18]+" · "+state.State);
   badge.ForeColor=state!=null&&(state.P[5]!=0||state.P[9]==4)?Warn:state!=null?Accent:Muted;
   link.Enabled=read.Enabled=!busy;stop.Enabled=!busy; 
   start.Enabled=!busy&&Panel29Logic.CanStart(state,native,RF,pair.Checked);start.BackColor=start.Enabled?Accent:Side;start.ForeColor=start.Enabled?Bg:Muted;start.FlatAppearance.BorderColor=start.Enabled?Accent:Muted;
   mode.Enabled=!busy;target.Enabled=!busy&&RF&&mode.SelectedIndex==1;lead.Enabled=!busy&&RF;pair.Enabled=!busy;
   modeHint.Text=state==null?"先读取以确认固件。":state.RecoveryUnknown?"恢复未确认。请关闭实验并重新读取。":!state.Idle?"先关闭实验并重新读取。":native==null||native.Poll!=8000?"启用实验要求原厂 8000 Hz。":RF&&!pair.Checked?"请确认 R27 接收器。":mode.SelectedIndex==(RF?3:2)?"Probe 两写投票不可直接校准 Track。":"仅本次会话生效。";
   phase.Text=state==null?"—":state.P[37]==0?"等待反馈":state.P[20]+" µs";
   stats.Text=state==null?"未读取状态":String.Format("来源：{0}\n目标 {1}µs   提前量 {2}µs   新鲜度 {3}\n观察 {4}   延长/缩短 {5}/{6}\n周期 {7}   恢复 {8}   离群 {9}\n时槽误差 {10}µs   故障 {11}",state.Source,state.P[36],state.P[40],(state.P[21]==2?"Pending":state.P[21]==1?"Confirmed":"Lost"),state.U(22),state.U(26),state.U(30),state.U(10),state.U(14),state.P[39],unchecked((sbyte)state.P[38]),state.P[5]);
   detector.Text=state==null?"—":state.Detail;
   bool ok=!busy&&Panel29Logic.CanNative(state,native,RF);
   nativeInfo.Text=native==null?"未读取原厂配置":String.Format("配置档 {0}  ·  {1} Hz  ·  DPI 档 {2}  {3}",native.Profile,native.Poll,native.Stage,ok?"／可编辑":"／只读（实验未关闭或忙碌）");
   foreach(var b in nativeButtons)b.Enabled=ok;dpiWrite.BackColor=ok?Accent:Side;dpiWrite.ForeColor=ok?Bg:Muted;dpiWrite.FlatAppearance.BorderColor=ok?Accent:Muted;
   foreach(var c in new System.Windows.Forms.Control[]{profile,rate,lod,stage,angle,sleep,rapid1,rapid2})c.Enabled=ok;
   foreach(var c in flags)c.Enabled=ok;
   for(int i=0;i<5;i++)dx[i].Enabled=dy[i].Enabled=ok&&i<native.X.Length;
   rateWrite.Enabled=ok&&rate.SelectedIndex>=0&&(!RF||rate.SelectedIndex!=0);lod.Enabled=ok&&native.Sensor==4;lodWrite.Enabled=lod.Enabled&&lod.SelectedIndex>=0;
   angleWrite.Enabled=angle.Enabled=ok&&native.Angle>=-30&&native.Angle<=30;sleepWrite.Enabled=sleep.Enabled=ok&&native.Sleep>=0&&sleep.SelectedIndex>=0;
   rapid1.Enabled=rapid2.Enabled=speedWrite.Enabled=ok&&native.Speed>=0;
  }
  async void ReadAll(){
   if(busy)return;bool rf=RF;busy=true;state=null;native=null;Render();foot.Text="正在读取实验状态及原厂参数...";
   Session29 s=null;Orcus.NativeSnapshot n=null;string note="";
   try{await Task.Run(()=>{using(var o=new Orcus(rf)){s=new Session29(o.Session(-1));try{n=o.ReadNative();s=new Session29(o.Session(-1));}catch(Exception e){note="原厂设置不可编辑："+e.Message;
     if(s.Idle){s=new Session29(o.Session(-1));if(s.Idle)n=o.ReadExperimentRate();note="未读取完整原厂设置，已禁用参数写入。"+e.Message;}}}});state=s;native=n;LoadNative();foot.Text=note==""?"已读取设备；未写入设置。":note;}
   catch(Exception e){foot.Text=e.Message;}
   busy=false;Render();
  }
  async void Apply(bool enable){
   if(busy||(enable&&!start.Enabled))return;bool rf=RF,confirmed=pair.Checked;int m=mode.SelectedIndex,t=(int)target.Value,l=(int)lead.Value;
   if(enable&&MessageBox.Show("这是未完成实机验证的实验模式。确认启用 "+mode.Text+"？","实验确认",MessageBoxButtons.OKCancel,MessageBoxIcon.Warning)!=DialogResult.OK)return;
   busy=true;state=null;native=null;Render();
   try{state=await Task.Run(()=>{using(var o=new Orcus(rf))return enable?Panel29Logic.Start(o,m,t,l,confirmed):Panel29Logic.Confirm(o,new Session29(o.Session(0)),0,0);});foot.Text=state.P[5]!=0?"固件报告故障，请关闭实验并重新读取。":state.P[3]!=0?"请求已排队，请稍后读取确认。":state.State;}
   catch(Exception e){foot.Text=e.Message+" 请重新读取，不要盲目重试。";}
   busy=false;Render();
  }
  async void NativeWrite(string field,int val,int[] x=null,int[] y=null){
   if(busy||!Panel29Logic.CanNative(state,native,RF))return;
   if(MessageBox.Show("确认写入当前原厂配置？设备会保存配置，写入后将读取校验。","确认写入",MessageBoxButtons.OKCancel,MessageBoxIcon.Question)!=DialogResult.OK)return;
   var before=native;bool rf=RF;busy=true;Render();
   try{native=await Task.Run(()=>{using(var o=new Orcus(rf))return Panel29Logic.Native(o,before,field,val,x,y);});LoadNative();foot.Text="原厂设置已写入并读取校验。";}
   catch(Exception e){native=null;state=null;foot.Text=e.Message+" 请重新读取设备。";}
   busy=false;Render();
  }
  internal static void Preview(){
   using(var f=new Panel29()){f.Opacity=0;f.Show();Application.DoEvents();for(int i=0;i<3;i++){f.ShowPage(i);f.Update();using(var b=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(b,new Rectangle(0,0,b.Width,b.Height));b.Save("studio-page-"+i+".png");}}}
  }
  internal static void UiTest(){
   using(var f=new Panel29()){
    if(f.start.Enabled||f.nativeButtons.Any(b=>b.Enabled))throw new Exception("writes enabled disconnected");
    var s=new byte[50];s[1]=86;s[18]=49;f.state=new Session29(s);f.native=new Orcus.NativeSnapshot{Profile=1,Poll=8000,Lod=1,Stage=1,Sensor=4,Angle=0,Sleep=300,Speed=0,X=new[]{800},Y=new[]{800},Flags=new bool[6]};f.LoadNative();f.Render();
    if(!f.start.Enabled||!f.dpiWrite.Enabled||!f.dx[0].Enabled||f.dx[1].Enabled)throw new Exception("wired gates");
    f.native=new Orcus.NativeSnapshot{Profile=1,Poll=8000};f.LoadNative();f.Render();
    if(!f.start.Enabled||f.nativeButtons.Any(b=>b.Enabled))throw new Exception("rate-only gate");
    s[2]=1;f.state=new Session29(s);f.Render();if(f.start.Enabled||f.nativeButtons.Any(b=>b.Enabled))throw new Exception("active guard");
    f.link.SelectedIndex=1;if(f.state!=null||f.start.Enabled||f.rateWrite.Enabled)throw new Exception("route switch guard");
    s[2]=0;f.state=new Session29(s);f.native=new Orcus.NativeSnapshot{Profile=1,Poll=8000,Lod=1,Stage=1,Sensor=4,Angle=0,Sleep=300,Speed=0,ViaReceiver=true,X=new[]{800},Y=new[]{800},Flags=new bool[6]};f.LoadNative();f.Render();
    if(f.start.Enabled||!f.rateWrite.Enabled)throw new Exception("R27 confirmation gate");
    f.pair.Checked=true;if(!f.start.Enabled)throw new Exception("R27 checked gate");
    f.rate.SelectedIndex=0;if(f.rateWrite.Enabled)throw new Exception("receiver 500 gate");
   }
  }
  internal static void PopupTest(){
   // Test live WinForms menu lifetime, but without sending HID commands or
   // global mouse input. The form is transparent, outside the work area.
   using(var f=new Panel29()){
    f.Opacity=0;f.ShowInTaskbar=false;f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-30000,-30000);
    Exception failure=null;int step=0,modal=0;
    using(var timer=new System.Windows.Forms.Timer{Interval=20}){
     timer.Tick+=(o,e)=>{
      try{
       if(step>=72){timer.Stop();f.Close();return;}
       Choice c=(step/2%2==0)?f.link:f.mode;
       if(step%2==0){c.Open();if(!c.PopupVisible||!c.PopupAlive)throw new Exception("popup open failed");}
       else{
        if(step%6==1){
         // Exercise actual ModalMenuFilter click-outside code using a local message.
         var m=Message.Create(f.Handle,0x0201,IntPtr.Zero,IntPtr.Zero);
         Application.FilterMessage(ref m);
         if(!c.PopupVisible)modal++;
         else c.ClosePopup();
        }else if(step%6==3){c.SelectPopup((c.SelectedIndex+1)%c.Items.Count);if(c.PopupVisible)c.ClosePopup();}
        else c.ClosePopup();
        if(c.PopupVisible||!c.PopupAlive)throw new Exception("popup closed/disposed unexpectedly");
       }
       step++;
      }catch(Exception ex){failure=ex;timer.Stop();f.Close();}
     };
     f.Shown+=(o,e)=>timer.Start();Application.Run(f);
    }
    if(failure!=null)throw failure;
    if(step!=72)throw new Exception("popup exercise stopped");
    Console.WriteLine("PASS 36 live popup open/close/select cycles; modal filter closed "+modal+" outside clicks");
   }
  }
  [STAThread] static void Main(string[] args){Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);if(args.Length==1&&args[0]=="--preview-offline")Preview();else if(args.Length==1&&args[0]=="--popup-test-offline")PopupTest();else Application.Run(new Panel29());}
 }
}




