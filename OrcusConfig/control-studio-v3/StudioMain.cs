// ============================================================================
// ViperV4Pro-OpenConfig — 非盈利开源研究项目 / Non-Profit Research Project
// Original Author: Qiye-Theideamaker
// Original Repo:   https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig
// Copyright (c) 2026 Qiye-Theideamaker. All Rights Reserved.
//
// 【严禁商用 · 严禁转载 · 允许署名二次开发】
// 1. 本项目为纯非盈利项目，严禁任何形式的商用、售卖、付费代刷或盈利活动；
// 2. 未经作者书面授权，严禁原样转载、搬运或二次分发本源码及文档；
// 3. 允许二次开发，但必须显著注释来源于原作者 Qiye-Theideamaker 及原仓库，
//    且二次开发产物同样严禁商用盈利。详见仓库根目录 LICENSE。
//
// [STRICTLY NON-COMMERCIAL · NO REPOSTING · ATTRIBUTION REQUIRED]
// Commercial use and unauthorized reposting are prohibited. Derivative works
// are permitted ONLY with clear attribution to Qiye-Theideamaker & the repo
// above, and derivative outputs MUST remain non-commercial. See LICENSE.
// ============================================================================
using System;
using System.IO;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Threading.Tasks;
using System.Windows.Forms;
using ViperConfig4;
using T = ViperConfig4.UiTheme;

namespace OrcusConfig {
sealed partial class MainForm : Form {
    readonly Panel[] pages=new Panel[16];
    readonly Button[] nav=new Button[16];
    readonly QuickPresetCard[] presets=new QuickPresetCard[7];
    readonly string prefs=Path.Combine(Application.LocalUserAppDataPath,"accent.txt");
    Label title,fw,kpi,current,stored,selection,footer,reading,details,advanced;
    Button refresh,apply,save,snapshot;
    Orcus.State device;
    bool busy, stale;
    int chosen=5, theme, tab=9;

