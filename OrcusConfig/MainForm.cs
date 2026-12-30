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
    readonly Panel[] pages=new Panel[9];
    readonly DockNavButton[] nav=new DockNavButton[9];
    readonly QuickPresetCard[] presets=new QuickPresetCard[7];
    readonly string prefs=Path.Combine(Application.LocalUserAppDataPath,"accent.txt");
    Label title,fw,kpi,current,stored,selection,footer,reading,details,advanced;
    Button refresh,apply,save,snapshot;
    Orcus.State device;
    bool busy, stale;
    int chosen=5, theme, tab;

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
        Text="OrcusConfig   /   ZERO    ·    OpenConfig";
        Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        AutoScaleMode=AutoScaleMode.None;
        ClientSize=new Size(984,638);
        FormBorderStyle=FormBorderStyle.FixedSingle;
        MaximizeBox=false;
        StartPosition=FormStartPosition.CenterScreen;
        DoubleBuffered=true;
        BackColor=T.Bg;
        try { int.TryParse(File.ReadAllText(prefs),out theme); } catch(IOException) {}
        if(theme<0 || theme>7) theme=0;
        Build();
        Shown+=(s,e)=>{T.ApplyDarkWindowFrame(this); if(Opacity>0)Request();};
        FormClosing+=(s,e)=>{if(busy)e.Cancel=true;};
    }
    void Build() {
        SuspendLayout();
        while(Controls.Count>0) Controls[0].Dispose();
        T.ApplyAccent(T.PresetColors[theme],30);
        var side=Place(this,new Panel{BackColor=T.Side},0,0,82,638);
        var logo=TextAt(side,"OZ",16,17,50,43,T.Bg,15,true);
        logo.TextAlign=ContentAlignment.MiddleCenter; logo.BackColor=T.Accent;
        string[] labels={"手感","监测","固件","设置","FPS","无线","消抖","有线","寄存器"};
        string[] icons={"⚡","◎","⇪","⚙","∿","◉","⌘","↔","≡"};
        for(int i=0;i<9;i++){
            int n=i;
            nav[i]=Place(side,new DockNavButton{GlyphText=icons[i],CaptionText=labels[i]},9,69+Array.IndexOf(new int[]{0,8,4,7,5,6,1,2,3},i)*57,64,53);
            nav[i].Click+=(s,e)=>ShowPage(n);
            pages[i]=Place(this,new Panel{BackColor=T.Bg},82,84,902,506);
        }
        TextAt(side,"β 7",25,594,52,22,T.Muted,9,true);
        var hero=Place(this,new Panel{BackColor=T.HeroMid},82,0,902,84);
        hero.Paint+=(s,e)=>{using(var g=new LinearGradientBrush(hero.ClientRectangle,T.HeroStart,T.HeroEnd,0f))
            e.Graphics.FillRectangle(g,hero.ClientRectangle);};
        title=TextAt(hero,"LAMZU  ORCUS  H20  8K",22,9,300,36,T.Text,16,true);
        fw=TextAt(hero,"检测中",324,15,114,26,T.Accent,9,true);
        fw.TextAlign=ContentAlignment.MiddleCenter; fw.BackColor=T.AccentSoft;
        kpi=TextAt(hero,"USB  /  37B0:0042",23,45,716,28,T.Muted,9);
        refresh=Btn(hero,"↻   重新读取",756,24,124,()=>Request());
        footer=TextAt(this,"正在检测设备…",102,592,860,40,T.Muted);
        BuildPresets();
        BuildTuning();
        BuildWired();
        BuildFine();
        var monitor=Card(1,"传感器快照","按需读取  /  SPI",18,15,866,220);
        reading=TextAt(monitor,"",22,58,810,54,T.Cyan,15,true);
        details=TextAt(monitor,"",22,117,810,33,T.Muted,10);
        snapshot=Btn(monitor,"读取传感器",22,164,154,()=>Request(-1,false,true),true);
        var motion=Card(1,"运动与时序","设备当前状态",18,250,866,240);
        advanced=TextAt(motion,"",22,48,805,165,T.Text,11);
        var update=Card(2,"固件管理","ORCUS H20 8K   /   0.0.1.9",18,15,866,270);
        TextAt(update,"ZERO  β10     ·     鼠标 + 接收器固件",22,49,800,40,T.Accent,14,true);
        TextAt(update,"接收器缩短射频状态 6 相位调度路径，保留原厂时间窗与全部比较值。\n鼠标仅更新版本识别位；有线 SOF、无线 LOCK 与原厂配方不变。\nβ10 为实验版本，尚未验证实机延迟；刷写时用 USB 直连并保持供电至 PASS。",22,92,820,93,T.Text,10);
        Btn(update,"定位鼠标升级包",22,207,163,()=>Locate("02-*.9-ZERO-beta10.exe"),true);
        Btn(update,"定位接收器升级包",199,207,170,()=>Locate("01-*.9-ZERO-beta10.exe"));
        Btn(update,"查看刷写说明",383,207,153,()=>Locate("刷写说明.md"));
        var warn=Card(2,"恢复与风险","实验版本",18,301,866,189);
        TextAt(warn,"刷写可能导致设备无法启动。升级包不备份、不自动回滚。",22,51,813,32,T.Warn,10,true);
        TextAt(warn,"恢复手感参数可选「原厂配方」并保存。恢复原厂固件需要对应型号的官方升级器。\n官方工厂包可能自动开始写入，请先核对型号。",22,88,816,68,T.Muted,10);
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
        var about=Card(3,"关于","OrcusConfig   /   ZERO β10",18,246,866,244);
        TextAt(about,"基于 Qiye-Theideamaker 的 ViperV4Pro-OpenConfig 与 SuperLamzu 二次开发。\n非盈利研究用途，禁止商用。\n\n仅适用于 ORCUS H20 8K 有线配置接口。寄存器为零不代表全部滤波关闭，\n实际手感、延迟和稳定性需实机验证。",22,53,814,157,T.Muted,10);
        if(device!=null) LoadTuning(device,-1,true);
        ShowPage(tab);
        Render();
        ResumeLayout();
    }
    void Locate(string pattern) {
        var paths=Directory.GetFiles(Application.StartupPath,pattern);
        if(paths.Length==1) Process.Start("explorer.exe","/select,\""+paths[0]+"\"");
        else MessageBox.Show("未找到唯一的对应文件，请检查完整发布目录。");
    }
    void ShowPage(int n) {
        tab=n;
        for(int i=0;i<9;i++){pages[i].Visible=i==n; nav[i].IsActive=i==n; nav[i].Invalidate();}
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
        fw.Text=s==null?"未连接":s.Firmware;
        kpi.Text=s==null?"USB   /   37B0:0042    ·    等待有线连接":
            "USB 有线     /     FPS  "+s.Timing+"     /     "+s.Motion+"     /     LOCK  "+s.Phase+"     /     ABS  "+s.Link;
        current.Text="当前档位     "+(s==null?"—":s.Current);
        stored.Text="板载记录     "+(s==null?"—":s.Stored);
        footer.Text=s==null?"请使用 USB 数据线连接鼠标。":stale?"上次操作失败，显示最后一次已验证状态；请重新读取后再写入。":!s.Zero?"当前 SUPER 支持读取和分档消抖，请在固件页查看升级说明。":
            !s.Live?"已连接 ZERO β1   ·   升级到 β2 可按需读取传感器寄存器。":s.Usb==null?"已连接 ZERO β2   ·   建议升级到 β10。":s.Beta10?"已连接 ZERO β10   ·   接收器状态 6 调度已精简，接收器版本需单独核对。":s.Beta9?"已连接 ZERO β9   ·   已优化有线时间戳路径，接收器版本需单独核对。":s.Beta8?"已连接 ZERO β8   ·   支持有线 SOF 抗抖与无线 LOCK。":s.Beta7?"已连接 ZERO β7   ·   接收器 SOF 捕获顺序已修正；支持软件读取调相。":s.Beta6?"已连接 ZERO β6   ·   冷启动或传感器重启会重放当前设置。":s.Beta5?"已连接 ZERO β5   ·   支持寄存器调节和帧率跟随。":s.Beta4?"已连接 ZERO β4   ·   支持无线 8K LOCK 和扩展快照。":"已连接 ZERO β3   ·   寄存器自定义和帧率跟随需要 β5。";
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
    }
    async void Request(int mode=-1,bool persist=false,bool sample=false,Func<Orcus,Orcus.State> change=null,int scope=-1,bool readOnly=false) {
        if(busy) return;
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
            if(args.Length>0 && (args[0]=="--preview" || args[0]=="--preview-offline")){
                if(args[0]=="--preview")
                try { using(var o=new Orcus())f.device=o.Run(); } catch(IOException) {}
                if(f.device!=null) f.LoadTuning(f.device,-1,true);
                f.Render();
                f.Opacity=0; f.Show();
                for(int i=0;i<9;i++){
                    if(i==4 && args[0]=="--preview-offline")f.rate.SelectedIndex=39;
                    f.ShowPage(i);
                    using(var b=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(b,new Rectangle(0,0,f.Width,f.Height));b.Save("page"+i+".png");}
                }
            } else Application.Run(f);
        }
    }
}
}
