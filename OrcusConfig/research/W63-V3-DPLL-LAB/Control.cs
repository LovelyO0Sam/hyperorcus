using System;
namespace OrcusConfig {
 internal partial class Orcus {
  public byte[] Session(int op,int lead=3) {
   Check(op==-1 || op==0 || op==1 || op==2 || (op>=11&&op<=16) || (op>=40&&op<=96),"Invalid session operation.");
   Check(lead>=0 && lead<=5,"Invalid lead.");
   if (ViaReceiver) CheckRelay();
   var p=NativeCall(1,0x96,2,0,0x56);
   Validate(p);
   if (op<0) return p;
   if (op>0) {
    Check(p[18]>=52||p[9]!=4,"Recovery state ambiguous. Stop and verify before enabling.");
    Check(p[2]==0 && p[3]==0 && p[4]==0 && p[5]==0 && p[6]==0 && p[7]==0 && p[8]==0,
       "Disable and verify idle first.");
    Check((op==1||op==11||op==13||op==15)!=ViaReceiver,"Wrong transport");
   }
   p=op>=2 ? NativeCall(1,0x16,4,0,0x56,(byte)op,(byte)lead) : NativeCall(1,0x16,3,0,0x56,(byte)op);
   Validate(p);
   return p;
  }
  static void Validate(byte[] p) {
   Check(p.Length==50 && p[0]==0 && p[1]==0x56 && (p[18]>=49&&p[18]<=63),"W49鈥揥63 firmware not confirmed.");
  }
 }
 internal class Control {
  static int Main(string[] a) {
   int op=a.Length>=2 ? Array.IndexOf(new string[]{"off","wired","observe","pll","status","sense","probe","track"},a[1]) : -1;
   int target=64,lead=3;
   if(op<0 || (a.Length!=2 && ((a.Length!=3 && a.Length!=4) || op!=3 || !int.TryParse(a[2],out target) || target<40 || target>96 || (a.Length==4 && (!int.TryParse(a[3],out lead) || lead<0 || lead>5)))) || (a[0]!="usb" && a[0]!="rf") || (op==1 && a[0]!="usb") || ((op==2||op==3)&&a[0]!="rf")) {
    Console.WriteLine("W63-Control usb status|sense|probe|track|wired|off  OR  W63-Control rf status|sense|probe|track|observe|pll [40..96 [0..5]]|off");return 2;
   }
   try {
    using(var dev=new Orcus(a[0]=="rf")){
     var p=dev.Session(op==4?-1:op>=5?(a[0]=="rf"?12:11)+2*(op-5):op==3?target:op,lead);
     Console.WriteLine("active={0} request={1} queued={2} fault={3} snapshot={4} compare={5} timebase={6} status={7}",
        p[2],p[3],p[4],p[5],p[6],p[7],p[8],p[9]);
     Console.WriteLine("cycles={0} exits={1} mode={2} phase_us={3} fresh={4} observations={5} longer={6} shorter={7} error_sum={8} target_us={9} source={10} slot_error_us={11} outliers={12} lead_us={13}",
        BitConverter.ToUInt32(p,10),BitConverter.ToUInt32(p,14),p[19],p[20],p[21],BitConverter.ToUInt32(p,22),
        BitConverter.ToUInt32(p,26),BitConverter.ToUInt32(p,30),BitConverter.ToInt16(p,34),p[36],p[37],unchecked((sbyte)p[38]),p[39],p[40]);
     if(p[41]==1)Console.WriteLine("P0.08 pre/post  LL={0} LH={1} HL={2} HH={3}",BitConverter.ToUInt16(p,42),BitConverter.ToUInt16(p,44),BitConverter.ToUInt16(p,46),BitConverter.ToUInt16(p,48));
     if(p[41]>=2)Console.WriteLine("detector={0} levels={1} streak={2} {3} budget_used={4}/4 U_state={5} fast={6} slow={7} flat={8} center_pending={9}",
       p[41]==2?"probe-two-write":"track-conditional",(p[42]>7?"invalid":Convert.ToString(p[42],2).PadLeft(3,'0')),p[43]<8?p[43]:0,(p[18]==63 && p[44]>=32 && (p[44]&31)<24 ? "cooldown="+(24-(p[44]&31)) : "vote_U="+(p[44]&31)),p[44]>>5,(p[45]==131?"restore due":p[45]==132?"restore claimed":p[45]==133?"restore U END":p[45]==134?"restore close END":p[45]==128?"writing":p[45]==129?"closing gate":p[45]==130?"sequence END verified":p[45].ToString()),BitConverter.ToUInt16(p,46),BitConverter.ToUInt16(p,48),p[43]>>4,p[43]==15?1:0);
     if(p[41]==2||op==6) Console.WriteLine("Probe: nominal two-write observation only; do not use its votes as Track calibration.");
     if(op!=4) Console.WriteLine("Request accepted. Recheck status after the worker runs.");
     return 0;
    }
   } catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
  }
 }
}

