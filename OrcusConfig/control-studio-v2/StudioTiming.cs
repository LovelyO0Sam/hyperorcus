// Non-commercial derivative of Qiye-Theideamaker / ViperV4Pro-OpenConfig.
// https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig (see LICENSE).
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Globalization;
using System.IO;
using System.Windows.Forms;
using T=ViperConfig4.UiTheme;
namespace OrcusConfig{
sealed partial class MainForm{
    internal sealed class ReportTiming {
        internal int Count;
        internal double Hz, Median, P95, P99, Max;
        internal int[] Bins=new int[7];
        static double Q(List<double> x,double p){return x[(int)Math.Ceiling(p*x.Count)-1];}
        internal static ReportTiming Read(TextReader reader){
            string header=reader.ReadLine();
            if(header==null)throw new FormatException("没有表头。");
            string key=header.Trim().TrimStart('\uFEFF').ToLowerInvariant();
            bool ticks=key=="timestamp_us" || key=="timestamp_ms";
            bool ms=key=="interval_ms" || key=="timestamp_ms";
            if(!ticks && !ms && key!="interval_us")
                throw new FormatException("需要单列表头 interval_us、interval_ms、timestamp_us 或 timestamp_ms。");
            int row=1; decimal? prev=null;
            var x=new List<double>(); double sum=0;
            var result=new ReportTiming();
            for(string line;(line=reader.ReadLine())!=null;){
                row++;
                if(row>200002)throw new FormatException("最多接受 200,000 个间隔。");
                line=line.Trim(); if(line.Length==0)continue;
                decimal v;
                if(!decimal.TryParse(line,NumberStyles.AllowLeadingSign|NumberStyles.AllowDecimalPoint,CultureInfo.InvariantCulture,out v) || v<0)
                    throw new FormatException("第 "+row+" 行不是非负十进制数。");
                decimal d=v;
                if(ticks){if(prev==null){prev=v;continue;}d=v-prev.Value;prev=v;}
                if(d<0 || (!ticks && d==0))throw new FormatException("第 "+row+" 行间隔无效：时间戳不可倒退，独立间隔必须大于零。");
                if(x.Count>=200000)throw new FormatException("最多接受 200,000 个间隔。");
                double us=(double)d*(ms?1000:1);
                x.Add(us);sum+=us;
                int bin=us<125?0:us<250?1:us<500?2:us<1000?3:us<2000?4:us<4000?5:6;
                result.Bins[bin]++;
            }
            if(x.Count<2 || sum<=0)throw new FormatException("至少需要两个有效间隔，且总时间不能为零。");
            x.Sort();result.Count=x.Count;result.Hz=1000000*x.Count/sum;
            result.Median=Q(x,.5);result.P95=Q(x,.95);result.P99=Q(x,.99);result.Max=x[x.Count-1];
            return result;
        }
    }
    Label resultSummary,reportNote;
    ReportTiming lastReport; string lastSource;
    Panel[] reportBars=new Panel[7]; Label[] reportNumbers=new Label[7];
    void BuildStudioReports(){
        var source=Card(11,"主机报告间隔","离线分析 / 不打开 HID、不写设备",18,15,866,152);
        TextAt(source,"选择已采集的单列 CSV。第一行填 interval_us、interval_ms、timestamp_us 或 timestamp_ms，单位须与数据一致。",20,42,818,37,T.Muted,9);
        Btn(source,"打开 CSV…",20,96,139,()=>ImportReport(),true);
        Btn(source,"查看示例",173,96,129,()=>ShowReport(ReportTiming.Read(new StringReader("interval_us\n125\n124\n126\n125\n251\n125\n124\n125\n125\n124\n")),"示例数据（非实测）"));
        reportNote=TextAt(source,"等待读入；不会修改或上传文件。",326,91,506,46,T.Muted,9);
        var result=Card(11,"样本分布","时间间隔分桶 / 边界值计入右侧组",18,181,866,309);
        resultSummary=TextAt(result,"请选择样本后查看均值回报率、P50、P95、P99 和最大间隔。",20,44,823,33,T.Text,10,true);
        string[] labs={"<125","125–<250","250–<500","500–<1k","1k–<2k","2k–<4k","≥4k"};
        for(int i=0;i<7;i++){
            int x0=20+i*119;
            var baseBar=Place(result,new Panel{BackColor=T.Card2},x0,91,100,76);
            reportBars[i]=Place(baseBar,new Panel{BackColor=T.Accent},0,75,100,1);
            TextAt(result,labs[i]+" μs",x0,175,110,26,T.Muted,8);
            reportNumbers[i]=TextAt(result,"—",x0,199,104,24,T.Text,9,true);
        }
        TextAt(result,"均值按间隔数 ÷ 总时长计算，不是瞬时 Hz 的算术平均。系统调度、事件合并和时间戳分辨率会影响分布；这不是点击或端到端延迟。",20,242,818,53,T.Muted,9);
        if(lastReport!=null)ShowReport(lastReport,lastSource);
    }
    void ImportReport(){
        using(var dlg=new OpenFileDialog{Title="选择主机报告时间或间隔样本（不写设备）",Filter="CSV 或文本|*.csv;*.txt|所有文件|*.*",CheckFileExists=true,Multiselect=false,RestoreDirectory=true}){
            if(dlg.ShowDialog(this)!=DialogResult.OK)return;
            try{
                using(var inFile=new FileStream(dlg.FileName,FileMode.Open,FileAccess.Read,FileShare.Read)){
                    if(inFile.Length>4*1024*1024)throw new FormatException("文件超过 4 MiB。");
                    using(var reader=new StreamReader(inFile))ShowReport(ReportTiming.Read(reader),Path.GetFileName(dlg.FileName));
                }
            }catch(Exception e){MessageBox.Show("文件未加载，已保留之前的结果。\n"+e.Message,"文件格式或读取错误");}
        }
    }
    void ShowReport(ReportTiming r,string source){
        lastSource=source;lastReport=r;
        reportNote.Text="来源："+source+"   /   "+r.Count+" 个间隔"; reportNote.ForeColor=T.Cyan;
        resultSummary.Text=String.Format("均值 {0:N1} Hz   /   P50 {1:0.##} μs   /   P95 {2:0.##} μs   /   P99 {3:0.##} μs   /   最大 {4:0.##} μs",r.Hz,r.Median,r.P95,r.P99,r.Max);
        for(int i=0;i<7;i++){int h=(int)Math.Ceiling(r.Bins[i]*76.0/r.Count);reportBars[i].SetBounds(0,76-h,100,h);reportNumbers[i].Text=(r.Bins[i]*100.0/r.Count).ToString("0.#")+"%";}
    }
}}
