using System;
using System.Windows.Forms;
using ViperConfig4;
using T = ViperConfig4.UiTheme;
namespace OrcusConfig {
sealed partial class MainForm {
    NumericUpDown dz,sm;
    ToggleSwitch downB;
    Label fineLive,probe,planned;
    Button fineApply,fineSave,fineRead;
    void BuildFine() {
        var p=Card(8,"传感器寄存器","β10   /   输入十进制，预览十六进制",18,15,866,269);
        dz=Number(p,"静止死区   ·   06:6B",22,51,0,32,32,190);
        sm=Number(p,"双平滑   ·   0C:4D + 18:54",237,51,0,144,2,226);
        downB=Switch(p,"CPI 降档 B 位","05:44 的 bit 6。开启沿用 SuperLamzu，关闭恢复原厂该位。",496,52,344);
        downB.SetCheckedSilent(true);
        planned=TextAt(p,"",22,132,820,35,T.Cyan,10,true);
        TextAt(p,"范围为死区 0–32、平滑 0–144。数值含义参考同系列寄存器，实际效果需对比测试。",22,169,818,30,T.Muted);
        Btn(p,"双零",22,211,92,()=>{dz.Value=0;sm.Value=0;});
        Btn(p,"微平滑",128,211,105,()=>sm.Value=2);
        Btn(p,"手感预设",247,211,125,()=>ShowPage(0));
        fineApply=Btn(p,"仅本次应用",492,211,163,()=>ApplyFine(false));
        fineSave=Btn(p,"应用并保存",668,211,177,()=>ApplyFine(true),true);
        dz.ValueChanged+=(s,e)=>PreviewFine();
        sm.ValueChanged+=(s,e)=>PreviewFine();
        downB.CheckedChanged+=(s,e)=>PreviewFine();
        PreviewFine();
        var q=Card(8,"设备回读","帧同步候选地址只读   /   十六进制",18,299,866,191);
        fineLive=TextAt(q,"",22,46,815,35,T.Text,10);
        probe=TextAt(q,"",22,83,813,50,T.Cyan,9);
        fineRead=Btn(q,"读取 SPI",22,137,144,()=>Request(-1,false,true));
        Btn(q,"帧率跟随 ×1",184,137,143,()=>{rate.SelectedIndex=38;ShowPage(4);});
        Btn(q,"帧率跟随 ×2",345,137,143,()=>{rate.SelectedIndex=39;ShowPage(4);});
        TextAt(q,"跟随选项需到 FPS 页应用。",510,137,324,35,T.Muted);
    }
    byte FineCode() { return (byte)(8+(int)dz.Value+(downB.Checked?0:64)); }
    void PreviewFine() {planned.Text="待应用     "+Orcus.FineName(FineCode(),(int)sm.Value);}
    void LoadFine(Orcus.State s) {
        if(s.Mode!=7)return;
        dz.Value=(s.FineCode&63)-8;
        sm.Value=Math.Min(144,(int)s.Smooth);
        downB.SetCheckedSilent((s.FineCode&64)==0);
        PreviewFine();
    }
    void DisplayFine() {
        pages[8].Enabled=!busy;
        bool ok=device!=null && device.Beta5 && device.Supported;
        fineApply.Enabled=fineSave.Enabled=ok && !stale;
        fineRead.Enabled=ok;
        fineSave.FlatAppearance.BorderColor=ok?T.Accent:T.Border;
        fineSave.BackColor=ok?T.Accent:T.Card2;
        fineLive.Text=ok?"当前    "+device.Current+"       /       板载    "+device.Stored:"需要 ZERO β5 或更新鼠标固件，旧版可以继续使用手感预设。";
        var a=ok?device.Sensor:null;
        probe.Text=a==null?"点击读取 SPI，查看芯片 ID、帧同步候选寄存器和当前时序。":
            string.Format("ID  {0:X2}      18:40 / 41 / 43 / 46    {1:X2}  {2:X2}  {3:X2}  {4:X2}      06:57  {5:X2}      00:0F / 10    {6:X2}  {7:X2}\n死区  {8:X2}      双平滑  {9:X2} / {10:X2}      05:44  {11:X2}      U / Slow / Fast    {12:X2} / {13:X2} / {14:X2}",
                a[39],a[34],a[35],a[36],a[37],a[38],a[40],a[41],a[17],a[18],a[19],a[26],a[14],a[15],a[16]);
    }
    void ApplyFine(bool persist) {
        if(stale) return;
        if(persist && MessageBox.Show("保存本页参数和设备当前全部高级设置？降级前请切回普通预设并保存。","板载保存",MessageBoxButtons.OKCancel)!=DialogResult.OK)return;
        byte code=FineCode(),value=(byte)sm.Value;
        Request(-1,persist,false,o=>o.Run(7,persist,false,code,value),8);
    }
}
}
