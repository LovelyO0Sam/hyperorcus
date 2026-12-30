// ORCUS Control Studio V2: verified native profile settings, no automatic HID access.
using System;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using System.Windows.Forms;
using ViperConfig4;
using T=ViperConfig4.UiTheme;
namespace OrcusConfig {
sealed partial class MainForm {
    Orcus.NativeSnapshot native;
    bool nativeStale=true;
    DarkComboBox pollPick,lodPick,stagePick,sleepPick;
    NumericUpDown[] dpiX=new NumericUpDown[5],dpiY=new NumericUpDown[5];
    NumericUpDown anglePick;
    ToggleSwitch[] nFlags=new ToggleSwitch[5];
    Label nativeHead,nativeReadout,nativeFlagNote,nativeDpiNote;
    Button nRefresh,nRefresh2,nDraft,nRate,nLod,nStage,nDpi,nAngle,nSleep,nReset;
    Button[] nFlagWrites=new Button[5];
    string[] flagTitles={"直线修正","原厂 Motion Sync","波纹修正","高性能模式","DPI X/Y 独立"};
    string[] flagHints={"改变原厂角度辅助","原厂运动同步（不是 SensorLock）","传感器原生纹波控制（不是全部平滑）","原生 Hyper 模式；可能增加功耗","开启后才允许 X 与 Y 不同"};
    DarkComboBox NativeCombo(Control p,int x,int y,int w,object[] items){
        var c=Place(p,new Picker{Font=new Font("Microsoft YaHei UI",10),IntegralHeight=false},x,y,w,32);
        c.Items.AddRange(items);c.SelectedIndex=-1;return c;
    }
    NumericUpDown NativeNumber(Control p,int x,int y,int w,int low,int high,int value){
        return Place(p,new NumericUpDown{Minimum=low,Maximum=high,Value=value,BackColor=T.Input,ForeColor=T.Text,BorderStyle=BorderStyle.FixedSingle,
            TextAlign=HorizontalAlignment.Center,Font=new Font("Consolas",10,FontStyle.Bold)},x,y,w,31);
    }
    void BuildNative(){
        var header=Card(12,"原厂配置接口","ORCUS H20 8K  ·  只写当前活动配置档",18,15,866,95);
        nativeHead=TextAt(header,"未读取",20,41,412,35,T.Cyan,11,true);
        nRefresh=Btn(header,"读取原厂配置",475,43,158,()=>ReadNativeUi(),true);
        nDraft=Btn(header,"放弃编辑",650,43,190,()=>LoadNativeUi());
        var p=Card(12,"回报率与 LOD","原厂命令应用后自动安排保存；仅更改所点项目",18,122,866,142);
        TextAt(p,"回报率（标称）",22,45,183,28,T.Text,10,true);
        pollPick=NativeCombo(p,236,46,230,new object[]{"500 Hz（仅有线）","1000 Hz","2000 Hz","4000 Hz","8000 Hz"});
        nRate=Btn(p,"写入并回读",650,43,190,()=>{if(pollPick.SelectedIndex>=0)WriteNative("rate",Orcus.NativeRates[pollPick.SelectedIndex]);});
        TextAt(p,"LOD 原厂档位",22,96,183,28,T.Text,10,true);
        lodPick=NativeCombo(p,236,97,230,new object[]{"0.7 mm","1.0 mm","1.3 mm","1.5 mm","1.7 mm"});
        nLod=Btn(p,"写入并回读",650,94,190,()=>{if(lodPick.SelectedIndex>=0)WriteNative("lod",Orcus.NativeLodCodes[lodPick.SelectedIndex]);});
        var d=Card(12,"DPI 档位","保留当前档数和颜色；50–50000 是配置值，不是实际移动计数",18,276,866,214);
        TextAt(d,"档位",22,49,64,29,T.Muted);TextAt(d,"X",22,91,52,30,T.Text,10,true);TextAt(d,"Y",22,128,52,30,T.Text,10,true);
        for(int i=0;i<5;i++){
            int x0=86+150*i;
            TextAt(d,(i+1).ToString(),x0,50,132,29,T.Accent,10,true);
            dpiX[i]=NativeNumber(d,x0,91,132,1,50000,800);
            dpiY[i]=NativeNumber(d,x0,129,132,1,50000,800);
        }
        stagePick=NativeCombo(d,22,169,120,new object[]{"档位 1","档位 2","档位 3","档位 4","档位 5"});
        nStage=Btn(d,"切换活动档",155,167,150,()=>{if(stagePick.SelectedIndex>=0)WriteNative("stage",stagePick.SelectedIndex+1);});
        nativeDpiNote=TextAt(d,"",318,166,308,38,T.Muted,9);
        nDpi=Btn(d,"保存 DPI 数值",650,166,190,WriteDpi,true);
        var opts=Card(13,"原厂性能选项","每项独立写入并回读，和 ZERO 高级设置不同",18,15,866,324);
        nRefresh2=Btn(opts,"读取设备",684,43,158,()=>ReadNativeUi());
        nativeFlagNote=TextAt(opts,"等待读取",22,43,638,34,T.Cyan,10,true);
        for(int i=0;i<nFlags.Length;i++){
            int n=i,y=83+i*45;
            TextAt(opts,flagTitles[i],22,y,190,32,T.Text,10,true);
            TextAt(opts,flagHints[i],216,y,360,32,T.Muted,9);
            nFlags[i]=Place(opts,new ToggleSwitch(),591,y+6,44,22);
            nFlagWrites[i]=Btn(opts,"写入并回读",684,y,158,()=>WriteNative("f"+n,nFlags[n].Checked?1:0));
        }
        var other=Card(13,"原厂角度、休眠与恢复","仅在原厂支持时使用",18,350,866,140);
        TextAt(other,"角度 (°)",20,48,89,30,T.Text,10,true);
        anglePick=NativeNumber(other,113,48,88,-30,30,0);
        nAngle=Btn(other,"写入角度",216,46,128,()=>WriteNative("angle",(int)anglePick.Value));
        TextAt(other,"休眠",369,48,64,30,T.Text,10,true);
        sleepPick=NativeCombo(other,439,48,125,new object[]{"1 分钟","5 分钟","10 分钟","15 分钟","20 分钟","25 分钟"});
        nSleep=Btn(other,"写入休眠",579,46,128,()=>{if(sleepPick.SelectedIndex>=0)WriteNative("sleep",SleepValues[sleepPick.SelectedIndex]);});
        nReset=Btn(other,"恢复原厂档位…",22,93,210,()=>WriteNative("reset",0));
        nativeReadout=TextAt(other,"恢复档位会恢复该原厂档的全部设置，需明确确认；不会刷固件。",250,91,590,37,T.Warn,9);
        LoadNativeUi();
    }
    static readonly int[] SleepValues={60,300,600,900,1200,1500};
    void LoadNativeUi(){
        if(pollPick==null || pollPick.IsDisposed)return;
        var s=native;
        if(s!=null){
            pollPick.SelectedIndex=Array.IndexOf(Orcus.NativeRates,s.Poll);
            lodPick.SelectedIndex=s.Sensor==4?Array.IndexOf(Orcus.NativeLodCodes,(byte)s.Lod):-1;
            stagePick.Items.Clear();
            for(int i=0;i<s.X.Length;i++){
                stagePick.Items.Add("档位 "+(i+1));
                dpiX[i].Value=s.X[i];dpiY[i].Value=s.Y[i];
            }
            stagePick.SelectedIndex=s.Stage-1;
            for(int i=0;i<nFlags.Length;i++)nFlags[i].SetCheckedSilent(s.Flags[i]);
            anglePick.Value=Math.Min(30,Math.Max(-30,s.Angle));
            sleepPick.SelectedIndex=Array.IndexOf(SleepValues,s.Sleep);
        }else{
            pollPick.SelectedIndex=lodPick.SelectedIndex=-1;
        }
        RenderNative();
    }
    void RenderNative(){
        if(nRefresh==null || nRefresh.IsDisposed)return;
        bool ok=native!=null&&!nativeStale&&!busy;
        nRefresh.Enabled=nRefresh2.Enabled=!busy;
        nDraft.Enabled=ok;
        nRate.Enabled=pollPick.Enabled=ok;
        nLod.Enabled=lodPick.Enabled=ok&&native.Sensor==4;
        nStage.Enabled=stagePick.Enabled=nDpi.Enabled=ok;
        nDpi.BackColor=ok?T.Accent:T.Card2;nDpi.FlatAppearance.BorderColor=ok?T.Accent:T.Border;
        nAngle.Enabled=anglePick.Enabled=ok&&native.Angle>=-30&&native.Angle<=30;
        nSleep.Enabled=sleepPick.Enabled=ok&&Array.IndexOf(SleepValues,native.Sleep)>=0;
        nReset.Enabled=ok;
        for(int i=0;i<5;i++){
            bool active=ok&&i<native.X.Length;
            dpiX[i].Enabled=dpiY[i].Enabled=active;
            nFlags[i].Enabled=nFlagWrites[i].Enabled=ok;
        }
        string text=native==null?"未读取：先按「读取原厂配置」":
            "当前配置档 "+native.Profile+" / "+native.Poll+" Hz / DPI 档 "+native.Stage+(nativeStale?"（需重新读取）":"（已验证读数）");
        nativeHead.Text=nativeFlagNote.Text=text;
        if(ok && (device==null || stale)){fw.Text="原厂接口已读";kpi.Text="高级设置待重读";}
        nativeDpiNote.Text=native==null?"读取后才能修改":native.Flags[4]?"XY 独立已启用":"XY 独立未启用，X/Y须一致";
        if(native!=null&&!nativeStale&&native.Sensor!=4)nativeHead.Text="当前档 "+native.Profile+" / LOD 未验证，已禁用";
    }
    async void ConnectAll(){
        if(busy)return;
        busy=true;nativeStale=true;stale=true;Render();footer.Text="正在读取原厂和ZERO高级接口，请勿拔线…";
        string note;
        Orcus.State z=null;Orcus.NativeSnapshot n=null;
        string nativeError=null,zeroError=null;
        try{
            await Task.Run(()=>{
                using(var o=new Orcus()){
                    try{n=o.ReadNative();}catch(Exception e){nativeError=e.Message;}
                    try{z=o.Run();}catch(Exception e){zeroError=e.Message;}
                }
            });
            if(n!=null){native=n;nativeStale=false;}
            if(z!=null){device=z;stale=false;LoadTuning(device,-1,true);}
            note=(n!=null?"原厂配置已读取。 ":"原厂配置未读取："+nativeError+" ")+(z!=null?"高级配置已读取。":"高级配置不可用："+zeroError);
        }catch(Exception ex){note=ex.Message;}
        busy=false;LoadNativeUi();Render();footer.Text=note;
    }
    async void ReadNativeUi(){
        if(busy)return;
        busy=true;Render();footer.Text="正在读取原厂配置，不写入设备…";
        try{
            native=await Task.Run(()=>{using(var o=new Orcus())return o.ReadNative();});
            nativeStale=false;
            if(device!=null)stale=true;
            footer.Text="原厂配置读取成功。更改输入框仅为草稿，写入需另行确认。";
        }catch(Exception e){nativeStale=true;footer.Text=e.Message;}
        string note=footer.Text;busy=false;LoadNativeUi();Render();footer.Text=note;
    }
    void WriteDpi(){
        if(native==null || nativeStale || busy)return;
        int n=native.X.Length;int[] x=new int[n],y=new int[n];
        for(int i=0;i<n;i++){x[i]=(int)dpiX[i].Value;y[i]=(int)dpiY[i].Value;}
        WriteNative("dpi",0,x,y);
    }
    async void WriteNative(string field,int value,int[] x=null,int[] y=null){
        if(busy || nativeStale || native==null)return;
        string title=field=="reset"?"恢复当前原厂配置档":
            field=="dpi"?"保存各 DPI 档位数值（不改变档数）":field=="rate"?"标称回报率 "+value+" Hz":
            field=="lod"?"原厂 LOD "+lodPick.Text:field=="stage"?"活动 DPI 档 "+value:
            field=="angle"?"角度 "+value+"°":field=="sleep"?"休眠 "+value+" 秒":
            flagTitles[field[1]-'0']+(value==1?" 开":" 关");
        string msg=field=="reset"?"恢复原厂配置档 "+native.Profile+"？原厂会重置该档全部设置，包括按钮映射、DPI、LOD、回报率及其他选项；不能只撤销其中一项。不会刷固件。":
            "确认将「"+title+"」写入当前配置档 "+native.Profile+"？原厂命令自动安排保存，不是临时会话设置。";
        if(field=="dpi")msg+="\n"+String.Join("，",Enumerable.Range(0,x.Length).Select(i=>x[i]+"/"+y[i]));
        if(MessageBox.Show(msg,"确认原厂写入",MessageBoxButtons.YesNo,MessageBoxIcon.Warning,MessageBoxDefaultButton.Button2)!=DialogResult.Yes)return;
        var before=native;busy=true;Render();footer.Text="重新核对当前配置后写入，勿拔线…";
        string note;
        try{
            native=await Task.Run(()=>{using(var o=new Orcus())return o.NativeChange(before,field,value,x,y);});
            nativeStale=false;
            // A factory setting may rerun sensor recipes. Old ZERO readback becomes stale.
            if(device!=null)stale=true;
            note=field=="reset"?"原厂重置回复成功并重新读取；实际默认值见当前界面。请重新读取高级配置。":
                "指定原厂设置回读一致；原厂安排保存（断电留存仍待验证）。请重新读取高级设置。";
        }catch(Exception e){nativeStale=true;if(device!=null)stale=true;note=e.Message;}
        busy=false;LoadNativeUi();Render();footer.Text=note;
    }
}
}
