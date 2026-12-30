using System;
using System.IO;
using System.Text;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text.RegularExpressions;

namespace AbbaLab {
internal sealed class Sample {
    internal string Name,Error,MetaWarning;
    internal int Reports,Intervals,Long,Severe,Short,Ties,Catchup,Rate;
    internal double Coverage,Hz,P50,P95,P99,Max;
    internal bool Valid, MetaOK;
    internal long Travel,NetX,NetY;
    internal string Mode;
    internal double Percent(int count){return Intervals>0?100.0*count/Intervals:0;}
    internal static double Quantile(double[] x,double p){return x[(int)Math.Ceiling(p*x.Length)-1];}
    internal static Sample Read(TextReader reader,int rate,string name){
        if(rate!=1000&&rate!=2000&&rate!=4000&&rate!=8000)throw new FormatException("目标回报率无效");
        string h=reader.ReadLine();
        if(h==null || h.Trim().TrimStart('\uFEFF')!="timestamp_us")throw new FormatException("应为 Report Lab 导出的 timestamp_us 单列");
        int line=1;
        decimal first=0,last=0;
        var d=new List<double>();
        var s=new Sample{Name=name,Rate=rate};
        double period=1000000.0/rate;
        bool prevLong=false;
        for(string raw;(raw=reader.ReadLine())!=null;){
            if(++line>200001)throw new FormatException("超过 Report Lab 的 200,000 条样本上限");
            string v=raw.Trim();
            decimal t;
            if(!decimal.TryParse(v,NumberStyles.AllowDecimalPoint,CultureInfo.InvariantCulture,out t)||t<0||t>10000000)throw new FormatException("第 "+line+" 行：相对微秒时间戳格式/范围错误");
            if(s.Reports==0){first=t;if(first!=0)throw new FormatException("首行相对时间戳必须为零");}
            else{
                if(t<last)throw new FormatException("第 "+line+" 行：时间倒退，不重新排序");
                double us=(double)(t-last);
                d.Add(us);
                bool small=us<period*.25,big=us>period*1.5;
                if(small){s.Short++;if(prevLong)s.Catchup++;}
                if(big)s.Long++;
                if(us>period*2.5)s.Severe++;
                if(us==0)s.Ties++;
                prevLong=big;
            }
            last=t;s.Reports++;
        }
        if(s.Reports<2 || last<=first)throw new FormatException("有效时间戳不足或总时间为零");
        s.Intervals=d.Count;s.Coverage=(double)(last-first)/1000000;
        s.Hz=s.Intervals/s.Coverage;
        var ordered=d.ToArray();Array.Sort(ordered);
        s.P50=Quantile(ordered,.5);s.P95=Quantile(ordered,.95);s.P99=Quantile(ordered,.99);s.Max=ordered[ordered.Length-1];
        s.Valid=s.Coverage>=4.5&&s.Coverage<=5.01;
        if(!s.Valid)s.Error="运动时间覆盖不在 4.5–5.01 秒内";
        if(s.Hz<rate*.5 || s.Hz>rate*1.2)s.MetaWarning="有效频率与目标差异大；检查持续运动、实际回报率或主机";
        return s;
    }
    static long Number(Group g){return long.Parse(g.Value,CultureInfo.InvariantCulture);}
    // Optional text is copied by the user from the foreground Report Lab result (not a new recording).
    internal void VerifySummary(string data){
        MetaOK=false;
        if(data==null){MetaWarning=(MetaWarning??"")+"；未附摘要，运动/读取错误/中断未核实";return;}
        try{
            var target=Regex.Match(data,@"目标 (\d+) Hz / (\d+) 个非零报告 / 覆盖 ([0-9]+(?:[.,][0-9]+)?)s");
            var net=Regex.Match(data,@"净位移 X/Y (-?\d+)/(-?\d+)");
            var move=Regex.Match(data,@"累计 \|X\|/\|Y\| (\d+)/(\d+)");
            var errors=Regex.Match(data,@"读取错误 (\d+)[。\r\n]");
            var mode=Regex.Match(data,@"37B0:(0042|0036)\b");
            double secs;
            if(!target.Success||!move.Success||!net.Success||!errors.Success||!mode.Success ||
                !double.TryParse(target.Groups[3].Value.Replace(',','.'),NumberStyles.AllowDecimalPoint,CultureInfo.InvariantCulture,out secs))
                throw new FormatException("摘要格式不符");
            if(Number(target.Groups[1])!=Rate || Number(target.Groups[2])!=Reports || Math.Abs(secs-Coverage)>.001)
                throw new FormatException("摘要目标/报告数/时长与 CSV 不一致");
            if(Number(errors.Groups[1])!=0 || data.Contains("中断/不可") || data.Contains("移动覆盖不足"))throw new FormatException("摘要有中断、覆盖不足或读取错误");
            NetX=Number(net.Groups[1]);NetY=Number(net.Groups[2]);
            Travel=checked(Number(move.Groups[1])+Number(move.Groups[2]));
            if(NetX==long.MinValue || NetY==long.MinValue || Math.Abs(NetX)>Number(move.Groups[1]) || Math.Abs(NetY)>Number(move.Groups[2]))throw new FormatException("摘要净位移超过累计位移");
            if(Travel<=0)throw new FormatException("摘要位移无效");
            Mode=mode.Groups[1].Value=="0042"?"有线":"无线";
            MetaOK=true;
        }catch(Exception ex){MetaWarning=(MetaWarning??"")+"；"+ex.Message;Valid=false;}
    }
    internal static Sample OpenFile(string path,int rate){
        string name=Path.GetFileName(path);
        try{
            using(var f=new FileStream(path,FileMode.Open,FileAccess.Read,FileShare.Read)){
                if(f.Length>4*1024*1024)throw new FormatException("CSV 超过 4MiB");
                Sample s;
                using(var reader=new StreamReader(f))s=Read(reader,rate,name);
                string meta=Path.ChangeExtension(path,".txt");
                // Only look at the exact companion name in the user-chosen directory.
                if(File.Exists(meta)){
                    using(var m=new FileStream(meta,FileMode.Open,FileAccess.Read,FileShare.Read)){
                        if(m.Length>16384){s.Valid=false;s.MetaWarning="摘要超过16KiB";}
                        else using(var tr=new StreamReader(m))s.VerifySummary(tr.ReadToEnd());
                    }
                }else s.VerifySummary(null);
                return s;
            }
        }catch(Exception e){return new Sample{Name=name,Rate=rate,Error=e.Message};}
    }
}
internal static class Compare {
    internal static string[] Labels={"A1","B1","B2","A2"};
    internal static string FileName(int round,int pos){return round.ToString("00",CultureInfo.InvariantCulture)+"-"+Labels[pos]+".csv";}
    internal static Sample[] ReadFolder(string folder,int rounds,int hzA,int hzB){
        if(rounds<1||rounds>6)throw new ArgumentOutOfRangeException("rounds");
        var w=new Sample[rounds*4];
        for(int i=0;i<rounds;i++)for(int j=0;j<4;j++)
            w[i*4+j]=Sample.OpenFile(Path.Combine(folder,FileName(i+1,j)),j==1||j==2?hzB:hzA);
        return w;
    }
    internal static double Median(IEnumerable<double> items){
        double[] a=items.ToArray();Array.Sort(a);
        if(a.Length==0)throw new FormatException("没有样本");
        return (a[(a.Length-1)/2]+a[a.Length/2])*.5;
    }
    internal static double Delta(Sample[] w,int i,Func<Sample,double> f){return (f(w[i+1])+f(w[i+2])-f(w[i])-f(w[i+3]))*.5;}
    internal static double Drift(Sample[] w,int i,Func<Sample,double> f){return Math.Max(Math.Abs(f(w[i])-f(w[i+3])),Math.Abs(f(w[i+1])-f(w[i+2])));}
    internal static string F(double a){return a.ToString("0.0",CultureInfo.InvariantCulture);}
    internal static string Signed(double a){return a.ToString("+0.0;-0.0;0.0",CultureInfo.InvariantCulture);}
    internal static string Report(Sample[] w,bool confirmed,bool routeChange,string experiment){
        if(w.Length==0 || w.Length%4!=0)throw new ArgumentException("need ABBA windows");
        var b=new StringBuilder();
        b.AppendLine("ORCUS ABBA Lab / "+(String.IsNullOrWhiteSpace(experiment)?"未填写变量":experiment));
        b.AppendLine("主机 WM_INPUT 非零运动报告派发时间；不是 USB 丢包、曝光相位、点击或端到端延迟。");
        b.AppendLine("每轮依次 A1 B1 B2 A2。每个完整窗口、跨轮等权；不合并事件、不填造间隔。");
        b.AppendLine("长 >1.5T，严重 >2.5T，短 <0.25T；T = 标称目标周期。追赶=长间隔后紧接短间隔，非物理丢包。");
        var validRounds=new List<int>();bool allMeta=true,motionOK=true;
        for(int i=0;i<w.Length;i+=4){
            b.AppendLine();b.AppendLine("["+((i/4)+1)+" 轮]");
            bool valid=true,allRoundMeta=true;
            for(int k=0;k<4;k++){
                Sample s=w[i+k];
                if(s.Intervals==0){b.AppendLine(s.Name+"  无效: "+s.Error);valid=false;continue;}
                b.AppendLine(String.Format(CultureInfo.InvariantCulture,
                    "{0}  目标{1}Hz  {2:F3}s  {3}报告  {4:F0}Hz   P50/95/99/Max = {5:F1}/{6:F1}/{7:F1}/{8:F1} μs",
                    s.Name,s.Rate,s.Coverage,s.Reports,s.Hz,s.P50,s.P95,s.P99,s.Max));
                b.AppendLine(String.Format(CultureInfo.InvariantCulture,"    长{0:F2}%({1})  严重{2}  短{3:F2}%  同时间{4}  长后短{5}  {6}",
                    s.Percent(s.Long),s.Long,s.Severe,s.Percent(s.Short),s.Ties,s.Catchup,s.MetaOK?s.Mode+" 净 X/Y "+s.NetX+"/"+s.NetY+" 累计位移 "+s.Travel:"摘要未校验"));
                if(!String.IsNullOrEmpty(s.Error)||!String.IsNullOrEmpty(s.MetaWarning))b.AppendLine("    注意："+s.Error+s.MetaWarning);
                valid &= s.Valid;allRoundMeta &= s.MetaOK;
            }
            if(!valid){b.AppendLine("该轮有无效窗口；不纳入差异汇总。必须重测整轮，不单独挑最好的一次。");continue;}
            validRounds.Add(i);
            allMeta &= allRoundMeta;
            if(allRoundMeta){
                var min=w.Skip(i).Take(4).Min(s=>s.Travel);var max=w.Skip(i).Take(4).Max(s=>s.Travel);
                bool sameMode=routeChange?(w[i].Mode==w[i+3].Mode && w[i+1].Mode==w[i+2].Mode && w[i].Mode!=w[i+1].Mode):(w.Skip(i).Take(4).Select(s=>s.Mode).Distinct().Count()==1);
                if(max>min*1.25 || !sameMode){motionOK=false;b.AppendLine("    提示：累计位移最大/最小 >1.25 或模式不一致；不能当作等动作条件。");}
            }
            b.AppendLine("轮内 B-A：P95 "+Signed(Delta(w,i,s=>s.P95))+" μs，P99 "+Signed(Delta(w,i,s=>s.P99))+
                " μs；长间隔 "+Signed(Delta(w,i,s=>s.Percent(s.Long)))+" 百分点；有效 Hz "+Signed(Delta(w,i,s=>s.Hz)));
        }
        if(allMeta && validRounds.Count>1){
            int anchor=validRounds[0];
            foreach(int i in validRounds)if(w[i].Mode!=w[anchor].Mode || w[i+1].Mode!=w[anchor+1].Mode)motionOK=false;
            long low=validRounds.SelectMany(i=>w.Skip(i).Take(4)).Min(s=>s.Travel),high=validRounds.SelectMany(i=>w.Skip(i).Take(4)).Max(s=>s.Travel);
            if(high>low*1.25){motionOK=false;b.AppendLine("注意：跨轮累计位移差异 >25%，需要统一运动条件。");}
        }
        b.AppendLine();b.AppendLine("跨轮汇总（有效 "+validRounds.Count+"/"+w.Length/4+" 轮，B 相对 A；负的间隔差通常较短）");
        if(validRounds.Count==0){b.AppendLine("没有完整有效轮；不比较。");return b.ToString();}
        b.AppendLine(Summarize(w,validRounds,s=>s.P50,"P50 (μs)"));
        b.AppendLine(Summarize(w,validRounds,s=>s.P95,"P95 (μs)"));
        b.AppendLine(Summarize(w,validRounds,s=>s.P99,"P99 (μs)"));
        b.AppendLine(Summarize(w,validRounds,s=>s.Percent(s.Long),"长间隔比例 (百分点)"));
        b.AppendLine(Summarize(w,validRounds,s=>s.P99/(1000000.0/s.Rate),"P99/T (周期倍数)"));
        b.AppendLine(Summarize(w,validRounds,s=>100*s.Hz/s.Rate,"有效频率/目标 (%)"));
        b.AppendLine("同一报告节拍仍可能丢失或重复运动样本；固定CPI和固定行程时也须核对摘要的净/累计位移。位移相同不证明新鲜帧。");
        b.AppendLine("不使用报告数量冒充独立实验，不给伪造置信度或 p 值。同设置重复差是噪声参考，不是统计误差界。");
        if(!confirmed||String.IsNullOrWhiteSpace(experiment)||validRounds.Count!=w.Length/4||validRounds.Count<3||!allMeta||!motionOK)
            b.AppendLine("结论等级：仅探索性。需要 ≥3 完整轮、每份真实摘要核验、运动量同档与单变量/其余条件确认。");
        else b.AppendLine("结论等级：可作主机平稳性 A/B 对照（人工条件声明），仍非物理延迟、SensorLock 或 XBAB 结论。");
        if(w[0].Rate!=w[1].Rate)b.AppendLine("目标回报率不同：绝对间隔随周期变化，优先看归一化 P99/T 与长间隔比例，不把其直接当作实际延迟。");
        return b.ToString();
    }
    static string Summarize(Sample[] w,List<int> rounds,Func<Sample,double> f,string name){
        var diffs=rounds.Select(i=>Delta(w,i,f)).ToArray();
        double m=Median(diffs),noise=Median(rounds.Select(i=>Drift(w,i,f)));
        string direction=diffs.All(x=>x<0)?"各轮下降":diffs.All(x=>x>0)?"各轮上升":"各轮方向不一致/持平";
        return name+"：B-A 中位 "+Signed(m)+"（范围 "+Signed(diffs.Min())+"～"+Signed(diffs.Max())+"），同组重复差 "+F(noise)+
               "；"+direction+(Math.Abs(m)<=noise?"，差异未超过重复波动":"，仅描述");
    }
}
}
