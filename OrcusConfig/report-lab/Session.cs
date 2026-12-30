using System;
using System.Globalization;
using System.IO;
using System.Diagnostics;

namespace ReportLab {
internal sealed class Session {
    const int Max=200000;
    readonly long[] stamps=new long[Max];
    readonly long freq;
    internal readonly int TargetHz;
    internal int Count {get;private set;}
    internal int Zero,Absolute,NoCoalesce,QueuedHint,ReadErrors;
    internal long X,Y,AbsX,AbsY;
    internal bool Overflow,ClockFault;
    internal Session(int hz,long frequency){
        if(hz!=1000 && hz!=2000 && hz!=4000 && hz!=8000)throw new ArgumentOutOfRangeException("hz");
        if(frequency<=0)throw new ArgumentOutOfRangeException("frequency");
        TargetHz=hz;freq=frequency;
    }
    // Preserve the actual order and timestamps. Do not guess where multiple reports belong.
    internal bool Add(long tick,int dx,int dy,bool relative,bool noCoalesce,bool queued){
        if(!relative){Absolute++;return false;}
        if(dx==0 && dy==0){Zero++;return false;}
        if(Count>=Max){Overflow=true;return false;}
        if(Count>0 && tick<stamps[Count-1]){ClockFault=true;return false;}
        stamps[Count++]=tick;
        X+=dx;Y+=dy;AbsX+=Math.Abs((long)dx);AbsY+=Math.Abs((long)dy);
        if(noCoalesce)NoCoalesce++;
        if(queued)QueuedHint++;
        return true;
    }
    internal struct Stats {
        internal int Reports,Intervals,Long,Short,SameTick,Gap2;
        internal double Seconds,Hz,P50,P95,P99,Max,Travel;
    }
    static double Q(double[] d,double p){return d[(int)Math.Ceiling(p*d.Length)-1];}
    internal Stats Analyze(){
        var r=new Stats{Reports=Count,Travel=AbsX+AbsY};
        if(Count<2)return r;
        var d=new double[Count-1];
        r.Intervals=d.Length;double period=1000000.0/TargetHz;
        for(int i=0;i<d.Length;i++){
            long difference=stamps[i+1]-stamps[i];
            double us=(double)difference*1000000/freq;
            d[i]=us;
            if(difference==0)r.SameTick++;
            if(us<period*.25)r.Short++;
            if(us>period*1.5)r.Long++;
            if(us>period*2.5)r.Gap2++;
        }
        Array.Sort(d);r.Seconds=(double)(stamps[Count-1]-stamps[0])/freq;
        r.Hz=r.Seconds>0?d.Length/r.Seconds:0;
        r.P50=Q(d,.5);r.P95=Q(d,.95);r.P99=Q(d,.99);r.Max=d[d.Length-1];
        return r;
    }
    internal void Export(TextWriter w){
        if(Count<2 || stamps[Count-1]==stamps[0])throw new InvalidOperationException("样本不足。");
        w.WriteLine("timestamp_us");
        for(int i=0;i<Count;i++){
            decimal us=(decimal)(stamps[i]-stamps[0])*1000000/freq;
            w.WriteLine(us.ToString("0.000000000",CultureInfo.InvariantCulture));
        }
    }
}
}
