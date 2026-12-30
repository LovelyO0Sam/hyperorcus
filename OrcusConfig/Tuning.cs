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
using System.Drawing;
using System.Windows.Forms;
using ViperConfig4;
using T=ViperConfig4.UiTheme;

namespace OrcusConfig {
// Native owner-draw combo boxes need an explicit client render for WM_PRINT.
sealed class Picker : DarkComboBox {
    protected override void WndProc(ref Message m) {
        base.WndProc(ref m);
        if((m.Msg==0x317 || m.Msg==0x318) && m.WParam!=IntPtr.Zero) {
            using(var g=Graphics.FromHdc(m.WParam)) {
                using(var fill=new SolidBrush(T.Input)) g.FillRectangle(fill,ClientRectangle);
                using(var pen=new Pen(T.Border))g.DrawRectangle(pen,0,0,Width-1,Height-1);
                TextRenderer.DrawText(g,Text,Font,new Rectangle(7,0,Width-32,Height),T.Text,
                    TextFormatFlags.VerticalCenter|TextFormatFlags.EndEllipsis|TextFormatFlags.SingleLine);
                TextRenderer.DrawText(g,"▼",Font,new Rectangle(Width-23,0,22,Height),T.Muted,TextFormatFlags.VerticalCenter);
            }
        }
    }
}
sealed class UiDraft {
    public int Chosen,Rate,Unit,Slow,Fast,Lead,Profile,UsbLead,Dz,Sm;
    public bool LinkSof,Lock,Lock8,Tracking,Direct,Abs,UsbEnable,DownB;
    public int[] Db=new int[4];
}
sealed partial class MainForm {
    DarkComboBox rate,profile;
    NumericUpDown unit,slow,fast,lead;
    NumericUpDown[] db=new NumericUpDown[4];
    ToggleSwitch linkSof;
    Label timingNote;
    ToggleSwitch lockOn,lock8,tracking,direct,abs;
    Label[] preview=new Label[3];
    Label estimate,actual,wireState,dbState,leadInfo;
    Button[] writes=new Button[5];

