using System;
using System.Diagnostics;
namespace OrcusMonitor119 {
 sealed class Recovery {
  public int Count;
  public long ResumeMs=-1;
  int before,idle,after;
  int[] coverage=new int[2];
  long previous=-1,worst,first=-1;
  int segment=-1;
  int[] gaps=new int[2];
  int clustered,remaining;

  public void Add(long tick){
   long ms=tick*1000/Stopwatch.Frequency;
   if(ms<0||ms>=20000)return;
   Count++;
   if(ms>=7000&&ms<13000)idle++;
   if(ResumeMs>=15000&&ms>=ResumeMs&&first<0)first=ms;
   int s=ms>=1000&&ms<4500?0:ms>=16000&&ms<19500?1:-1;
   if(s<0)return;
   coverage[s]|=1<<(int)((ms-(s==0?1000:16000))/500);
   if(s==0)before++;else after++;
   if(segment==s){
    long delta=tick-previous;
    worst=Math.Max(worst,delta);
    if(delta*1000>=5*Stopwatch.Frequency){gaps[s]++;remaining=2;}
    else if(remaining>0){
     if(delta*1000000<=50*Stopwatch.Frequency){clustered++;remaining=0;}
     else remaining--;
    }
   }else remaining=0;
   segment=s;previous=tick;
  }
  public override string ToString(){
   string status=before<30||coverage[0]!=127?"前段移动不足":idle!=0?"静止段有位移，无法判定":after<30||coverage[1]!=127?"恢复段输入不足或有空窗":"静止后再次收到持续位移";
   return status+"\n前段 / 静止 / 恢复段非零包   "+before+" / "+idle+" / "+after+
    "\n恢复提示绘制后至首个非零位移包（主机毫秒）   "+(first<0?"未收到":(first-ResumeMs)+" ms")+
    "\n移动段内最大相邻间隔   "+(worst*1000.0/Stopwatch.Frequency).ToString("F2")+" ms"+
    "\n≥5 ms 间隔   前 "+gaps[0]+" / 后 "+gaps[1]+"     随后紧邻输入   "+clustered+
    "\n包含手部反应、窗口调度和系统合包，不代表设备延迟。";
  }
  public static void Test(){
   Recovery r=new Recovery{ResumeMs=15000};long t=Stopwatch.Frequency;
   for(int j=0;j<35;j++){r.Add(t+j*t/10);}
   if(r.before!=35||r.after!=0||r.first!=-1)throw new Exception();
   for(int j=0;j<35;j++)r.Add(16*t+j*t/10);
   if(r.worst>t/10+1||r.first!=16000||r.after!=35||r.coverage[0]!=127||r.coverage[1]!=127)throw new Exception();
   r=new Recovery();for(int i=0;i<100;i++)r.Add(16*t+i);if(r.coverage[1]!=1)throw new Exception();
   r=new Recovery();r.Add(t);r.Add(t+t/100);r.Add(t+t/100+1);r.Add(16*t);
   if(r.gaps[0]!=1||r.gaps[1]!=0||r.clustered!=1)throw new Exception();
   r=new Recovery();r.Add(t);r.Add(t+t/100);r.Add(16*t);r.Add(16*t+1);
   if(r.clustered!=0)throw new Exception();
   r=new Recovery();r.Add(15*t);if(r.first!=-1)throw new Exception("unpainted cue");
   r.ResumeMs=15120;r.Add(15119*t/1000);if(r.first!=-1)throw new Exception("pre-cue sample");
   r.Add(15154*t/1000);if(r.first-r.ResumeMs!=34)throw new Exception("paint-relative time");
   r=new Recovery();r.Add(7*t);r.Add(13*t);r.Add(20*t);
   if(r.idle!=1||r.Count!=2||r.first!=-1)throw new Exception();
  }
 }
}
