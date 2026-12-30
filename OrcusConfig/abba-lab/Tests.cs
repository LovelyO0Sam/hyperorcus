using System;
using System.IO;
using System.Text;
using System.Globalization;
using System.Linq;

namespace AbbaLab{
internal static class Tests{
    static void Check(bool ok,string test){if(!ok)throw new Exception(test);Console.WriteLine("PASS "+test);}
    static bool Near(double a,double b){return Math.Abs(a-b)<1e-6;}
    static Sample Parse(string text,int hz=8000){return Sample.Read(new StringReader(text),hz,"synthetic.csv");}
    static string Summary(Sample s,int travel,bool wrong=false){
        return String.Format(CultureInfo.InvariantCulture,"ORCUS Report Lab / ORCUS H20 8K (37B0:0042)  #1\n目标 {0} Hz / {1} 个非零报告 / 覆盖 {2:F3}s / 完整窗口/非实测总延迟\n净位移 X/Y 1/2，累计 |X|/|Y| {3}/{3}；零移动报告 0。\nRaw 队列仍有数据的提示 0/1，同 QPC 0，未合并标志 0，绝对坐标跳过 0，读取错误 0。",s.Rate,wrong?s.Reports+1:s.Reports,s.Coverage,travel);
    }
    static Sample Make(int hz,int delta,int round,string label){
        // Synthetic jitter, strict 5s max; no real device/file input.
        int t=1000000/hz;long tick=0;var b=new StringBuilder("timestamp_us\n0\n");
        for(int i=1;tick+t+delta+round<=5000000;i++){
            tick+=i%10==0?t+delta:i%10==1?t-delta:t;
            b.Append(tick.ToString(CultureInfo.InvariantCulture)).Append('\n');
        }
        var s=Sample.Read(new StringReader(b.ToString()),hz,label);s.VerifySummary(Summary(s,20000+round));return s;
    }
    internal static string Example(){
        Sample[] w=new Sample[12];
        for(int i=0;i<3;i++)for(int j=0;j<4;j++)w[i*4+j]=Make(8000,j==0||j==3?90:40,i,Compare.FileName(i+1,j));
        return "【合成数据演示，非实测】\r\n"+Compare.Report(w,true,false,"合成序列 A/B，不代表鼠标的任何设置");
    }
    internal static void FileRun(){
        // Test only generated files in a new project-local fixture directory.
        string parent=Path.Combine(Environment.CurrentDirectory,"abba-lab");
        if(!Directory.Exists(parent))throw new Exception("Self-test must run from project root.");
        string dir=Path.Combine(parent,"synthetic-fixture-"+Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(dir);
        for(int i=0;i<4;i++){
            string file=Path.Combine(dir,Compare.FileName(1,i));
            var b=new StringBuilder("timestamp_us\n");
            for(int v=0;v<=5000000;v+=1000)b.Append(v.ToString(CultureInfo.InvariantCulture)).Append("\n");
            File.WriteAllText(file,b.ToString(),new UTF8Encoding(false));
            Sample s=Sample.Read(new StringReader(b.ToString()),1000,Path.GetFileName(file));
            File.WriteAllText(Path.ChangeExtension(file,".txt"),Summary(s,20),new UTF8Encoding(false));
        }
        // Deliberately absent round 2 is reported instead of silently omitting it.
        var all=Compare.ReadFolder(dir,2,1000,1000);
        Check(all.Length==8&&all.Take(4).All(s=>s.Valid&&s.MetaOK&&Near(s.Hz,1000))&&all.Skip(4).All(s=>s.Intervals==0),
            "actual selected-folder CSV plus TXT loading and missing named window handling (synthetic data)");
    }
    internal static void Run(){
        var q=Parse("timestamp_us\n0\n125\n125\n126\n625\n750\n");
        Check(q.Reports==6&&q.Intervals==5&&q.Short==2&&q.Ties==1&&q.Long==1&&q.Severe==1&&Near(q.P99,499),"retain duplicates/dispatch bursts without rewriting chronology");
        q=Parse("timestamp_us\n0\n501\n504\n629\n");
        Check(q.Long==1&&q.Catchup==1,"catchup is actual long then short, not imputed USB misses");
        foreach(string bad in new[]{"interval_us\n1\n2","timestamp_us\n1\n2","timestamp_us\n0\n2\n1","timestamp_us\n0\nNaN","timestamp_us\n0\n1,2","timestamp_us\n0\n0"}){
            bool rejected=false;try{Parse(bad);}catch(FormatException){rejected=true;}Check(rejected,"invalid monotonic timestamp format rejected");
        }
        foreach(int hz in new[]{1000,2000,4000,8000}){
            var r=Make(hz,0,0,"test.csv");
            Check(r.Valid&&r.MetaOK&&Near(r.Hz,hz)&&Near(r.P99,1000000.0/hz)&&r.Long==0,"ideal synthetic "+hz+"Hz");
        }
        var m=Make(8000,1,0,"test.csv");m.VerifySummary(Summary(m,20000,true));
        Check(!m.Valid&&!m.MetaOK,"mismatched summary cannot verify");
        var missing=Make(8000,1,0,"test.csv");missing.VerifySummary(null);
        Check(missing.Valid&&!missing.MetaOK&&missing.MetaWarning.Contains("未附摘要"),"missing summary can only be exploratory");
        var aborted=Make(8000,1,0,"test.csv");aborted.VerifySummary(Summary(aborted,20000).Replace("完整窗口/非实测总延迟","中断/不可与完整窗口直接比较"));
        Check(!aborted.MetaOK&&!aborted.Valid,"interrupted collection rejected");
        var cadenceA=Make(8000,0,0,"cadenceA.csv");var cadenceB=Make(8000,0,0,"cadenceB.csv");
        string sumA=Summary(cadenceA,8).Replace("净位移 X/Y 1/2，累计 |X|/|Y| 8/8","净位移 X/Y 8/0，累计 |X|/|Y| 8/0");
        string sumB=Summary(cadenceB,14).Replace("净位移 X/Y 1/2，累计 |X|/|Y| 14/14","净位移 X/Y 14/0，累计 |X|/|Y| 14/0");
        cadenceA.VerifySummary(sumA);cadenceB.VerifySummary(sumB);
        Check(cadenceA.MetaOK&&cadenceB.MetaOK&&Near(cadenceA.P99,cadenceB.P99)&&cadenceA.Long==cadenceB.Long&&cadenceA.NetX==8&&cadenceB.NetX==14,
            "identical cadence but different aggregate movement; interval alone cannot prove fresh samples");
        var s=Parse("timestamp_us\n0\n100\n4000\n");
        Check(!s.Valid,"short coverage excluded");
        var w=new[]{new Sample{P99=100},new Sample{P99=111},new Sample{P99=113},new Sample{P99=106}};
        Check(Near(Compare.Delta(w,0,x=>x.P99),9) && Near(Compare.Drift(w,0,x=>x.P99),6),"ABBA position-symmetric difference and within-setting repeat spread");
        Check(Near(Compare.Median(new double[]{2,100,4}),4)&&Near(Compare.Median(new double[]{2,100,4,8}),6),"equal-weight cross-round median");
        string demo=Example();
        Check(demo.Contains("合成数据演示")&&demo.Contains("有效 3/3")&&demo.Contains("各轮下降")&&!demo.Contains("没有完整有效轮"),"three synthetic ABBA rounds and clear non-measured label");
        var samples=Enumerable.Range(0,4).Select(i=>Make(8000,i,0,Compare.FileName(1,i))).ToArray();
        samples[3].Valid=false;
        Check(Compare.Report(samples,true,false,"one").Contains("没有完整有效轮"),"never drop individual invalid samples to cherry-pick");
        for(int i=0;i<4;i++)samples[i]=Make(8000,i,0,Compare.FileName(1,i));
        Check(Compare.Report(samples,true,false,"one").Contains("仅探索性"),"one round never gets verified comparison");
        Check(Compare.FileName(2,2)=="02-B2.csv","exact user folder filenames, no recursive scan");
    }
}
}