    static C Place<C>(Control parent,C control,int x,int y,int w,int h) where C:Control {
        control.SetBounds(x,y,w,h);
        parent.Controls.Add(control);
        return control;
    }
    Label TextAt(Control p,string text,int x,int y,int w,int h,Color color,float size=9,bool bold=false) {
        return Place(p,new Label {Text=text,BackColor=Color.Transparent,ForeColor=color,
            TextAlign=ContentAlignment.MiddleLeft,AutoEllipsis=true,UseMnemonic=false,
            Font=new Font("Microsoft YaHei UI",size,bold?FontStyle.Bold:FontStyle.Regular)},x,y,w,h);
    }
    Button Btn(Control p,string text,int x,int y,int w,Action action,bool primary=false) {
        var b=Place(p,new Button {Text=text,FlatStyle=FlatStyle.Flat,Cursor=Cursors.Hand,
            ForeColor=primary?T.Bg:T.Text,BackColor=primary?T.Accent:T.Card2,
            Font=new Font("Microsoft YaHei UI",9,FontStyle.Bold)},x,y,w,36);
        b.FlatAppearance.BorderColor=primary?T.Accent:T.Border;
        b.FlatAppearance.MouseOverBackColor=primary?T.Blend(T.Accent,Color.White,.18f):T.AccentSoft;
        b.Click+=(s,e)=>action();
        return b;
    }
    CardPanel Card(int page,string head,string sub,int x,int y,int w,int h) {
        return Place(pages[page],new CardPanel{CardTitle=head,CardSubtitle=sub},x,y,w,h);
    }
    MainForm() {
        Text="Orcus Control Studio V3   /   ORCUS H20 8K";
        Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        AutoScaleMode=AutoScaleMode.None;
        var wa=Screen.FromPoint(Cursor.Position).WorkingArea;
        ClientSize=new Size(Math.Min(1096,Math.Max(360,wa.Width-40)),Math.Min(662,Math.Max(300,wa.Height-60)));
        AutoScroll=true;
        AutoScrollMinSize=new Size(1096,662);
        FormBorderStyle=FormBorderStyle.Sizable;
        MaximizeBox=true;
        StartPosition=FormStartPosition.CenterScreen;
        DoubleBuffered=true;
        BackColor=T.Bg;
        try { int.TryParse(File.ReadAllText(prefs),out theme); } catch(IOException) {}
        if(theme<0 || theme>7) theme=0;
        Build();
        Shown+=(s,e)=>{T.ApplyDarkWindowFrame(this); /* explicit Connect; never poll HID on launch */};
        FormClosing+=(s,e)=>{if(busy)e.Cancel=true;};
    }
    void Build() {
        SuspendLayout();
        while(Controls.Count>0) Controls[0].Dispose();
        T.ApplyAccent(T.PresetColors[theme],30);
        BuildStudioFrame();
        BuildPresets();
        BuildTuning();
        BuildWired();
        BuildFine();
        BuildNative();
        BuildEvidence();
        var monitor=Card(1,"传感器快照","按需读取  /  SPI",18,15,866,220);
        reading=TextAt(monitor,"",22,58,810,54,T.Cyan,15,true);
        details=TextAt(monitor,"",22,117,810,33,T.Muted,10);
        snapshot=Btn(monitor,"读取传感器",22,164,154,()=>Request(-1,false,true),true);
        var motion=Card(1,"运动与时序","设备当前状态",18,250,866,240);
        advanced=TextAt(motion,"",22,48,805,165,T.Text,11);
        BuildStudioCatalog();
        BuildStudioReports();
        rate.SelectedIndexChanged+=(sender,ev)=>RefreshFpsGuard();
        BuildStudioHome();
        BuildStudioSync();
        var palette=Card(3,"主题色","切换后立即生效",18,15,866,215);
        for(int i=0;i<8;i++){
            int n=i;
            var sw=Place(palette,new ThemeSwatchButton{SwatchName=i==0?"翡翠绿":T.PresetNamesZh[i],
                SwatchColor=T.PresetColors[i],IsSelected=theme==i},20+i%4*209,57+i/4*66,195,50);
            sw.Click+=(s,e)=>{
                if(busy) return;
                var draft=CaptureDraft();
                theme=n;
                try {File.WriteAllText(prefs,n.ToString());} catch(IOException){MessageBox.Show("无法保存主题。");}
                Build();
                RestoreDraft(draft);
                Render();
            };
        }
        var about=Card(3,"关于","Orcus Control Studio   /   本机控制软件",18,246,866,244);
        TextAt(about,"基于 Qiye-Theideamaker 的 ViperV4Pro-OpenConfig 与 SuperLamzu 二次开发。\n非盈利研究用途，禁止商用。\n\n仅适用于 ORCUS H20 8K 有线配置接口。寄存器为零不代表全部滤波关闭，\n实际手感、延迟和稳定性需实机验证。",22,53,814,157,T.Muted,10);
        if(device!=null) LoadTuning(device,-1,true);
        ShowPage(tab);
        Render();
        ResumeLayout();
    }
    void ShowPage(int n) {
        if(n<0 || n>=pages.Length)return;
        tab=n;
        for(int i=0;i<pages.Length;i++) {
            pages[i].Visible=i==n;
            nav[i].BackColor=i==n?T.AccentSoft:T.Side;
            nav[i].ForeColor=i==n?T.Accent:T.Muted;
            nav[i].FlatAppearance.BorderColor=i==n?T.AccentBd:T.Side;
        }
        title.Text=pageNames[n];
        breadcrumb.Text=pageHints[n];
    }
    void BuildPresets() {
        var p=Card(0,"手感预设","选择后点击应用    ·    十六进制寄存器值",18,15,866,267);
        int[] order={0,6,2,3,4,5};
        string[] names={"原厂配方","微平滑","零平滑","原厂平滑","零死区 · 微平滑","零死区 · 零平滑"};
        string[] sm={"跟随原厂","02 / 02","00 / 00"};
        for(int i=0;i<6;i++) {
            int id=order[i];
            var b=Place(p,new QuickPresetCard{TitleText=names[i],BadgeText=i<3?"原厂死区":"零死区",
                ActiveTagText="已选择",Accent=i<3?T.Cyan:T.Accent,
                SubText="死区  "+(i<3?"20":"00")+"     ·     平滑  "+sm[i%3]},18+i%3*279,49+i/3*100,270,89);
            presets[id]=b;
            b.Click+=(s,e)=>{if(!busy){chosen=id; SelectMode();}};
        }
        var state=Card(0,"设备状态","保存会同时写入当前 FPS、LOCK 和运动路径等高级设置",18,296,866,194);
        current=TextAt(state,"",20,44,810,29,T.Text,10,true);
        stored=TextAt(state,"",20,77,810,25,T.Muted,9);
        selection=TextAt(state,"",20,126,443,37,T.Accent,10,true);
        apply=Btn(state,"仅本次应用",492,126,163,()=>Request(chosen));
        save=Btn(state,"应用并保存",668,126,177,()=>{
            if(MessageBox.Show("将「"+Orcus.Names[chosen]+"」及当前高级设置保存到鼠标？","确认板载写入",
                MessageBoxButtons.OKCancel,MessageBoxIcon.Question)==DialogResult.OK) Request(chosen,true);
        },true);
    }
    void SelectMode() {
        for(int i=0;i<7;i++) if(presets[i]!=null){presets[i].IsActive=i==chosen;presets[i].Invalidate();}
        selection.Text=(device!=null && device.Beta6 && !busy && device.Mode==chosen?"当前选择     ":"待应用     ")+Orcus.Names[chosen];
    }
    void Render() {
        var s=device;
        fw.Text=busy?"正在通信":stale?"读数失效":s==null?"尚未连接":s.Supported?"设备已连接":"仅限识别";
        kpi.Text=s==null?"ORCUS H20 8K   /   USB":s.Beta10?"β10 兼容接口":s.Firmware;
        current.Text="当前档位     "+(s==null?"—":s.Current);
        stored.Text="板载记录     "+(s==null?"—":s.Stored);
        footer.Text=busy?"正在与设备通信，请勿拔线。":stale?"最后一次通信失败；已禁止写入。重新读取后再操作。":s==null?"离线浏览。连接鼠标数据线，点右上角「连接设备」读取；不会写入。":s.Beta10?"已读取 β10 兼容接口。不能据此区分实验分支，也未识别接收器固件。":"当前设备读数已载入；写入取决于各页的固件能力。";
        var a=s==null?null:s.Sensor;
        reading.Text=a==null?"06:6B    —             0C:4D    —             18:54    —":
            string.Format("06:6B    {0:X2}             0C:4D    {1:X2}             18:54    {2:X2}",a[17],a[18],a[19]);
        details.Text=a!=null?string.Format("模式  {0} / {1}      ·      DPI  {2} × {3}      ·      时序  {5} / {6} / {7}    ·    {4:HH:mm:ss}",a[10],a[11],BitConverter.ToUInt16(a,22),BitConverter.ToUInt16(a,24),s.SampleTime,a[14],a[15],a[16]):
            s!=null&&s.Live?"点击读取，获取死区和两处落地平滑的实际值。":"寄存器快照需要 ZERO β2 或更新固件。";
        advanced.Text=s==null?"等待设备连接":
            "传感器时序     "+s.Timing+"\n运动路径     "+s.Motion+"      /      无线 LOCK 设置     "+s.Phase+"      /      ABS     "+s.Link+"\n\n"+
            (a!=null && a.Length>=34?string.Format("05:44  {0:X2}        05:4A  {1:X2}        05:60  {2:X2}        06:54  {3:X2}\n06:6D  {4:X2}        06:6E  {5:X2}        18:61  {6:X2}        18:62  {7:X2}",
                a[26],a[27],a[28],a[29],a[30],a[31],a[32],a[33]):
                s.Beta4?"点击读取，查看 8 个扩展寄存器的十六进制值。":"扩展快照需要 ZERO β4。");
        apply.Enabled=save.Enabled=!busy && !stale && s!=null && s.Zero && s.Supported;
        snapshot.Enabled=!busy && s!=null && s.Live;
        snapshot.BackColor=snapshot.Enabled?T.Accent:T.Card2;
        snapshot.FlatAppearance.BorderColor=snapshot.Enabled?T.Accent:T.Border;
        save.BackColor=save.Enabled?T.Accent:T.Card2;
        save.FlatAppearance.BorderColor=save.Enabled?T.Accent:T.Border;
        refresh.Enabled=!busy;
        SelectMode();
        DisplayTuning();
        DisplayWired();
        DisplayFine();
        RenderStudio();
        RenderNative();
        RenderEvidence();
    }
    async void Request(int mode=-1,bool persist=false,bool sample=false,Func<Orcus,Orcus.State> change=null,int scope=-1,bool readOnly=false) {
        if(busy) return;
        if(preferReceiver){footer.Text="ZERO高级和传感器快照只允许有线。请切换为鼠标有线模式。";return;}
        bool writing=mode>=0 || (change!=null && !readOnly);
        if(writing && (stale || device==null || !device.Supported)) {footer.Text="请先读取受支持的鼠标，确认当前状态。";return;}
        nativeStale=true;
        busy=true; Render();
        bool applied=mode>=0 || (change!=null && !readOnly);
        footer.Text=applied?"正在应用并校验，请勿拔线…":"正在读取设备…";
        string note=null;
        try {
            device=await Task.Run(()=>{using(var o=new Orcus())return change==null?o.Run(mode,persist,sample):change(o);});
            stale=false;
            LoadTuning(device,scope,mode<0 && scope==-1 && !sample && change==null && !readOnly);
            if(scope==7) note=readOnly?"有线读数已刷新，未写入设置。":persist?"有线设置已保存并回读。请在移动鼠标时检查时间戳。":"有线设置已应用。请检查 SOF 和 SPI 计数是否更新。";
            else if(scope==6) note="消抖参数已回读一致，固件已安排保存到所选配置档。";
            else if(applied) note=persist?"已保存到鼠标，板载记录回读一致。":"已应用并校验，本次会话有效。";
            else if(sample) note="传感器快照已读取。";
            else note=readOnly?"读数已刷新，未写入设置。":"已读取设备。";
        } catch(Exception e){ stale=true; note=e.Message; }
        busy=false; Render();
        if(note!=null)footer.Text=note;
    }
    [STAThread]
    static void Main(string[] args) {
        T.EnsureAppDarkMode();
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        Application.AddMessageFilter(new WheelGuardFilter());
        using(var f=new MainForm()){
            if(args.Length==1 && args[0]=="--preview-offline"){
                // This branch never constructs an Orcus transport.
                f.Opacity=0; f.Show();
                f.ClientSize=new Size(1096,662);
                for(int i=0;i<f.pages.Length;i++){
                    f.ShowPage(i);
                    f.Update();
                    using(var b=new Bitmap(f.ClientSize.Width,f.ClientSize.Height)){
                        using(var image=new Bitmap(f.Width,f.Height)){
                            f.DrawToBitmap(image,new Rectangle(0,0,image.Width,image.Height));
                            var origin=f.PointToScreen(Point.Empty);
                            using(var g=Graphics.FromImage(b))g.DrawImageUnscaled(image,f.Left-origin.X,f.Top-origin.Y);
                        }
                        b.Save("studio-page-"+i+".png",System.Drawing.Imaging.ImageFormat.Png);
                    }
                }
            } else Application.Run(f);
        }
    }
}
}