using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Text;
using System.Windows.Forms;

namespace AbbaLab{
sealed class Window:Form{
    readonly TextBox folder,note,output;
    readonly ComboBox a,b,rounds;
    readonly CheckBox conditions,route;
    readonly Button analyze,copy,save;
    readonly Label status;
    static readonly Color Bg=Color.FromArgb(13,20,31),Fg=Color.FromArgb(236,244,255),Muted=Color.FromArgb(162,183,203),Card=Color.FromArgb(25,37,54),Accent=Color.FromArgb(44,198,154);
    T Place<T>(T control,int x,int y,int w,int h)where T:Control{control.SetBounds(x,y,w,h);Controls.Add(control);return control;}
    Label L(string message,int x,int y,int w,int h,bool strong=false){return Place(new Label{Text=message,UseMnemonic=false,ForeColor=strong?Fg:Muted,TextAlign=ContentAlignment.MiddleLeft,Font=new Font("Microsoft YaHei UI",strong?11:9,strong?FontStyle.Bold:FontStyle.Regular)},x,y,w,h);}
    sealed class DarkPicker:ComboBox{
        protected override void OnDrawItem(DrawItemEventArgs e){
            string t=e.Index<0?"请选择…":GetItemText(Items[e.Index]);
            using(var brush=new SolidBrush((e.State&DrawItemState.Selected)!=0?Color.FromArgb(30,83,73):Card))e.Graphics.FillRectangle(brush,e.Bounds);
            TextRenderer.DrawText(e.Graphics,t,Font,e.Bounds,Fg,TextFormatFlags.VerticalCenter|TextFormatFlags.SingleLine);
        }
        protected override void WndProc(ref Message m){
            base.WndProc(ref m);
            if((m.Msg==0x317 || m.Msg==0x318) && m.WParam!=IntPtr.Zero)using(var g=Graphics.FromHdc(m.WParam)){
                using(var fill=new SolidBrush(Card))g.FillRectangle(fill,ClientRectangle);
                using(var pen=new Pen(Color.FromArgb(67,88,108)))g.DrawRectangle(pen,0,0,Width-1,Height-1);
                TextRenderer.DrawText(g,SelectedIndex<0?"请选择…":Text,Font,new Rectangle(7,0,Width-30,Height),Fg,TextFormatFlags.VerticalCenter|TextFormatFlags.SingleLine);
                TextRenderer.DrawText(g,"▼",Font,new Rectangle(Width-24,0,24,Height),Muted,TextFormatFlags.VerticalCenter);
            }
        }
    }
    ComboBox Picker(int x,int y,int w,object[] items){
        var c=Place(new DarkPicker{DrawMode=DrawMode.OwnerDrawFixed,DropDownStyle=ComboBoxStyle.DropDownList,BackColor=Card,ForeColor=Fg,Font=new Font("Microsoft YaHei UI",10)},x,y,w,29);
        c.Items.AddRange(items);return c;
    }
    Button Btn(string text,int x,int y,int w,Action act,bool primary=false){
        var p=Place(new Button{Text=text,UseMnemonic=false,FlatStyle=FlatStyle.Flat,BackColor=primary?Accent:Card,ForeColor=primary?Bg:Fg,Font=new Font("Microsoft YaHei UI",9,FontStyle.Bold),Cursor=Cursors.Hand},x,y,w,32);
        p.FlatAppearance.BorderColor=Color.FromArgb(67,88,108);p.Click+=(s,e)=>act();return p;
    }
    TextBox Input(int x,int y,int w,int h,bool multiline=false){
        return Place(new TextBox{BackColor=Card,ForeColor=Fg,Font=new Font("Microsoft YaHei UI",10),BorderStyle=BorderStyle.FixedSingle,Multiline=multiline,WordWrap=multiline,ScrollBars=multiline?ScrollBars.Vertical:ScrollBars.None},x,y,w,h);
    }
    int Hz(ComboBox c){return new[]{1000,2000,4000,8000}[c.SelectedIndex];}
    Window(bool preview){
        Text="ORCUS ABBA Lab / 离线对照";ClientSize=new Size(1060,722);StartPosition=FormStartPosition.CenterScreen;AutoScaleMode=AutoScaleMode.None;BackColor=Bg;AutoScroll=true;MinimumSize=new Size(560,390);
        L("ABBA 测量对照  /  ORCUS REPORT LAB",22,11,1005,35,true);
        L("只分析手动保存的文件，不读取鼠标或更改任何设置。各轮按 A1 → B1 → B2 → A2。",22,48,1010,26);
        Btn("选择数据目录",22,86,145,()=>{using(var d=new FolderBrowserDialog{Description="选择仅存放本次目标 ORCUS 采样 CSV 和可选配对 TXT 摘要的目录",ShowNewFolderButton=false})if(d.ShowDialog(this)==DialogResult.OK){folder.Text=d.SelectedPath;Ready();}});
        folder=Input(179,88,856,30);folder.ReadOnly=true;
        L("命名：01-A1.csv、01-B1.csv、01-B2.csv、01-A2.csv；第二轮 02-...。可选同名 .txt（从 Report Lab 复制结果摘要）。",22,126,1014,28);
        object[] rates={"1 kHz","2 kHz","4 kHz","8 kHz"};
        L("A 标称回报率",22,165,124,29);a=Picker(149,165,122,rates);a.SelectedIndex=-1;
        L("B 标称回报率",290,165,124,29);b=Picker(418,165,122,rates);b.SelectedIndex=-1;
        L("ABBA 轮数",570,165,101,29);rounds=Picker(678,165,92,new object[]{"1","2","3","4","5","6"});rounds.SelectedIndex=2;
        route=Place(new CheckBox{Text="有线/无线就是唯一变量",ForeColor=Muted,Font=new Font("Microsoft YaHei UI",9),AutoSize=false},786,166,250,29);
        L("变量与版本",22,205,124,29);note=Input(149,205,886,28);
        conditions=Place(new CheckBox{Text="已记录实际 A/B 版本和设置；同一目标鼠标、DPI、速度/轨迹、USB及负载条件（仅改变所选变量）",ForeColor=Fg,Font=new Font("Microsoft YaHei UI",9)},22,246,1014,29);
        analyze=Btn("分析所选目录",22,285,149,Analyze,true);
        Btn("合成数据示例",184,285,149,()=>{output.Text=Tests.Example();status.Text="合成演示：非实测资料，不能代表 ORCUS。";Done();});
        copy=Btn("复制报告",347,285,111,()=>{if(output.TextLength>0)try{Clipboard.SetText(output.Text);}catch(Exception e){MessageBox.Show(e.Message);}});
        save=Btn("保存报告…",470,285,129,()=>{if(output.TextLength==0)return;using(var d=new SaveFileDialog{Filter="文本报告|*.txt",FileName="orca-abba-report.txt",AddExtension=true,DefaultExt="txt",OverwritePrompt=true})if(d.ShowDialog(this)==DialogResult.OK)try{File.WriteAllText(d.FileName,output.Text,new UTF8Encoding(true));}catch(Exception e){MessageBox.Show(e.Message);}});
        status=L("需要至少三组完整轮才能做重复对照。",617,281,415,39);
        output=Input(22,332,1013,371,true);output.ReadOnly=true;output.Font=new Font("Microsoft YaHei UI",9);output.WordWrap=false;output.ScrollBars=ScrollBars.Both;
        output.Text="打开 Report Lab → A / B / B / A，各持续移动5秒。\r\nCSV 重命名后放在一个专用目录。重复跑满3轮；不要挑最快的一次。\r\n仅浏览所选命名的文件与对应摘要；不会自动扫描其他目录。";
        a.SelectedIndexChanged+=(s,e)=>Ready();b.SelectedIndexChanged+=(s,e)=>Ready();rounds.SelectedIndexChanged+=(s,e)=>Ready();
        Ready();Done();
        if(preview)analyze.Enabled=false;
    }
    void Ready(){if(analyze!=null)analyze.Enabled=folder.TextLength>0&&a.SelectedIndex>=0&&b.SelectedIndex>=0&&rounds.SelectedIndex>=0;}
    void Done(){copy.Enabled=save.Enabled=output.TextLength>0;}
    void Analyze(){
        if(!analyze.Enabled)return;
        try{
            Cursor=Cursors.WaitCursor;
            var samples=Compare.ReadFolder(folder.Text,rounds.SelectedIndex+1,Hz(a),Hz(b));
            output.Text=Compare.Report(samples,conditions.Checked,route.Checked,note.Text);
            output.SelectionStart=0;output.ScrollToCaret();status.Text="分析完成；见每轮有效性与比较等级。";Done();
        }catch(Exception e){status.Text="分析未完成："+e.Message;}
        finally{Cursor=Cursors.Default;}
    }
    [STAThread]static int Main(string[] args){
        if(args.Length==1&&args[0]=="--selftest"){Tests.Run();Tests.FileRun();return 0;}
        if(args.Length!=0&&!(args.Length==1&&args[0]=="--preview-offline"))return 2;
        Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
        bool preview=args.Length==1;
        using(var f=new Window(preview)){
            if(preview){
                f.Opacity=0;f.Show();f.output.Text=Tests.Example();f.output.SelectionStart=0;f.Update();
                if(f.analyze.Enabled || f.folder.TextLength!=0)throw new Exception("unexpected file action");
                using(var p=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(p,new Rectangle(0,0,p.Width,p.Height));p.Save("abba-lab-preview.png",System.Drawing.Imaging.ImageFormat.Png);}
            }else Application.Run(f);
        }
        return 0;
    }
}
}
