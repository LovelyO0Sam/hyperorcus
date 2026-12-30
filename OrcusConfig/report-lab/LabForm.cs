using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Windows.Forms;

namespace ReportLab {
sealed class LabForm : Form {
    readonly bool offline;
    readonly ComboBox devices,rate;
    readonly Button enumerate,start,stop,export,copy;
    readonly Label status,reading,details;
    readonly System.Windows.Forms.Timer timer=new System.Windows.Forms.Timer();
    readonly Stopwatch watch=new Stopwatch();
    Session session;
    Raw.Choice choice;
    IntPtr target=IntPtr.Zero;
    long liveStart,deadline;
    bool registered,failedRemoval,partial;
    int state; // 0 idle, 1 countdown, 2 capture
    string summary;
    static readonly Color Bg=Color.FromArgb(12,18,29),Fg=Color.FromArgb(232,240,250),
        Muted=Color.FromArgb(153,176,200),Accent=Color.FromArgb(39,206,160),Card=Color.FromArgb(25,37,55);
    T Place<T>(T c,int x,int y,int w,int h) where T:Control {
        c.SetBounds(x,y,w,h);Controls.Add(c);return c;
    }
    Label TextAt(string text,int x,int y,int w,int h,float size=10,bool strong=false){
        return Place(new Label{Text=text,ForeColor=strong?Fg:Muted,BackColor=Bg,TextAlign=ContentAlignment.MiddleLeft,
            Font=new Font("Microsoft YaHei UI",size,strong?FontStyle.Bold:FontStyle.Regular),UseMnemonic=false},x,y,w,h);
    }
    Button Action(string caption,int x,int y,int w,Action act,bool primary=false){
        var b=Place(new Button{Text=caption,FlatStyle=FlatStyle.Flat,BackColor=primary?Accent:Card,ForeColor=primary?Bg:Fg,
            Cursor=Cursors.Hand,UseMnemonic=false,Font=new Font("Microsoft YaHei UI",9,FontStyle.Bold)},x,y,w,35);
        b.FlatAppearance.BorderColor=primary?Accent:Color.FromArgb(65,83,104);
        b.Click+=(s,e)=>act();return b;
    }
    ComboBox Combo(int x,int y,int w){
        return Place(new LabPicker{DropDownStyle=ComboBoxStyle.DropDownList,BackColor=Card,ForeColor=Fg,DrawMode=DrawMode.OwnerDrawFixed,
            Font=new Font("Microsoft YaHei UI",9)},x,y,w,33);
    }
    sealed class LabPicker:ComboBox{
        protected override void OnDrawItem(DrawItemEventArgs e){
            string str=e.Index<0?"请选择...":GetItemText(Items[e.Index]);
            using(var brush=new SolidBrush((e.State&DrawItemState.Selected)!=0?Color.FromArgb(30,83,73):Card))e.Graphics.FillRectangle(brush,e.Bounds);
            TextRenderer.DrawText(e.Graphics,str,Font,e.Bounds,Fg,TextFormatFlags.VerticalCenter|TextFormatFlags.EndEllipsis|TextFormatFlags.SingleLine);
        }
        protected override void WndProc(ref Message m){
            base.WndProc(ref m);
            if((m.Msg==0x317 || m.Msg==0x318) && m.WParam!=IntPtr.Zero)
                using(var g=Graphics.FromHdc(m.WParam)){
                    using(var b=new SolidBrush(Card))g.FillRectangle(b,ClientRectangle);
                    using(var p=new Pen(Color.FromArgb(65,83,104)))g.DrawRectangle(p,0,0,Width-1,Height-1);
                    TextRenderer.DrawText(g,SelectedIndex<0?"请选择...":Text,Font,new Rectangle(7,0,Width-32,Height),Fg,
                        TextFormatFlags.VerticalCenter|TextFormatFlags.EndEllipsis|TextFormatFlags.SingleLine);
                    TextRenderer.DrawText(g,"▼",Font,new Rectangle(Width-24,0,24,Height),Muted,TextFormatFlags.VerticalCenter);
                }
        }
    }
    internal LabForm(bool offlineOnly) {
        offline=offlineOnly;Text="ORCUS Report Lab / 前台报告间隔测试";ClientSize=new Size(832,531);
        AutoScaleMode=AutoScaleMode.None;StartPosition=FormStartPosition.CenterScreen;
        FormBorderStyle=FormBorderStyle.FixedSingle;MaximizeBox=false;BackColor=Bg;ForeColor=Fg;KeyPreview=true;
        TextAt("ORCUS  /  REPORT LAB",20,10,795,48,22,true);
        TextAt("前台 5 秒自愿采样  ·  数据默认仅在内存  ·  不改鼠标配置  ·  Esc / 失去焦点立即停止",22,62,784,35);
        enumerate=Action("查找 ORCUS 设备",21,112,162,Scan);
        devices=Combo(195,117,614);devices.SelectedIndexChanged+=(s,e)=>Buttons();
        TextAt("已设回报率（手动填写，仅用来确定长间隔阈值）",22,157,530,29);
        rate=Combo(568,158,241);rate.Items.AddRange(new object[]{"1000 Hz","2000 Hz","4000 Hz","8000 Hz"});rate.SelectedIndex=-1;rate.SelectedIndexChanged+=(sender,ev)=>Buttons();
        start=Action("开始 5 秒",21,205,172,Start,true);
        stop=Action("停止 (Esc)",206,205,172,()=>Finish("手动停止",true));
        status=TextAt("未注册鼠标采样。请先查找、手动选中一个设备。",396,193,414,60,10,true);
        TextAt("结果 / Windows 主机调度后的非零移动事件（不是 USB/曝光真实时间）",22,260,786,32,10,true);
        reading=TextAt("请持续移动鼠标，速度、DPI、USB 端口和负载保持一致。不要停顿、抬鼠、点击或使用其他鼠标。",22,299,786,55,11,true);
        details=TextAt("统计只用于同条件 A/B；位移按所有报告累计，不保存轨迹、键盘或点击记录。\n8K 可能出现系统队列积压/合并。长间隔 ≠ 真正丢包，短间隔 ≠ 设备速度。",22,360,786,92,9);
        export=Action("保存间隔 CSV…",20,460,168,Export);
        copy=Action("复制结果摘要",200,460,168,()=>{if(summary!=null)try{Clipboard.SetText(summary);}catch(Exception ex){MessageBox.Show(ex.Message);}});
        TextAt("仅手动保存；文件可导入 Control Studio。",386,460,422,36);
        timer.Interval=50;timer.Tick+=(s,e)=>Tick();
        Deactivate+=(s,e)=>{if(state!=0)Finish("焦点已离开，采样中止",true);};
        KeyDown+=(s,e)=>{if(e.KeyCode==Keys.Escape && state!=0){Finish("已按 Esc 停止",true);e.Handled=true;e.SuppressKeyPress=true;}};
        FormClosing+=(s,e)=>{if(state!=0)Finish("关闭",true); if(registered)Raw.Unregister();};
        Buttons();
    }
    void Scan(){
        if(offline || state!=0 || failedRemoval)return;
        devices.Items.Clear();
        try{
            var list=Raw.Devices();
            foreach(var d in list)devices.Items.Add(d);
            status.Text=list.Count==0?"没有匹配 ORCUS/Crystal 的鼠标集合。请插上设备重新查找。":"请选择实际用于测试的唯一有线/无线设备。";
            devices.SelectedIndex=-1; // Never auto-select the device.
        }catch(Exception e){status.Text=e.Message;}
        Buttons();
    }
    int Rate(){return new[]{1000,2000,4000,8000}[rate.SelectedIndex];}
    void Buttons(){
        if(enumerate==null || start==null)return;
        bool idle=state==0;
        enumerate.Enabled=idle&&!offline&&!failedRemoval;
        devices.Enabled=rate.Enabled=idle;
        start.Enabled=idle&&!offline&&!failedRemoval&&devices.SelectedItem!=null&&rate.SelectedIndex>=0;
        stop.Enabled=!idle;
        export.Enabled=copy.Enabled=idle&&summary!=null&&session!=null&&session.Count>=2;
    }
    void Start(){
        if(offline || state!=0 || failedRemoval || devices.SelectedItem==null || rate.SelectedIndex<0 || !ContainsFocus)return;
        choice=(Raw.Choice)devices.SelectedItem;
        try{
            var found=Raw.Devices().Find(d=>d.Handle==choice.Handle && d.Identity==choice.Identity);
            if(found==null){status.Text="目标已变化，请重新查找。";devices.Items.Clear();Buttons();return;}
        }catch(Exception e){status.Text=e.Message;return;}
        // 2 seconds for hands to move away from the button, no registration yet.
        target=choice.Handle;session=null;summary=null;partial=false;
        state=1;watch.Restart();timer.Start();
        reading.Text="保持窗口在前台，准备持续平移。2 秒后自动开始。";
        status.Text="准备 2 秒（此时不采集）";Buttons();
    }
    void Tick(){
        if(state==1 && watch.ElapsedMilliseconds>=2000){
            if(!ContainsFocus){Finish("焦点已离开",true);return;}
            // Recheck after countdown because receiver or cable may have changed.
            try{
                if(Raw.Devices().Find(d=>d.Handle==target && d.Identity==choice.Identity)==null){Finish("目标设备已变化",true);return;}
                session=new Session(Rate(),Stopwatch.Frequency);
                if(!Raw.Register(Handle)){Finish("注册失败；没有采样",true);return;}
                registered=true;state=2;
                liveStart=Stopwatch.GetTimestamp();deadline=liveStart+checked(5L*Stopwatch.Frequency);
                status.Text="采样中：持续移动，5 秒自动停止 / Esc 可停。";
            }catch(Exception ex){Finish(ex.Message,true);}
        }else if(state==2 && Stopwatch.GetTimestamp()>=deadline)Finish("完整 5 秒窗口结束",false);
    }
    protected override void WndProc(ref Message m){
        // Stamp once at WM_INPUT dispatch, not at bus/sensor IRQ or GetRawInputData completion.
        if(m.Msg==Raw.WM_INPUT){
            long now=Stopwatch.GetTimestamp();
            try{
                if(state==2 && registered && (m.WParam.ToInt64()&255)==0){
                    if(now>=deadline)Finish("完整 5 秒窗口结束",false);
                    else if(now>=liveStart){
                        if(Raw.Read(m.LParam,target,session,now)==Raw.ReadResult.Error)session.ReadErrors++;
                        if(session.Overflow || session.ClockFault)Finish("样本容量或时钟异常",true);
                    }
                }
            }catch(Exception){if(session!=null)session.ReadErrors++;Finish("采样错误",true);}
            finally{DefWndProc(ref m);}
            return;
        }
        if(m.Msg==Raw.WM_INPUT_DEVICE_CHANGE && state==2){
            // Any device change aborts; don't risk stale handles.
            Finish("设备集合变化；请重新查找",true);devices.Items.Clear();Buttons();
        }
        base.WndProc(ref m);
    }
    void Finish(string why,bool interrupted){
        if(state==0)return;
        state=0;target=IntPtr.Zero;timer.Stop();watch.Stop();partial=interrupted;
        if(registered){
            registered=false;
            try{failedRemoval=!Raw.Unregister();}catch(Exception){failedRemoval=true;}
        }
        status.Text=why+(failedRemoval?"；注销失败，请关闭窗口。":"；采样已关闭。");
        ShowResult();Buttons();
    }
    void ShowResult(){
        if(session==null || session.Count<2){reading.Text="样本不足；没有可输出的间隔。";summary=null;return;}
        var s=session.Analyze();
        if(s.Seconds<=0){reading.Text="时间戳未前进，样本不能计算。";summary=null;return;}
        string quality=partial?"中断/不可与完整窗口直接比较":session.ReadErrors>0?"读取错误/请重试":
            s.Seconds<4.5?"移动覆盖不足/请重试":(s.Hz<session.TargetHz*.5 || s.Hz>session.TargetHz*1.2)?"移动报告率与目标差异较大/检查运动和设置":"完整窗口/非实测总延迟";
        reading.Text=String.Format("均值 {0:N0} Hz   P50 {1:0.#}   P95 {2:0.#}   P99 {3:0.#}   最大 {4:0.#} μs\n长 > 1.5T {5:P2} ({6})   > 2.5T {7}   短 < 0.25T {8:P2}",s.Hz,s.P50,s.P95,s.P99,s.Max,(double)s.Long/s.Intervals,s.Long,s.Gap2,(double)s.Short/s.Intervals);
        details.Text=String.Format("目标 {0} Hz / {1} 个非零报告 / 覆盖 {2:F3}s / {3}\n净位移 X/Y {4}/{5}，累计 |X|/|Y| {6}/{7}；零移动报告 {8}。\nRaw 队列仍有数据的提示 {9}/{1}（任何设备），同 QPC {10}，未合并标志 {11}，绝对坐标跳过 {12}，读取错误 {13}。",
            session.TargetHz,s.Reports,s.Seconds,quality,session.X,session.Y,session.AbsX,session.AbsY,session.Zero,session.QueuedHint,s.SameTick,session.NoCoalesce,session.Absolute,session.ReadErrors);
        summary="ORCUS Report Lab / "+choice.Name+"\n"+reading.Text+"\n"+details.Text+"\n仅 WM_INPUT 派发间隔；长/短间隔不等于 USB 丢包或曝光延迟。";
    }
    void Export(){
        if(state!=0 || summary==null)return;
        using(var dlg=new SaveFileDialog{Title="手动保存相对 QPC 时间戳（不包含设备路径、位移、按键）",
            Filter="CSV|*.csv",DefaultExt="csv",AddExtension=true,OverwritePrompt=true,FileName="orcus-host-"+DateTime.Now.ToString("yyyyMMdd-HHmmss")+".csv"}){
            if(dlg.ShowDialog(this)!=DialogResult.OK)return;
            try{using(var file=new StreamWriter(dlg.FileName,false,new System.Text.UTF8Encoding(false)))session.Export(file);}
            catch(Exception ex){MessageBox.Show("没有完成保存："+ex.Message);}
        }
    }
    [STAThread] static int Main(string[] args){
        if(args.Length==1 && args[0]=="--selftest"){Tests.Run();return 0;}
        bool preview=args.Length==1 && args[0]=="--preview-offline";
        if(args.Length!=0 && !preview)return 2;
        Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
        using(var f=new LabForm(preview)){
            if(preview){
                f.Opacity=0;f.Show();f.Update();
                if(f.registered || f.state!=0 || f.enumerate.Enabled || f.start.Enabled)throw new Exception("offline gates failed");
                using(var b=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(b,new Rectangle(0,0,b.Width,b.Height));b.Save("report-lab-preview.png",System.Drawing.Imaging.ImageFormat.Png);}
            }else Application.Run(f);
        }
        return 0;
    }
}
}
