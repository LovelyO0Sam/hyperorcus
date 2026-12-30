using System;
using System.Threading;
using System.IO;
namespace OrcusConfig {
 internal partial class Orcus {
  internal byte[] BenchStatus(int op=-1){
   if(ViaReceiver)throw new IOException("W97 wired bench only");
   if(op!=-1 && op!=0 && op!=1 && op!=11 && op!=13 && op!=15 && op!=17 && op!=19)throw new ArgumentException();
   var p=op==-1?NativeCall(1,0x96,2,0,0x56):NativeCall(1,0x16,3,0,0x56,(byte)op);
   Check(p.Length==50 && p[0]==0 && p[1]==0x56 && p[18]==97,"W97 gate experiment not confirmed. Do not repeat command.");
   return p;
  }
 }
 internal static class GateBench {
  static bool Quiescent(byte[] p){for(int i=2;i<=9;i++)if(i!=5 && p[i]!=0)return false;return true;}
  static bool CleanIdle(byte[] p){return Quiescent(p)&&p[5]==0;}
  static bool ShouldStop(byte[] p){return !Quiescent(p)&&p[5]<2&&p[9]!=4;}
  static bool BudgetCompleted(byte[] p){
   if(!Quiescent(p)||p[5]>1||BitConverter.ToUInt32(p,10)!=32)return false;
   if(p[41]==4){int a=0,b=0;for(int i=0;i<8;i++){a+=p[22+i];b+=p[30+i];}return a==16&&b==16;}
   if(p[41]==2){int a=0;for(int i=0;i<8;i++)a+=p[22+i];return a==32;}
   if(p[41]==1){int a=0;for(int i=42;i<50;i+=2)a+=BitConverter.ToUInt16(p,i);return a==32;}
   return p[41]==0;
  }
  static string Trace(byte[] p){
   int owner=p[14],stage=p[15],done=p[16],expected=p[17];
   if((owner==129||owner==130)&&stage==1&&done==0){int delta=(sbyte)p[17];string gate=owner==129?"first capture":"second launch capture";return String.Format("A {0} rejected, captured minus absolute target: {1}{2} ticks; not physical SPI/exposure timing.",gate,delta,delta==127?" (saturated or invalid compare; no exact value)":delta==-128?" (saturated bound)":"");} if(owner==255&&stage==0&&done==0&&expected==0)return "No timebase acquisition before watchdog (not evidence of absent physical USB SOF)";
   if(owner==0&&stage==0&&done==0&&expected==0)return "No abort snapshot recorded";
   if(owner!=1||stage<1||stage>8||done>1)return "Unrecognized diagnostic snapshot; no inference";
   string name=stage==1?"A":stage==2?"B":stage==3?"SPI address":stage==4?"SPI data":stage==5?"wrap/budget":stage==6?"64us observation":stage==7?"74us observation":"84us observation";
   return String.Format("First recorded abort: stage={0} owner={1} completed_previous_transfer={2} expected_transfer_bytes={3}. Exact physical cause unverified.",name,owner,done,expected);
  }
  static string Outcome(byte[] p){
   if(p[5]>=2||p[9]==4)return "RECOVERY UNCONFIRMED / LOCKOUT";
   if(!Quiescent(p))return "ACTIVE OR RECOVERY PENDING";
   if(BudgetCompleted(p))return "32-frame budget complete, firmware reports quiescence; optical timing and physical restoration not independently verified";
   if(p[5]!=0)return "TERMINATED WITH LATCHED FAULT, firmware reports quiescence; cause unknown; DO NOT RESTART";
   return "CLEAN IDLE (firmware-reported only)";
  }
  static void Assert(bool ok){if(!ok)throw new Exception("Selftest failed");}
  static int Selftest(){
   byte[] p=new byte[50];Assert(CleanIdle(p)&&!ShouldStop(p)&&!BudgetCompleted(p));
   p[5]=1;Assert(Quiescent(p)&&!CleanIdle(p)&&!ShouldStop(p)&&!BudgetCompleted(p));
   p[10]=32;p[41]=4;p[22]=16;p[30]=16;Assert(BudgetCompleted(p)&&!ShouldStop(p)&&!CleanIdle(p));
   p[30]=15;Assert(!BudgetCompleted(p));p[30]=16;
   p[5]=2;Assert(!BudgetCompleted(p)&&!ShouldStop(p)&&Outcome(p).Contains("LOCKOUT"));
   p[5]=1;p[2]=1;Assert(!Quiescent(p)&&ShouldStop(p)&&!BudgetCompleted(p));
   p[2]=0;p[9]=4;Assert(!Quiescent(p)&&!ShouldStop(p));
   p[9]=0;p[10]=0;Assert(!BudgetCompleted(p)&&!ShouldStop(p));
   p=new byte[50];p[5]=1;p[10]=32;p[41]=2;p[22]=32;Assert(BudgetCompleted(p));p[22]=31;Assert(!BudgetCompleted(p));
   p=new byte[50];p[5]=1;p[10]=32;p[41]=1;p[42]=32;Assert(BudgetCompleted(p));p[42]=31;Assert(!BudgetCompleted(p));
   p=new byte[50];p[5]=1;p[10]=32;Assert(BudgetCompleted(p));
   p=new byte[50];Assert(Trace(p).Contains("No abort snapshot"));p[14]=255;Assert(Trace(p).Contains("No timebase acquisition"));p[14]=1;p[15]=2;p[16]=0;p[17]=1;Assert(Trace(p).Contains("stage=B")&&Trace(p).Contains("completed_previous_transfer=0"));p[15]=6;p[16]=1;p[17]=0;Assert(Trace(p).Contains("64us observation")); p=new byte[50];p[14]=129;p[15]=1;p[17]=255;Assert(Trace(p).Contains("first capture")&&Trace(p).Contains("-1"));p[14]=130;p[17]=2;Assert(Trace(p).Contains("second launch capture")&&Trace(p).Contains("2 ticks"));p[17]=127;Assert(Trace(p).Contains("invalid compare"));Console.WriteLine("PASS: 20 status/trace/stop-gating checks; no device access");return 0;
  }
  static void Print(byte[] p){
    Console.WriteLine("W97 dual G37/G35 bench | active={0} request={1} queued={2} fault={3} snapshot={4} compare={5} timebase={6} status={7}",p[2],p[3],p[4],p[5],p[6],p[7],p[8],p[9]);
    Console.WriteLine("frames={0} mode={1} clean_idle={2}",BitConverter.ToUInt32(p,10),p[19],CleanIdle(p)); Console.WriteLine(Outcome(p)); Console.WriteLine(Trace(p));
    if(p[41]==4){ Console.WriteLine("ABBA 37/35us pre-burst pattern counts");for(int g=0;g<2;g++){Console.Write(g==0?"G37: ":"G35: ");for(int i=0;i<8;i++)Console.Write(Convert.ToString(i,2).PadLeft(3,'0')+"="+p[22+g*8+i]+" ");Console.WriteLine();}}
    if(p[41]==2){Console.Write("Pre-burst GPIO 64/74/84 us pattern histogram: ");for(int i=0;i<8;i++)Console.Write(Convert.ToString(i,2).PadLeft(3,'0')+"="+p[22+i]+" ");Console.WriteLine();}
    if(p[41]==1)Console.WriteLine("MOTION before B/before burst LL={0} LH={1} HL={2} HH={3} (data-ready observation, not optical exposure)",BitConverter.ToUInt16(p,42),BitConverter.ToUInt16(p,44),BitConverter.ToUInt16(p,46),BitConverter.ToUInt16(p,48));
  }
  static byte[] WaitIdle(Orcus d){
    byte[] p=d.BenchStatus();
    for(int i=0;i<20&&ShouldStop(p);i++){Thread.Sleep(50);p=d.BenchStatus();}
    return p;
  }
  static int Main(string[] a){
   try{
    if(a.Length==1&&a[0]=="selftest")return Selftest(); if(a.Length!=1 || Array.IndexOf(new[]{"status","plain","sense37","sense35","probe37","probe35","abba","stop"},a[0])<0)throw new ArgumentException("GateBench97 status | plain | sense37 | sense35 | probe37 | probe35 | abba | stop");
    using(var d=new Orcus(false)){
      byte[] p=d.BenchStatus();Print(p);
      if(a[0]=="status")return 0;
      if(a[0]=="stop"){
       if(ShouldStop(p))d.BenchStatus(0);
      }else{
       if(!CleanIdle(p))throw new IOException("Experiment is not clean idle. Do not restart; inspect read-only status and recovery.");
       Console.WriteLine("32-frame opt-in experimental gate. No proven optical lock. Confirm by pressing Enter; other input cancels.");
       if(Console.ReadLine()!="")return 2;
       // Once only; no repeated start even after a lost reply.
       Exception armError=null;
       try{d.BenchStatus(a[0]=="sense37"?11:a[0]=="sense35"?13:a[0]=="probe37"?15:a[0]=="probe35"?17:a[0]=="abba"?19:1);}catch(Exception ex){armError=ex;}
       p=WaitIdle(d);
       if(ShouldStop(p)){d.BenchStatus(0);p=WaitIdle(d); }
       Print(p);
       if(armError!=null)throw new IOException("ARM result uncertain; final state shown above.",armError);
       return BudgetCompleted(p)?0:1;
      }
      p=WaitIdle(d);Print(p);return CleanIdle(p)||BudgetCompleted(p)?0:1;
    }
   }catch(Exception e){Console.Error.WriteLine(e.Message+" If recovery is unconfirmed, do not restart.");return 1;}
  }
 }
}




