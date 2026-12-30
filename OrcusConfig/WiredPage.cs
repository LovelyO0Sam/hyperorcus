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
using System.Windows.Forms;
using ViperConfig4;
using T=ViperConfig4.UiTheme;

namespace OrcusConfig {
sealed partial class MainForm {
    ToggleSwitch usbEnable;
    NumericUpDown usbLead;
    Label usbState,usbTiming,usbCounters,usbSaved;
    Button usbApply,usbSave,usbRead;

    void BuildWired() {
        var config=Card(7,"有线 USB 同步","SOF   /   实验功能，默认关闭",18,15,866,239);
        usbEnable=Switch(config,"对齐传感器读取","以 USB 帧起始中断为基准，微调下一次运动读取。\n仅适用于有线 1 / 2 / 4 / 8 kHz。",22,50,357);
        usbLead=Number(config,"目标提前量  ·  μs",405,48,16,110,48,150);
        Btn(config,"32 μs",576,72,79,()=>usbLead.Value=32);
        Btn(config,"48 μs",665,72,79,()=>usbLead.Value=48);
        Btn(config,"80 μs",754,72,86,()=>usbLead.Value=80);
        TextAt(config,"提前量越大，采样越早。建议先临时应用，移动鼠标并刷新读数。若出现卡顿，关闭同步并重新应用。",22,129,823,36,T.Muted);
        usbSaved=TextAt(config,"",22,182,450,36,T.Text,10,true);
        usbApply=Btn(config,"仅本次应用",492,182,163,()=>ApplyWired(false));
        usbSave=Btn(config,"应用并保存",668,182,177,()=>ApplyWired(true),true);
        var live=Card(7,"同步监测","按需读取两次，计数为 16 位循环值",18,269,866,221);
        usbState=TextAt(live,"",22,49,650,35,T.Accent,13,true);
        usbTiming=TextAt(live,"",22,93,814,29,T.Text,10);
        usbCounters=TextAt(live,"",22,125,814,30,T.Cyan);
        usbRead=Btn(live,"刷新读数",690,46,149,()=>Request(-1,false,false,null,7,true));
        TextAt(live,"相位值来自中断和 SPI 启动时间戳，包含中断响应误差，不能代表端到端延迟。无线 LOCK 在无线页单独设置。",22,166,820,37,T.Muted);
    }
    void LoadWired(Orcus.State s) {
        usbEnable.SetCheckedSilent(s.Values.UsbLead!=0);
        if(s.Values.UsbLead!=0)usbLead.Value=s.Values.UsbLead;
    }
    static string FormatLead(int value) {return value==0?"关闭":value+" μs";}
    void DisplayWired() {
        var s=device;
        bool ready=s!=null && s.Usb!=null && s.Supported;
        pages[7].Enabled=!busy;
        usbApply.Enabled=usbSave.Enabled=ready && !busy && !stale;
        usbRead.Enabled=ready && !busy;
        usbSave.BackColor=usbSave.Enabled?T.Accent:T.Card2;
        usbSave.FlatAppearance.BorderColor=usbSave.Enabled?T.Accent:T.Border;
        usbState.ForeColor=T.Accent;
        usbSaved.Text="当前   —      /      板载   —";
        usbTiming.Text="连接运行 ZERO β3 或更新版本 的鼠标后，可查看采样提前量和定时器周期。";
        usbCounters.Text="SOF   —          SPI   —          SPI 分频   —";
        usbState.Text=s==null?"等待 USB 连接":"当前鼠标固件不支持有线同步";
        if(!ready)return;
        var a=s.Usb;
        int target=a[2], status=a[3];
        usbSaved.Text="当前   "+FormatLead(target)+"       /       板载   "+
            (s.Record==null?"未保存":FormatLead(Orcus.Word(s.Record,15)>>9));
        string[] messages={"等待定时器","等待 SOF","正在调相","等待运动读取","当前模式不适用","本次调整已跳过","估计相位误差在 ±3 μs 内"};
        bool fresh=target>0 && s.FreshSof && s.FreshSpi && (status==2 || status==6);
        usbState.Text=target==0?"同步已关闭":status==4?messages[4]:!s.FreshSpi?"未观察到新的运动 SPI 读取":
            !s.FreshSof?"未观察到新的 SOF 参考帧":messages[status];
        if(target>0 && !fresh)usbState.ForeColor=T.Warn;
        usbTiming.Text=string.Format("估计提前量    {0}          定时器周期    {1}          每毫秒节拍    {2}",
            fresh?Orcus.Word(a,8)+" μs":"—",fresh?Orcus.Word(a,22)+" μs":"—",target>0?a[21].ToString():"—");
        string spi=target>0 && s.FreshSpi && Orcus.Word(a,28)==0xf9a5 && a[26]>0 ?
            string.Format("SPIM130    ÷{0}   ·   标称 {1:0.##} MHz",a[26],16.0/a[26]):"SPI 分频   —";
        usbCounters.Text=string.Format("SOF 参考帧    {0}          SPI 启动    {1}          {2}",Orcus.Word(a,10),Orcus.Word(a,12),spi);
    }
    void ApplyWired(bool persist) {
        if(stale) return;
        int lead=usbEnable.Checked?(int)usbLead.Value:0;
        if(persist && MessageBox.Show("将有线同步设为「"+FormatLead(lead)+"」，并同时保存设备当前全部高级设置？",
            "确认板载写入",MessageBoxButtons.OKCancel,MessageBoxIcon.Question)!=DialogResult.OK)return;
        Request(-1,persist,false,o=>o.ConfigureUsb(lead,persist),7);
    }
}
}
