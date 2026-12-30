// Read-only evidence/control index for fixed ZERO sensor snapshot fields.
using System;
using System.Drawing;
using System.Windows.Forms;
using System.Collections.Generic;
using T=ViperConfig4.UiTheme;
namespace OrcusConfig {
sealed partial class MainForm {
    sealed class RegInfo{
        internal readonly string Address,Description,Action;
        internal readonly int Offset;
        internal RegInfo(string a,int i,string d,string action){Address=a;Offset=i;Description=d;Action=action;}
    }
    static readonly RegInfo[] RegisterInfos={
        new RegInfo("07:42",14,"时序 U：已知名义帧率设置","传感器帧率"),
        new RegInfo("06:53",15,"Slow 时序：不是 bank01:53 的帧计数","传感器帧率"),
        new RegInfo("06:62",16,"Fast 时序：已知名义帧率设置","传感器帧率"),
        new RegInfo("06:6B",17,"已知死区字段；0 不证明所有内部处理关闭","死区与平滑"),
        new RegInfo("0C:4D",18,"已知平滑字段（与下一项同组调节）","死区与平滑"),
        new RegInfo("18:54",19,"已知第二处平滑字段","死区与平滑"),
        new RegInfo("05:44",26,"bit 6 为已证 CPI 降档 B 位配方选项","死区与平滑"),
        new RegInfo("18:41",35,"原厂 LOD 五档运行值 C2/C7/CE/D2/D9；非曝光相位","DPI / LOD 原厂"),
        new RegInfo("05:4A",27,"模式相关，具体物理语义未确认","仅观察"),
        new RegInfo("05:60",28,"模式相关，具体物理语义未确认","仅观察"),
        new RegInfo("06:54",29,"候选观测，语义未确认","仅观察"),
        new RegInfo("06:6D",30,"候选观测，语义未确认","仅观察"),
        new RegInfo("06:6E",31,"候选观测，语义未确认","仅观察"),
        new RegInfo("18:61",32,"候选观测，语义未确认","仅观察"),
        new RegInfo("18:62",33,"候选观测，语义未确认","仅观察"),
        new RegInfo("18:40",34,"不同型号语义不能直接移植；没有帧相位证据","仅观察"),
        new RegInfo("18:43",36,"候选观测，非已证 SensorLock 开关","仅观察"),
        new RegInfo("18:46",37,"候选观测，非已证曝光控制","仅观察"),
        new RegInfo("06:57",38,"候选观测，语义未确认","仅观察"),
        new RegInfo("00:0F",40,"原厂快照，只读","仅观察"),
        new RegInfo("00:10",41,"原厂快照，只读","仅观察")
    };
    Label mcuLabel,spiLabel,topologyNote,regsStatus;
    Button regRead;
    ListView regList;
    void BuildEvidence(){
        var clk=Card(15,"MCU、时钟与内核归属","静态已证据 ≠ 实机读回 / 不存在可验证的多核切换",18,15,866,167);
        mcuLabel=TextAt(clk,"CPURAD × 两端：额定固定 256 MHz；CPUAPP 是另一独立系统核心，含 DVFS。",20,47,819,31,T.Text,10,true);
        spiLabel=TextAt(clk,"SPIM130：额定上限8 Mbps；暂无实际分频读数。",20,81,819,28,T.Cyan,10,true);
        topologyNote=TextAt(clk,"SPI / RF / USB热路径已有各自核心和中断资源归属，不是 Windows CPU 亲和性。当前接口不支持安全迁移/负载选择、改CPUPLL或CPUAPP电压。",20,116,824,41,T.Muted,9);
        var regs=Card(15,"传感器固定白名单快照","按需读取已有ZERO协议；数值仅十六进制，未知项无写权限",18,197,866,293);
        regsStatus=TextAt(regs,"未读取。需有线 ZERO β2+，不同版本支持字段数不同。",20,43,620,33,T.Cyan,9,true);
        regRead=Btn(regs,"读取固定快照",685,43,158,()=>Request(-1,false,true));
        regList=Place(regs,new ListView{View=View.Details,HeaderStyle=ColumnHeaderStyle.Nonclickable,MultiSelect=false,FullRowSelect=true,HideSelection=false,
            BackColor=T.Card2,ForeColor=T.Text,BorderStyle=BorderStyle.FixedSingle,Font=new Font("Microsoft YaHei UI",9)},20,82,824,157);
        regList.Columns.Add("寄存器",79);regList.Columns.Add("读回",65);regList.Columns.Add("证据 / 用途",507);regList.Columns.Add("设置入口",150);
        foreach(var r in RegisterInfos)regList.Items.Add(new ListViewItem(new[]{r.Address,"—",r.Description,r.Action}));
        Btn(regs,"帧率",20,249,96,()=>ShowPage(4));
        Btn(regs,"死区/平滑",129,249,120,()=>ShowPage(8));
        Btn(regs,"原厂 LOD",262,249,117,()=>ShowPage(12));
        TextAt(regs,"双平滑和LOD等只走有范围、已证协议。无任意地址写入功能。",396,245,445,40,T.Warn,9);
    }
    internal static string RegValue(Orcus.State s,int off,bool stale){
        return stale || s==null || s.Sensor==null || off<0 || off>=s.Sensor.Length ? "—":s.Sensor[off].ToString("X2");
    }
    void RenderEvidence(){
        if(regList==null||regList.IsDisposed)return;
        var s=device;
        bool valid=!preferReceiver && s!=null && s.Supported;
        regRead.Enabled=valid&&s.Live&&!busy;
        var a=valid&&!stale?s.Usb:null;
        string division="";
        // Existing wired USB diagnostic protocol exposes a tagged divider when new SPI starts.
        if(a!=null&&a.Length>=30&&s.FreshSpi&&a[26]>0&&Orcus.Word(a,28)==0xf9a5)
            division=String.Format("当前有线新 SPI 读回分频 ÷{0}（标称 {1:0.##} MHz，非测频）",a[26],16.0/a[26]);
        spiLabel.Text="SPIM130：额定上限8 Mbps；"+(division.Length==0?"暂无新 SPI 分频读数。":division);
        regsStatus.Text=preferReceiver?"接收器模式：高级快照不可用。":!valid?"未读取有线 ZERO 设备。":
            stale?"最后读数已失效，需重新读取。":s.Sensor==null?"已连接；点击「读取固定快照」。":
            "上次读回 "+s.SampleTime.ToString("HH:mm:ss")+" · "+s.Sensor.Length+" 字节快照（不是连续波形）";
        regList.BeginUpdate();
        for(int i=0;i<RegisterInfos.Length;i++)
            regList.Items[i].SubItems[1].Text=RegValue(valid?s:null,RegisterInfos[i].Offset,stale);
        regList.EndUpdate();
    }
}
}
