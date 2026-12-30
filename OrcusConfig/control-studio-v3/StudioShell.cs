// Orcus Control Studio, native Windows control surface.
// Non-commercial derivative of Qiye-Theideamaker / ViperV4Pro-OpenConfig.
// https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig (see repository LICENSE).
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Windows.Forms;
using T=ViperConfig4.UiTheme;

namespace OrcusConfig {
sealed partial class MainForm {
    static readonly string[] pageNames={"手感预设","传感器快照","固件与恢复","界面设置","传感器帧率","无线读取调相","按键消抖","有线 SOF","死区与平滑","设备总览","同步中心","回报率分析","DPI · 回报率 · LOD","原厂性能选项","配置档与快触","时钟与寄存器"};
    static readonly string[] pageHints={"手感 / 在六组配方间比较，再决定是否应用","诊断 / 读取一次寄存器快照，不做后台采样","维护 / 区分鼠标、接收器与实验包；此处不刷写","外观 / 配色仅保存在电脑上","性能 / 传感器 FPS 与 USB 回报率是两项不同设置","同步 / 以无线发送时隙为参考调整读取","输入 / 三个配置档分别保存","同步 / 以 USB SOF 为参考调整传感器读取","传感器 / 编辑死区、平滑和 CPI 降档选项","工作区 / 查看设备、当前配置与下一步","时序 / 区分读取调相、帧率跟随和曝光锁相","工具 / 离线查看报告频率与长间隔，不改设备回报率","设备 / 原厂活动配置档，确认后写入并回读","设备 / 已证原厂选项，与ZERO高级设置独立","设备 / 原厂活动配置档和快速触发槽","研究 / 静态MCU拓扑和固定寄存器快照，不任意写入"};
    Label breadcrumb,homeFeel,homeTiming,homeApi,homeNote;
    Label[] capBadges=new Label[4];
    Button presetRead;
    Label Badge(Control p,string caption,int x,int y,int w,Color col) {
        var l=TextAt(p,caption,x,y,w,24,col,9,true);
        l.BackColor=T.Card2; l.TextAlign=ContentAlignment.MiddleCenter;
        return l;
    }
    void BuildStudioFrame() {
        var side=Place(this,new Panel{BackColor=T.Side},0,0,194,662);
        TextAt(side,"ORCUS",16,14,164,36,T.Text,23,true);
        TextAt(side,"CONTROL   /   STUDIO",19,50,164,19,T.Accent,8,true);
        int y=81;
        NavGroup(side,"工作台",ref y,new[]{9,10});
        NavGroup(side,"设备设置",ref y,new[]{12,13,14,0,8,4,7,5,6});
        NavGroup(side,"工具与维护",ref y,new[]{15,1,11,2,3});
        TextAt(side,"STUDIO  03  /  WINDOWS",18,626,174,23,T.Muted,8);
        var head=Place(this,new Panel{BackColor=T.Side},194,0,902,109);
        Place(head,new Panel{BackColor=T.Border},0,108,902,1);
        title=TextAt(head,"",20,10,455,41,T.Text,20,true);
        breadcrumb=TextAt(head,"",23,55,530,35,T.Muted,10);
        fw=Badge(head,"尚未连接",566,19,126,T.Cyan);
        kpi=TextAt(head,"",541,55,175,24,T.Muted,8);
        kpi.TextAlign=ContentAlignment.MiddleCenter;
        refresh=Btn(head,"连接设备",727,19,151,()=>ConnectAll(),true);
        linkPick=NativeCombo(head,727,62,151,new object[]{"鼠标有线","Crystal 接收器"});
        linkPick.SelectedIndex=preferReceiver?1:0;
        linkPick.SelectedIndexChanged+=(sender,ev)=>PortChanged();
        for(int i=0;i<pages.Length;i++)
            pages[i]=Place(this,new Panel{BackColor=T.Bg},194,109,902,506);
        var band=Place(this,new Panel{BackColor=T.Side},194,615,902,47);
        Place(band,new Panel{BackColor=T.Border},0,0,902,1);
        footer=TextAt(band,"",21,4,862,39,T.Muted,9);
    }
    void NavGroup(Control side,string group,ref int y,int[] ids) {
        TextAt(side,group,18,y,152,22,T.Dim,8,true);
        y+=23;
        foreach(int id in ids){
            int target=id;
            var b=Place(side,new Button{FlatStyle=FlatStyle.Flat,BackColor=T.Side,
                Text=pageNames[id], ForeColor=T.Muted,Cursor=Cursors.Hand,UseMnemonic=false,
                Padding=new Padding(11,0,0,0),TextAlign=ContentAlignment.MiddleLeft,
                Font=new Font("Microsoft YaHei UI",9,FontStyle.Bold)},10,y,174,26);
            b.FlatAppearance.BorderColor=T.Side; b.FlatAppearance.MouseOverBackColor=T.Card2;
            b.AccessibleName=pageNames[id]; b.Click+=(s,e)=>ShowPage(target);
            nav[id]=b; y+=28;
        }
        y+=5;
    }
    Label Metric(string head,string sub,int x,int width) {
        var p=Card(9,head,"",x,15,width,109);
        var l=TextAt(p,"—",15,39,width-30,32,T.Text,11,true);
        TextAt(p,sub,15,74,width-30,24,T.Muted,8);
        return l;
    }
    void BuildStudioHome() {
        homeApi=Metric("连接接口","仅从已读鼠标报告识别",18,276);
        homeFeel=Metric("当前手感","板载记录另见「手感预设」",307,276);
        homeTiming=Metric("传感器时序","设置读数，不是回报率测量",596,288);
        var setup=Card(9,"调整手感","从预设开始，改动不会随切页写入",18,139,426,185);
        TextAt(setup,"在新原厂页查看 DPI、回报率与LOD。高级手感仍可临时应用或保存。",19,60,389,58,T.Text,10);
        Btn(setup,"DPI / 回报率",20,128,143,()=>ShowPage(12),true);
        Btn(setup,"手感预设",176,128,119,()=>ShowPage(0));
        var flow=Card(9,"检查时序","先确认参考时钟与作用对象",458,139,426,185);
        TextAt(flow,"有线跟随 USB 帧，无线跟随发包时隙。两者调的是读取时机，不等于锁住传感器曝光。",19,57,386,65,T.Text,10);
        Btn(flow,"同步中心",20,128,121,()=>ShowPage(10),true);
        Btn(flow,"传感器帧率",155,128,131,()=>ShowPage(4));
        var guide=Card(9,"诊断与设备资料","USB 有线配置  /  ORCUS H20 8K",18,338,866,151);
        homeNote=TextAt(guide,"",20,48,811,42,T.Muted,9);
        presetRead=Btn(guide,"只读快照",20,95,121,()=>ShowPage(1));
        Btn(guide,"固件与恢复",154,95,131,()=>ShowPage(2)); Btn(guide,"回报率分析",299,95,134,()=>ShowPage(11));
    }
    void BuildStudioSync() {
        var p=Card(10,"同步能力","三种不同层级的设置；没有经验证的原生曝光锁相开关",18,15,866,365);
        string[] heads={"有线 SOF","无线 LOCK","帧率跟随 ×1 / ×2","原生 SensorLock"};
        string[] txt={"调整 SPI 读取相对 USB 帧的时刻，不控制曝光。","调整读取相对无线时隙的提前量；8K 由固件能力位判断。","按节拍设标称 FPS，不测量每一帧的曝光相位。","需要真正的逐帧传感器反馈和闭环；未作为可用功能提供。"};
        int[] dest={7,5,4,-1};
        for(int i=0;i<4;i++) {
            int y=54+73*i,to=dest[i];
            if(i>0)Place(p,new Panel{BackColor=T.BorderSoft},20,y-4,824,1);
            TextAt(p,heads[i],21,y,216,27,T.Text,10,true);
            TextAt(p,txt[i],21,y+29,630,23,T.Muted,9);
            capBadges[i]=Badge(p,"",242,y+1,115,i==3?T.Warn:T.Cyan);
            var b=Btn(p,to<0?"尚未实现":"查看设置",709,y+4,129,()=>{if(to>=0)ShowPage(to);});
            if(to<0)b.Enabled=false;
        }
        var foot=Card(10,"如何判断是否生效","不要把读数当作实测延迟",18,394,866,95);
        TextAt(foot,"查看有线页的 SOF / SPI 计数；无线 LOCK 设置和标称 FPS 不能证明端到端延迟、USB 回报率或原生 SensorLock。",20,43,828,40,T.Muted,9);
    }
    static string PackagePath(string name) {
        // Fixed names only; prefer the actual sibling release directory, not a download or updater.
        var release=Directory.GetParent(Application.StartupPath);
        if(release==null || !String.Equals(release.Name,"release",StringComparison.OrdinalIgnoreCase))return null;
        var folder=Path.Combine(release.FullName,name);
        return Directory.Exists(folder)?folder:null;
    }
    void BrowsePackage(string name) {
        var dir=PackagePath(name);
        if(dir==null){MessageBox.Show("未找到对应发布目录；请将 Studio 放回项目 release 子目录。");return;}
        try {Process.Start("explorer.exe","\""+dir+"\"");}
        catch(Exception e){MessageBox.Show("无法打开目录："+e.Message);}
    }
    void BuildStudioCatalog() {
        var p=Card(2,"本地固件目录","只打开资源管理器，不运行升级器，也不自动识别或安装分支",18,15,866,361);
        string[] dirs={"LOW-LATENCY-W4-R3","beta10","LOW-LATENCY-W1-M1-W2-W3","LOW-LATENCY-W1-M1-W2","USB-QUEUE-GUARD-R2","RESOURCE-AUDIT-E2"};
        string[] what={"W4 / R3 最新候选","β10 基线","W3 · 鼠标","W2 · 鼠标","R2 · 接收器","E2 · 资源审计"};
        string[] note={"鼠标与接收器独立候选；共享协议，按各自说明处理。","原有鼠标/接收器基线及恢复。","鼠标实验版本；β10 兼容配置接口。","较早鼠标候选；本页不启动升级器。","仅接收器候选；不适用于鼠标端。","仅审计版本；不是逐帧捕获或闭环。"};
        for(int i=0;i<dirs.Length;i++){
            string n=dirs[i];int y=49+50*i;
            if(i!=0)Place(p,new Panel{BackColor=T.BorderSoft},20,y-3,824,1);
            TextAt(p,what[i],20,y+2,190,35,T.Text,10,true);
            TextAt(p,note[i],213,y+2,478,35,T.Muted,9);
            bool exists=PackagePath(n)!=null;
            Btn(p,exists?"打开目录":"目录未找到",699,y,139,()=>BrowsePackage(n)).Enabled=exists;
        }
        var warn=Card(2,"恢复要分两种","本页不提供一键刷写",18,390,866,99);
        TextAt(warn,"恢复手感：回到「手感预设」选原厂配方，再临时应用或保存。恢复固件：按对应型号的包内说明手动处理。",20,43,828,43,T.Warn,9);
    }
    void RenderStudio() {
        var s=device;
        bool ok=s!=null && s.Supported;
        refresh.Text=s==null?"连接设备":"重新读取";
        fw.ForeColor=stale?T.Warn:ok?T.Accent:T.Muted;
        homeApi.Text=s==null?"未读取":s.Beta10?"β10 兼容接口":s.Firmware;
        homeFeel.Text=s==null?"未读取":s.Current;
        homeTiming.Text=s==null?"未读取":s.Timing;
        homeNote.Text=stale?"通信失败；上方是最后一次成功读取的值，写入已锁定。":s==null?
            "未读取设备。可以先浏览各页，连接后才能确认可用设置；快照只在你主动点击时采集。":
            "已读取鼠标，未据此识别接收器版本。E1/E2、W1/M1 等分支不能仅靠 β10 接口标记区分。";
        capBadges[0].Text=stale?"待复核":!ok?"未确认":s.Usb!=null?"接口可用":"不支持";
        capBadges[1].Text=stale?"待复核":!ok?"未确认":s.Zero?(s.Beta4?"含 8K 选项":"基础 LOCK"):"不支持";
        capBadges[2].Text=stale?"待复核":!ok?"未确认":s.Beta5?"接口可用":"不支持";
        capBadges[3].Text="研究中";
        RefreshFpsGuard();
    }
    void RefreshFpsGuard(){
        if(writes[0]==null || writes[1]==null)return;
        var s=device; bool ok=!busy && !stale && s!=null && s.Supported && s.Zero;
        bool follow=rate.SelectedIndex==38 || rate.SelectedIndex==39;
        writes[0].Enabled=writes[1].Enabled=ok && (!follow || (s.Beta5 && (!linkSof.Checked || s.Usb!=null)));
        writes[1].BackColor=writes[1].Enabled?T.Accent:T.Card2;
        linkSof.Enabled=ok && s.Beta5 && s.Usb!=null;
    }
}
}