    NumericUpDown Number(Control p,string caption,int x,int y,int min,int max,int initial,int width) {
        TextAt(p,caption,x,y,width,24,T.Muted);
        return Place(p,new NumericUpDown {Minimum=min,Maximum=max,Value=initial,
            BackColor=T.Input,ForeColor=T.Text,BorderStyle=BorderStyle.FixedSingle,
            TextAlign=HorizontalAlignment.Center,Font=new Font("Consolas",13,FontStyle.Bold)},x,y+29,width,32);
    }
    ToggleSwitch Switch(Control p,string name,string hint,int x,int y,int width) {
        TextAt(p,name,x,y,width-64,26,T.Text,10,true);
        TextAt(p,hint,x,y+32,width,44,T.Muted);
        return Place(p,new ToggleSwitch(),x+width-54,y+2,44,22);
    }
    void Actions(Control p,int idx,int y,bool timing) {
        writes[idx]=Btn(p,"仅本次应用",492,y,163,()=>ApplyPage(timing,false));
        writes[idx+1]=Btn(p,"应用并保存",668,y,177,()=>ApplyPage(timing,true),true);
    }
    void BuildTuning() {
        var timing=Card(4,"传感器 FPS","37 组预设  /  帧率跟随  /  自定义",18,15,866,289);
        rate=Place(timing,new Picker{Font=new Font("Microsoft YaHei UI",10),MaxDropDownItems=10,IntegralHeight=false,DropDownHeight=245},22,55,414,32);
        rate.Items.AddRange(Orcus.Presets);
        rate.Items.Add("自定义   ·   U / Slow / Fast");
        rate.SelectedIndex=0;
        Btn(timing,"原厂",456,51,112,()=>rate.SelectedIndex=0);
        Btn(timing,"16k 预设",578,51,122,()=>rate.SelectedIndex=5);
        Btn(timing,"20k 预设",710,51,130,()=>rate.SelectedIndex=1);
        unit=Number(timing,"U   ·   07:42",22,108,1,255,50,167);
        slow=Number(timing,"Slow   ·   06:53",204,108,1,255,1,167);
        fast=Number(timing,"Fast   ·   06:62",386,108,1,255,1,167);
        for(int i=0;i<3;i++) preview[i]=TextAt(timing,"—",22+i*182,137,167,30,T.Text,12,true);
        estimate=TextAt(timing,"",575,111,268,62,T.Accent,10,true);
        TextAt(timing,"帧率跟随按当前节拍设置整数倍 FPS。可联动有线 SOF，无线 LOCK 另设，不代表曝光已锁相。",22,194,819,31,T.Muted);
        TextAt(timing,"高帧率可能增加功耗或导致跟踪异常。此处仅调传感器时序，USB 回报率和 SPI 时钟保持不变。",22,228,819,31,T.Warn);
        rate.SelectedIndexChanged+=(s,e)=>Estimate();
        foreach(var n in new[]{unit,slow,fast}) n.ValueChanged+=(s,e)=>Estimate();
        var result=Card(4,"应用与回读","保存范围包括当前全部高级设置",18,319,866,171);
        actual=TextAt(result,"",22,45,820,49,T.Text,10);
        timingNote=TextAt(result,"切档后等待传感器完成写入并校验。",22,106,450,36,T.Muted);
        linkSof=Place(result,new ToggleSwitch(),22,113,44,22);
        linkSof.Visible=false;
        Actions(result,0,106,true);
        var wireless=Card(5,"无线锁相   /   LOCK","控制读取相对无线时隙的提前量",18,15,866,196);
        lockOn=Switch(wireless,"无线 LOCK","无线 1 / 2 / 4 kHz 可用原生锁相。\n这项设置不控制有线 USB SOF。",22,51,310);
        lead=Number(wireless,"提前量  ·  μs",365,50,0,499,0,146);
        tracking=Switch(wireless,"静止跟踪","启用后，静止期间也继续调整\n无线读取时机。",564,51,275);
        TextAt(wireless,"8K LOCK  ·  实验",22,139,145,36,T.Text,10,true);
        lock8=Place(wireless,new ToggleSwitch(),170,146,44,22);
        leadInfo=TextAt(wireless,"",235,135,607,46,T.Cyan,9);
        lock8.CheckedChanged+=(s,e)=>{
            if(lock8.Checked) {
                lockOn.Checked=true;
                if(lead.Value<16 || lead.Value>54) lead.Value=32;
            }
            Estimate();
        };
        lockOn.CheckedChanged+=(s,e)=>{ if(!lockOn.Checked)lock8.Checked=false; };
        lead.ValueChanged+=(s,e)=>Estimate();
        var motion=Card(5,"运动路径与位移","无线生效",18,225,866,265);
        direct=Switch(motion,"Direct 直通","关闭使用 Thread。开启后在队列空闲时使用 Direct，忙时走原厂线程。",22,51,380);
        abs=Switch(motion,"ABS 累计位移","需配套 SUPER 接收器。鼠标单独重启时，首份报告可能引起光标跳动。",446,51,390);
        wireState=TextAt(motion,"",22,138,822,54,T.Text,9);
        TextAt(motion,"保存包含设备当前生效的 FPS 和手感档。",22,208,450,36,T.Muted);
        Actions(motion,2,208,false);
        var clicks=Card(6,"按键消抖","独立写入鼠标配置档   /   0–255 ms",18,15,866,268);
        profile=Place(clicks,new Picker{Font=new Font("Microsoft YaHei UI",10)},22,53,230,30);
        profile.Items.AddRange(new[]{"配置档  1","配置档  2","配置档  3"});
        profile.SelectedIndex=0;
        TextAt(clicks,"选择写入目标不会切换鼠标当前使用的配置档。",278,50,560,35,T.Muted);
        string[] keys={"PRE","POST","PLOCK","RELOCK"};
        for(int i=0;i<4;i++)db[i]=Number(clicks,keys[i]+"   ·   ms",22+207*i,109,0,255,0,190);
        profile.SelectedIndexChanged+=(s,e)=>LoadDebounce(device);
        Btn(clicks,"还原读数",22,203,151,()=>LoadDebounce(device));
        Btn(clicks,"原厂参考值",187,203,151,()=>FillDebounce(new byte[]{0,0,2,20,20}));
        writes[4]=Btn(clicks,"写入并保存此档",636,203,205,SaveDebounce,true);
        var all=Card(6,"设备读数","PRE  /  POST  /  PLOCK  /  RELOCK",18,297,866,193);
        dbState=TextAt(all,"",22,43,810,88,T.Text,10);
        TextAt(all,"消抖写入后由原厂固件安排保存。过低的消抖可能造成误触或连击。",22,136,817,36,T.Warn);
        Estimate();
    }
    void Estimate() {
        bool follow=rate.SelectedIndex==38 || rate.SelectedIndex==39;
        if(linkSof!=null) {
            linkSof.Visible=follow;
            if(!follow) linkSof.SetCheckedSilent(false);
            timingNote.Left=follow?80:22;
            timingNote.Width=follow?405:450;
            timingNote.Text=follow?"同时开启有线 SOF（已开保留，未开取 48 μs）":"切档后等待传感器完成写入并校验。";
        }
        bool custom=rate.SelectedIndex==40;
        unit.Enabled=slow.Enabled=fast.Enabled=custom;
        var numbers=rate.SelectedIndex>0 && rate.SelectedIndex<38 ? Orcus.Presets[rate.SelectedIndex].Split('·')[1].Split('/') : null;
        for(int i=0;i<3;i++){
            preview[i].Visible=!custom;
            preview[i].Text=numbers==null?"—":numbers[i].Trim();
            preview[i].TextAlign=ContentAlignment.MiddleCenter;
        }
        if(!custom) {
            unit.Visible=slow.Visible=fast.Visible=false;
            estimate.Text=rate.SelectedIndex==38?"随每毫秒节拍 ×1":rate.SelectedIndex==39?"随每毫秒节拍 ×2":rate.SelectedIndex==0?"跟随当前原厂配方":"时序参数见所选预设";
        }
        else {
            unit.Visible=slow.Visible=fast.Visible=true;
            estimate.Text=slow.Value<fast.Value?"慢速倍率不能小于快速倍率":
            string.Format("标称 FPS\n{0:N0} – {1:N0}",800000m/unit.Value/slow.Value,800000m/unit.Value/fast.Value);
        }
        if(lock8!=null) leadInfo.Text=lock8.Checked?
            "8 kHz 允许 16–54 μs。各无线档共享提前量，建议先临时试用 32 μs。":
            (device!=null && device.Beta4?"":"8K 需 β4。")+"0 自动取 80 μs。1 / 2 / 4 kHz 上限分别为 492 / 242 / 117 μs。";
    }
    void FillDebounce(byte[] values) {
        for(int i=0;i<4;i++)db[i].Value=values[i+1];
    }
    void LoadDebounce(Orcus.State s) {
        if(s!=null && s.Supported) FillDebounce(s.Debounce[profile.SelectedIndex]);
    }
    void LoadTuning(Orcus.State s,int scope,bool full) {
        var v=s.Values;
        if(full || scope==7 || scope==9) LoadWired(s);
        if(full || scope==9)linkSof.SetCheckedSilent(false);
        if(scope==4 || scope==9 || full) {
            rate.SelectedIndex=v.Id==255?40:v.Id;
            if(v.U>0 && v.Fast>0 && v.Slow>=v.Fast) {
                unit.Value=v.U; slow.Value=v.Slow; fast.Value=v.Fast;
            }
        }
        if(scope==5 || full) {
            lock8.SetCheckedSilent(v.Lock8);lockOn.SetCheckedSilent(v.Lock);tracking.SetCheckedSilent(v.Tracking);
            direct.SetCheckedSilent(v.Direct);abs.SetCheckedSilent(v.Abs);lead.Value=v.Lead;
        }
        if(scope==6 || full) LoadDebounce(s);
        if(full || scope==8) LoadFine(s);
        if(full && s.Zero && s.Mode!=1 && s.Mode!=7) chosen=s.Mode;
        Estimate();
    }
    UiDraft CaptureDraft() {
        var d=new UiDraft{Chosen=chosen,Rate=rate.SelectedIndex,Unit=(int)unit.Value,Slow=(int)slow.Value,
            Fast=(int)fast.Value,LinkSof=linkSof.Checked,Lock=lockOn.Checked,Lock8=lock8.Checked,
            Lead=(int)lead.Value,Tracking=tracking.Checked,Direct=direct.Checked,Abs=abs.Checked,
            Profile=profile.SelectedIndex,UsbEnable=usbEnable.Checked,UsbLead=(int)usbLead.Value,
            Dz=(int)dz.Value,Sm=(int)sm.Value,DownB=downB.Checked};
        for(int i=0;i<4;i++)d.Db[i]=(int)db[i].Value;
        return d;
    }
    void RestoreDraft(UiDraft d) {
        rate.SelectedIndex=d.Rate;
        linkSof.SetCheckedSilent(d.LinkSof);
        unit.Value=d.Unit;slow.Value=d.Slow;fast.Value=d.Fast;
        lockOn.SetCheckedSilent(d.Lock);lock8.SetCheckedSilent(d.Lock8);
        tracking.SetCheckedSilent(d.Tracking);direct.SetCheckedSilent(d.Direct);
        abs.SetCheckedSilent(d.Abs);lead.Value=d.Lead;
        profile.SelectedIndex=d.Profile;
        for(int i=0;i<4;i++)db[i].Value=d.Db[i];
        usbEnable.SetCheckedSilent(d.UsbEnable);usbLead.Value=d.UsbLead;
        dz.Value=d.Dz;sm.Value=d.Sm;downB.SetCheckedSilent(d.DownB);
        chosen=d.Chosen;
        Estimate();
        SelectMode();
    }
    void DisplayTuning() {
        var s=device;
        for(int i=4;i<7;i++) pages[i].Enabled=!busy;
        bool ok=s!=null && s.Supported;
        lock8.Enabled=ok && s.Beta4 && s.Zero;
        for(int i=0;i<writes.Length;i++) {
            var b=writes[i];
            b.Enabled=!busy && !stale && ok && (i==4 || s.Zero);
            bool accent=b.Enabled && (i==1 || i>=3);
            b.BackColor=accent?T.Accent:T.Card2;
            b.FlatAppearance.BorderColor=accent?T.Accent:T.Border;
        }
        actual.Text=wireState.Text=dbState.Text="等待兼容设备";
        if(!ok) return;
        var v=s.Values;
        string saved=v.MatchesRecord(s.Record) && (!s.Zero || s.SameFeel(s.Record))?"高级设置与板载一致":"高级设置与板载不同或未保存";
        actual.Text="设备    "+s.Timing+"     ·     "+(s.Pending?"等待应用或回读不符":"已生效")+"\n"+saved;
        wireState.Text="设置    LOCK  "+s.Phase+(v.Lock8?"  含 8K":"")+"     /     静止跟踪  "+(v.Tracking?"开":"关")+"     /     "+s.Motion+"     /     ABS  "+s.Link+"\n"+saved;
        dbState.Text="";
        for(int i=0;i<3;i++) {
            var a=s.Debounce[i];
            dbState.Text+=string.Format("配置档 {0}        {1}   /   {2}   /   {3}   /   {4}   ms{5}",i+1,a[1],a[2],a[3],a[4],i<2?"\n":"");
        }
    }
    void ApplyPage(bool timing,bool saveAll) {
        if(stale) return;
        var v=new Orcus.Settings{Id=(byte)(rate.SelectedIndex==40?255:rate.SelectedIndex),
            U=(byte)unit.Value, Slow=(byte)slow.Value,Fast=(byte)fast.Value,
            Lock8=lock8.Checked, Lock=lockOn.Checked, Lead=(int)lead.Value, Tracking=tracking.Checked, Direct=direct.Checked, Abs=abs.Checked};
        if(timing && (v.Id==38 || v.Id==39) && !device.Beta5) { MessageBox.Show("帧率跟随需要 β5 鼠标固件。");return; }
        if(timing && v.Id==255 && v.Slow<v.Fast) { MessageBox.Show("Slow 不能小于 Fast。");return; }
        if(!timing && v.Lock8 && (v.Lead<16 || v.Lead>54)) { MessageBox.Show("8K LOCK 提前量须为 16–54 μs。"); return; }
        bool confirm=!timing && v.Abs && !device.Values.Abs;
        if(confirm && MessageBox.Show("请确认 Crystal 8K 已刷配套 SUPER 固件。鼠标单独重启可能造成一次光标跳动。继续启用 ABS？","确认接收器",MessageBoxButtons.YesNo,MessageBoxIcon.Warning,MessageBoxDefaultButton.Button2)!=DialogResult.Yes)return;
        if(saveAll && MessageBox.Show("应用本页设置并将设备当前全部高级设置写入板载？其他页面未应用的编辑不会写入。","确认保存",MessageBoxButtons.OKCancel)!=DialogResult.OK)return;
        if(timing && linkSof.Checked && (v.Id==38 || v.Id==39)) {
            Request(-1,saveAll,false,o=>o.FollowWired(v,saveAll),9);
            return;
        }
        Request(-1,saveAll,false,o=>o.Change(v,timing,saveAll,confirm),timing?4:5);
    }
    void SaveDebounce() {
        if(stale) return;
        byte n=(byte)(profile.SelectedIndex+1);
        byte[] values=Array.ConvertAll(db,x=>(byte)x.Value);
        if(MessageBox.Show("将 "+string.Join(" / ",values)+" ms 写入并保存到配置档 "+n+"？","确认消抖参数",MessageBoxButtons.OKCancel)==DialogResult.OK)
            Request(-1,false,false,o=>o.SetDebounce(n,values),6);
    }
}
}
