using System;
using System.IO;
using System.Linq;
using System.Drawing;
using System.Drawing.Imaging;
using System.Collections.Generic;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace OrcusFactory140 {
internal sealed class FactoryForm:Form {
    static readonly Color Bg=Color.FromArgb(28,29,31),Card=Color.FromArgb(42,43,46),Ink=Color.FromArgb(237,239,242),
        Muted=Color.FromArgb(179,183,188),Accent=Color.FromArgb(239,204,104),Input=Color.FromArgb(54,56,60);
    readonly Func<IWire> connect;
    FactoryState state;
    bool busy,loading,fontResourcesDisposed;
    OperationGate active;
    Panel viewport,canvas;
    readonly Dictionary<string,Font> ownedFonts=new Dictionary<string,Font>();
    Label identity,dpiNote,profileNote,batteryStatus;
    Button batteryRead;
    string batteryText="未读取 · 缓存值非实时";
    TextBox status;
    Button refresh,profileWrite,rateWrite,lodWrite,stageWrite,dpiWrite,angleWrite,sleepWrite,speedWrite;
    ComboBox profile,rate,lod,stage,sleep;
    NumericUpDown angle;
    readonly NumericUpDown[] x=new NumericUpDown[5],y=new NumericUpDown[5];
    readonly Label[] rowLabels=new Label[5];
    readonly CheckBox[] flags=new CheckBox[6];
    readonly Button[] flagApply=new Button[6];
    CheckBox fastA,fastB;
    readonly List<Button> apply=new List<Button>();
    internal FactoryForm(Func<IWire> factory=null) {
        connect=factory??(()=>new WiredFactoryTransport());
        Text="ORCUS Control · 有线原厂设置";
        SuspendLayout();AutoScaleMode=AutoScaleMode.Dpi;AutoScaleDimensions=new SizeF(96F,96F);
        ClientSize=new Size(780,585);MinimumSize=new Size(400,320);
        FormBorderStyle=FormBorderStyle.Sizable;MaximizeBox=true;StartPosition=FormStartPosition.CenterScreen;
        BackColor=Bg;ForeColor=Ink;Font=OwnFont("Microsoft YaHei UI",9,false);
        viewport=new Panel{Dock=DockStyle.Fill,AutoScroll=true,BackColor=Bg};
        canvas=new Panel{Location=Point.Empty,Size=new Size(780,585),BackColor=Bg};
        viewport.Controls.Add(canvas);Controls.Add(viewport);viewport.AutoScrollMinSize=canvas.Size;
        canvas.SizeChanged+=(sender,e)=>viewport.AutoScrollMinSize=canvas.Size;
        Build();ResumeLayout(true);Render();
        FormClosing+=HandleClosing;
        Shown+=(sender,e)=>{
          if(StartPosition==FormStartPosition.Manual)return;
          var available=Screen.FromControl(this).WorkingArea;
          Size=new Size(Math.Min(Width,available.Width),Math.Min(Height,available.Height));
          Location=new Point(available.Left+(available.Width-Width)/2,available.Top+(available.Height-Height)/2);
        };
    }
    Font OwnFont(string family,int size,bool bold) {
        string key=family+"|"+size+"|"+bold;Font f;
        if(!ownedFonts.TryGetValue(key,out f)){f=new Font(family,size,bold?FontStyle.Bold:FontStyle.Regular);ownedFonts.Add(key,f);}
        return f;
    }
    void HandleClosing(object sender,FormClosingEventArgs e){
        if(!busy)return;
        if(e.CloseReason==CloseReason.UserClosing||e.CloseReason==CloseReason.None){
            e.Cancel=true;status.Text="本次读取或写入尚未返回，请等待完成。设备或系统退出时不会自动重试。";return;
        }
        if(active!=null)active.Cancel();
    }
    protected override void Dispose(bool disposing){
        if(disposing&&active!=null)active.Cancel();
        base.Dispose(disposing);
        if(disposing&&!fontResourcesDisposed){fontResourcesDisposed=true;foreach(var f in ownedFonts.Values)f.Dispose();ownedFonts.Clear();}
    }
    Label TextAt(Control box,string text,int l,int t,int w,int h,Color? c=null,int size=9,bool bold=false){
        var a=new Label{Text=text,Location=new Point(l,t),Size=new Size(w,h),ForeColor=c??Ink,AutoEllipsis=true,Font=OwnFont("Microsoft YaHei UI",size,bold)};
        box.Controls.Add(a);return a;
    }
    Panel Group(string title,int l,int t,int w,int h) {
        var p=new Panel{Location=new Point(l,t),Size=new Size(w,h),BackColor=Card};
        canvas.Controls.Add(p);TextAt(p,title,10,8,w-20,22,Accent,10,true);return p;
    }
    ComboBox Choose(Control box,int l,int t,int w,params object[] values){
        var c=new ComboBox{Location=new Point(l,t),Width=w,DropDownStyle=ComboBoxStyle.DropDownList,BackColor=Input,ForeColor=Ink,FlatStyle=FlatStyle.Flat};
        c.Items.AddRange(values);box.Controls.Add(c);c.SelectedIndex=-1;c.SelectedIndexChanged+=(s,e)=>Render();return c;
    }
    NumericUpDown Number(Control box,int l,int t,int w,int min,int max,int v){
        var n=new NumericUpDown{Location=new Point(l,t),Width=w,Minimum=min,Maximum=max,Value=v,BackColor=Input,ForeColor=Ink,
            BorderStyle=BorderStyle.FixedSingle,TextAlign=HorizontalAlignment.Center,Font=OwnFont("Consolas",10,false)};
        box.Controls.Add(n);return n;
    }
    CheckBox Tick(Control box,string label,int l,int t,int w){
        var a=new CheckBox{Text=label,Location=new Point(l,t),Size=new Size(w,24),ForeColor=Ink,BackColor=Card};
        box.Controls.Add(a);return a;
    }
    Button Btn(Control box,string title,int l,int t,int w,Action act,bool writer=true){
        var b=new Button{Text=title,Location=new Point(l,t),Size=new Size(w,27),FlatStyle=FlatStyle.Flat,
            BackColor=Input,ForeColor=Ink};b.FlatAppearance.BorderColor=Color.FromArgb(81,83,88);
        b.Click+=(s,e)=>act();box.Controls.Add(b);if(writer)apply.Add(b);return b;
    }
    void Build() {
        TextAt(canvas,"ORCUS CONTROL",14,10,305,29,Accent,16,true);
        TextAt(canvas,"有线 · 原厂设置 / W112 · W118 · W127 · W131 · W134",15,42,580,21,Muted,9);
        identity=TextAt(canvas,"尚未读取 · USB 有线",365,14,237,24,Muted,10,true);
        refresh=Btn(canvas,"读取设备（只读）",620,12,148,()=>ReadDevice(),false);
        refresh.BackColor=Accent;refresh.ForeColor=Bg;refresh.FlatAppearance.BorderColor=Accent;
        var p=Group("配置档 / 性能",12,68,372,151);
        TextAt(p,"配置档",10,38,110,23);profile=Choose(p,128,32,142,"1","2","3");
        profileWrite=Btn(p,"应用",282,31,80,()=>{if(profile.SelectedIndex>=0)Change("profile",profile.SelectedIndex+1,"切换配置档 "+(profile.SelectedIndex+1));});
        TextAt(p,"回报率 (Hz)",10,70,110,23);rate=Choose(p,128,64,142,"500","1000","2000","4000","8000");
        rateWrite=Btn(p,"应用",282,63,80,()=>{if(rate.SelectedIndex>=0)Change("rate",FactoryWire.Rates[rate.SelectedIndex],"设置 "+FactoryWire.Rates[rate.SelectedIndex]+" Hz");});
        TextAt(p,"LOD 原厂档",10,102,113,23);lod=Choose(p,128,96,142,"0.7 mm","1.0 mm","1.3 mm","1.5 mm","1.7 mm");
        lodWrite=Btn(p,"应用",282,95,80,()=>{if(lod.SelectedIndex>=0)Change("lod",FactoryWire.Lods[lod.SelectedIndex],"LOD "+lod.Text);});
        profileNote=TextAt(p,"先读取当前配置，再应用所选参数。",10,127,352,19,Muted,8);
        var d=Group("DPI 档位",12,227,372,248);
        TextAt(d,"档",10,34,42,19,Muted,9);TextAt(d,"X",64,34,126,19,Muted,9);TextAt(d,"Y",200,34,126,19,Muted,9);
        for(int i=0;i<5;i++){
            int row=i,top=55+i*27;
            rowLabels[i]=TextAt(d,(i+1).ToString(),10,top+3,48,23,Ink,9,true);
            x[i]=Number(d,64,top,126,1,50000,800);y[i]=Number(d,200,top,126,1,50000,800);
            x[i].ValueChanged+=(s,e)=>{if(!loading&&state!=null&&!state.Flags[4]&&row<state.X.Length)y[row].Value=x[row].Value;Render();};
            y[i].ValueChanged+=(s,e)=>Render();
        }
        stage=Choose(d,10,192,92);stageWrite=Btn(d,"切换档位",111,191,94,()=>{if(stage.SelectedIndex>=0)Change("stage",stage.SelectedIndex+1,"活动 DPI 档位 "+(stage.SelectedIndex+1));});
        dpiWrite=Btn(d,"应用 DPI 数值",214,191,148,()=>{if(state!=null)Change("dpi",0,"修改现有 DPI 档位数值（保持档数）",
                     x.Take(state.X.Length).Select(n=>(int)n.Value).ToArray(),y.Take(state.X.Length).Select(n=>(int)n.Value).ToArray());});
        dpiNote=TextAt(d,"DPI 为配置值，不是物理 CPI。",10,225,350,19,Muted,8);
        var f=Group("传感器选项",396,68,372,221);
        string[] titles={"直线修正 (Angle Snap)","Motion Sync（非 SensorLock）","Ripple 控制（非 0 平滑保证）","Hyper 模式","独立 X / Y DPI","Tracking 原厂模式"};
        for(int i=0;i<6;i++){
            int k=i,t=35+29*i;flags[i]=Tick(f,titles[i],10,t,259);
            flagApply[i]=Btn(f,"应用",282,t-1,80,()=>Change("f"+k,flags[k].Checked?1:0,titles[k]+(flags[k].Checked?" 开":" 关")));
        }
        var o=Group("角度 / 睡眠 / 快触",396,297,372,178);
        TextAt(o,"角度 (°)",10,38,110,23);angle=Number(o,128,33,142,-30,30,0);
        angleWrite=Btn(o,"应用",282,31,80,()=>Change("angle",(int)angle.Value,"原厂角度 "+angle.Value+"°"));
        TextAt(o,"睡眠时间",10,74,110,23);sleep=Choose(o,128,68,142,"1 分钟","5 分钟","10 分钟","15 分钟","20 分钟","25 分钟");
        sleepWrite=Btn(o,"应用",282,67,80,()=>{if(sleep.SelectedIndex>=0)Change("sleep",FactoryWire.Sleeps[sleep.SelectedIndex],"睡眠 "+sleep.Text);});
        fastA=Tick(o,"Rapid 1",10,105,116);fastB=Tick(o,"Rapid 2",128,105,142);
        speedWrite=Btn(o,"应用快触",282,104,80,()=>Change("speed",(fastA.Checked?1:0)|(fastB.Checked?2:0),"原厂快触 1/2"));
        TextAt(o,"选项为原厂配置读回值，非延迟实测。",10,146,350,22,Muted,8);
        var batteryCard=new Panel{Location=new Point(12,483),Size=new Size(756,38),BackColor=Card};
        canvas.Controls.Add(batteryCard);
        TextAt(batteryCard,"缓存电量",10,10,120,22,Accent,10,true);
        batteryStatus=TextAt(batteryCard,batteryText,132,10,436,24,Muted,9);
        batteryRead=Btn(batteryCard,"读取电量（只读）",588,5,158,async()=>await ReadBatteryAsync(),false);
        status=new TextBox{Location=new Point(12,529),Size=new Size(756,48),Multiline=true,ReadOnly=true,ScrollBars=ScrollBars.Vertical,
            BackColor=Card,ForeColor=Ink,BorderStyle=BorderStyle.FixedSingle,Text="关闭其他鼠标面板，接入唯一 ORCUS 有线鼠标，再读取设备。",TabStop=false};
        canvas.Controls.Add(status);
    }
    void LoadState(){
        if(state==null){
            loading=true;profile.SelectedIndex=rate.SelectedIndex=lod.SelectedIndex=stage.SelectedIndex=sleep.SelectedIndex=-1;
            foreach(var a in flags)a.Checked=false;fastA.Checked=fastB.Checked=false;angle.Value=0;
            loading=false;Render();return;
        }
        loading=true;
        profile.SelectedIndex=state.Profile-1;rate.SelectedIndex=Array.IndexOf(FactoryWire.Rates,state.Rate);
        lod.SelectedIndex=state.Sensor==4?Array.IndexOf(FactoryWire.Lods,(byte)state.Lod):-1;
        stage.Items.Clear();
        for(int i=0;i<state.X.Length;i++){stage.Items.Add("档 "+(i+1));x[i].Value=state.X[i];y[i].Value=state.Y[i];}
        stage.SelectedIndex=state.Stage-1;
        for(int i=0;i<6;i++)flags[i].Checked=state.Flags[i];
        angle.Value=Math.Max(-30,Math.Min(30,state.Angle));sleep.SelectedIndex=Array.IndexOf(FactoryWire.Sleeps,state.Sleep);
        fastA.Checked=state.Speed>=0&&(state.Speed&1)!=0;fastB.Checked=state.Speed>=0&&(state.Speed&2)!=0;
        loading=false;Render();
    }
    void Render(){
        if(loading||refresh==null||dpiWrite==null||speedWrite==null)return;
        bool ok=state!=null&&!busy&&FactoryWire.Known(state.Schema);
        refresh.Enabled=!busy;
        if(batteryRead!=null){batteryRead.Enabled=ok;batteryStatus.Text=batteryText;}
        foreach(var b in apply){b.Enabled=ok;b.ForeColor=ok?Ink:Muted;}
        profile.Enabled=ok;profileWrite.Enabled=ok&&profile.SelectedIndex>=0;
        rate.Enabled=ok;rateWrite.Enabled=ok&&rate.SelectedIndex>=0;
        lod.Enabled=ok&&state.Sensor==4;lodWrite.Enabled=lod.Enabled&&lod.SelectedIndex>=0;
        stage.Enabled=ok;stageWrite.Enabled=ok&&stage.SelectedIndex>=0;
        for(int i=0;i<5;i++){bool visible=state!=null&&i<state.X.Length;bool present=ok&&visible;x[i].Visible=y[i].Visible=rowLabels[i].Visible=visible;x[i].Enabled=present;y[i].Enabled=present&&state.Flags[4];}
        bool valid=ok;
        if(ok)for(int j=0;j<state.X.Length;j++)
            valid &= x[j].Value>=50 && y[j].Value>=50 && (state.Flags[4]||x[j].Value==y[j].Value);
        dpiWrite.Enabled=valid;
        for(int i=0;i<6;i++){flags[i].Enabled=flagApply[i].Enabled=ok;}
        angle.Enabled=angleWrite.Enabled=ok&&state.Angle>=-30&&state.Angle<=30;
        sleep.Enabled=sleepWrite.Enabled=ok&&FactoryWire.Sleeps.Contains(state.Sleep)&&sleep.SelectedIndex>=0;
        fastA.Enabled=fastB.Enabled=speedWrite.Enabled=ok&&state.Speed>=0;
        identity.Text=state==null?"尚未读取 · USB 有线":FactoryWire.Version(state.Schema)+" · 有线";
        identity.ForeColor=ok?Accent:Muted;
        profileNote.Text=state==null?"仅显示已验证的原厂预设，未读取前不能写。":
            "实际读取: 档 "+state.Profile+" / "+(state.Rate==0?"未识别回报率":state.Rate+" Hz")+" / LOD "+(state.Sensor==4&&FactoryWire.Lods.Contains((byte)state.Lod)?"已识别":"不可确认");
        dpiNote.Text=ok&&!valid?"请检查各档 DPI（50–50000），未分离时 X/Y 须相同。":state==null?"DPI 为配置值，不是物理 CPI 测量。":(state.Flags[4]?"原厂独立 X/Y 已启用。":"X/Y 未分离，编辑 X 时草稿 Y 同步。");
    }
    string OtherDrafts(string current){
        if(state==null)return "";
        var names=new List<string>();
        Action<string,string,bool> add=(id,name,changed)=>{if(changed&&id!=current)names.Add(name);};
        add("profile","配置档",profile.SelectedIndex+1!=state.Profile);
        add("rate","回报率",rate.SelectedIndex!=Array.IndexOf(FactoryWire.Rates,state.Rate));
        add("lod","LOD",lod.Enabled&&lod.SelectedIndex!=Array.IndexOf(FactoryWire.Lods,(byte)state.Lod));
        add("stage","活动档",stage.SelectedIndex+1!=state.Stage);
        add("dpi","DPI",Enumerable.Range(0,state.X.Length).Any(i=>x[i].Value!=state.X[i]||y[i].Value!=state.Y[i]));
        for(int i=0;i<6;i++)add("f"+i,flags[i].Text,flags[i].Checked!=state.Flags[i]);
        add("angle","角度",angle.Enabled&&angle.Value!=state.Angle);
        add("sleep","睡眠",sleep.Enabled&&sleep.SelectedIndex!=Array.IndexOf(FactoryWire.Sleeps,state.Sleep));
        add("speed","快触",speedWrite.Enabled&&((fastA.Checked?1:0)|(fastB.Checked?2:0))!=state.Speed);
        return string.Join("、",names);
    }
    int deviceEpoch;
    bool Live(OperationGate op){return !IsDisposed&&!Disposing&&Object.ReferenceEquals(active,op);}
    void ClearBattery(){batteryText="未读取 · 缓存值非实时";}
    OperationGate StartOperation(){
        ClearBattery();var op=new OperationGate();active=op;busy=true;return op;
    }
    void Finish(OperationGate op){
        if(!Live(op))return;
        active=null;busy=false;LoadState();
    }
    void InvalidateDevice(){
        ClearBattery();deviceEpoch++;
        if(active!=null)active.Cancel();
        state=null;
        if(!IsDisposed&&!Disposing){
            LoadState();
            status.Text=busy?"设备列表有变化，已取消未开始的步骤。若请求已进入发送阶段，结果需重新读取确认。":"设备列表有变化，原读数已失效。请重新读取有线鼠标。";
        }
    }
    protected override void WndProc(ref Message m){
        if(m.Msg==0x219&&(state!=null||busy)){
            long code=m.WParam.ToInt64();
            if(code==7||code==0x8000||code==0x8001||code==0x8003||code==0x8004)InvalidateDevice();
        }
        base.WndProc(ref m);
    }
    async Task ReadBatteryAsync(){
        if(busy||state==null||!FactoryWire.Known(state.Schema))return;
        var expected=state;int epoch=deviceEpoch;
        var op=StartOperation();batteryText="正在读取缓存电量…";Render();
        try{
            var result=await Task.Run(()=>{op.Check();using(var w=connect())return new FactorySession(w,op:op).ReadBattery(expected);});
            if(!Live(op))return;
            op.Check();
            if(deviceEpoch!=epoch||state!=expected)throw new IOException("设备状态发生变化，请重新读取。");
            batteryText=result.Percent.HasValue
                ?"缓存电量 "+result.Percent.Value+"% · 刷新时机未知（非实时）"
                :"不可用 · "+result.Note;
        }catch(Exception e){
            if(Live(op)){
                state=null;batteryText="不可用 · 请重新读取设备";
                status.Text="电量读取未确认连接；未写入参数。 "+e.Message;
            }
        }finally{
            // A normal manual battery-only read must not discard unsubmitted
            // DPI / rate / other edits. Only unknown device identity clears state.
            if(Live(op)){active=null;busy=false;if(state==null)LoadState();else Render();}
        }
    }
    async void ReadDevice(){
        if(busy)return;
        string dirty=OtherDrafts(null);
        if(dirty!=""&&MessageBox.Show(this,"重新读取会丢弃以下未应用的修改。\n"+dirty+"\n继续读取吗？","重新读取",MessageBoxButtons.OKCancel,MessageBoxIcon.Question,MessageBoxDefaultButton.Button2)!=DialogResult.OK)return;
        if(IsDisposed||Disposing)return;
        int epoch=deviceEpoch;var op=StartOperation();state=null;LoadState();status.Text="正在读取版本及原厂配置；不改变任何参数。";
        try{
            var result=await Task.Run(()=>{op.Check();using(var w=connect())return new FactorySession(w,op:op).Read();});
            if(!Live(op))return;
            op.Check();if(deviceEpoch!=epoch)throw new IOException("读取时设备列表发生变化。");
            state=result;status.Text="读取完成。仅原厂设置可编辑；版本标志非整镜像签名。";
        }catch(Exception e){if(Live(op)){state=null;status.Text="读取失败，未写入参数。 "+e.Message;}}
        finally{Finish(op);}
    }
    async void Change(string field,int value,string description,int[] xx=null,int[] yy=null){
        if(busy||state==null)return;
        var previous=state;int epoch=deviceEpoch;
        if(field=="dpi")description+="\n"+string.Join("    ",xx.Select((v,i)=>(i+1)+" 档 "+v+" × "+yy[i]));
        string dirty=OtherDrafts(field);
        if(dirty!="")description+="\n\n继续会丢弃以下其他草稿。\n"+dirty+"\n确认仅应用所选项";
        if(MessageBox.Show(this,description+"？\n\n当前活动配置档 "+previous.Profile+"。只发送一次原厂设置命令，再完整读回；持久化由原厂负责，不能保证断电结果。","确认一个设置",MessageBoxButtons.OKCancel,MessageBoxIcon.Question,MessageBoxDefaultButton.Button2)!=DialogResult.OK)return;
        if(IsDisposed||Disposing||epoch!=deviceEpoch||state!=previous)return;
        var op=StartOperation();Render();status.Text="正在重新核对设备、原厂设置及版本后应用并读回；不会自动重试。";
        try{
            var result=await Task.Run(()=>{op.Check();using(var w=connect())return new FactorySession(w,op:op).Change(previous,field,value,xx,yy);});
            if(!Live(op))return;
            op.Check();if(deviceEpoch!=epoch)throw new IOException("核对时设备列表发生变化。");
            state=result;status.Text="请求值已读回核对（相同值无需写入）。其他参数显示当前实际值。";
        }catch(Exception e){if(Live(op)){state=null;status.Text=(op.Attempted?"设置已进入发送阶段，结果可能已写入但未确认；勿重试，先重新读取。 ":"设置命令尚未获准发送；未尝试写入。请重新读取设备。 ")+e.Message;}}
        finally{Finish(op);}
    }
    internal static void TestPreview(FactoryState fixture,string path) {
        using(var f=new FactoryForm(()=>{throw new Exception("Preview must not open a device");})){
            if(f.apply.Any(b=>b.Enabled))throw new Exception("Disconnected write control");
            f.state=fixture;f.LoadState();
            if(!f.rateWrite.Enabled||!f.dpiWrite.Enabled||!f.lodWrite.Enabled||f.x[3].Enabled||f.y[0].Enabled)
                throw new Exception("Factory preview gates");
            if(!string.IsNullOrEmpty(path)){
                f.status.Text="离线合成示例 · 不代表连接或实际鼠标设置";
                f.ShowInTaskbar=false;f.Opacity=0;f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-32000,-32000);f.Show();Application.DoEvents();
                using(var b=new Bitmap(f.Width,f.Height)){
                    f.DrawToBitmap(b,new Rectangle(Point.Empty,b.Size));b.Save(path,ImageFormat.Png);
                }
            }
            if(f.OtherDrafts(null)!="")throw new Exception("clean UI marked dirty");
            f.x[0].Value=49;
            if(f.OtherDrafts("dpi")!=""||f.OtherDrafts("rate")!="DPI")throw new Exception("DPI draft warning");
            f.flags[2].Checked=!f.flags[2].Checked;
            if(f.OtherDrafts("dpi")!=f.flags[2].Text||f.OtherDrafts("f2")!="DPI")throw new Exception("flag draft warning");
            f.flags[2].Checked=!f.flags[2].Checked;
            if(f.dpiWrite.Enabled||f.y[0].Value!=49)throw new Exception("Invalid DPI draft");
            f.x[0].Value=50;
            if(!f.dpiWrite.Enabled||f.y[0].Value!=50)throw new Exception("Valid DPI draft");
            f.state.Flags[4]=true;f.Render();f.y[0].Value=1;
            if(f.dpiWrite.Enabled)throw new Exception("Independent Y range");
            f.InvalidateDevice();if(f.deviceEpoch!=1||f.state!=null||f.profile.Enabled||f.apply.Any(b=>b.Enabled))throw new Exception("Stale write control");
        }
    }
}
}


