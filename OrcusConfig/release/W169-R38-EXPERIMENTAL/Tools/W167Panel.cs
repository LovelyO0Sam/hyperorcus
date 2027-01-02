using System;
using System.IO;
using System.Linq;
using System.Drawing;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;
using System.Collections.Generic;
using System.Security.Cryptography;
namespace OrcusConfig {
internal partial class Orcus {
 internal static byte[] Request167(uint nonce,bool set,int page){
  if(nonce==0)throw new ArgumentException();
  var q=new byte[65];q[4]=8;q[5]=1;q[6]=(byte)(set?0x16:0x96);q[8]=0x7a;
  Buffer.BlockCopy(BitConverter.GetBytes(nonce),0,q,9,4);
  int magic=set?(page==8?0x7f58:0x7f59):(0x7f50+page);
  q[13]=(byte)(magic&255);q[14]=(byte)((magic>>8)&255);
  return q;
 }
 internal Snapshot167 Decode167(byte[] a,uint nonce,bool set,int page){
  if(a==null||a.Length!=65||nonce==0)throw new IOException("HID frame length");
  var q=Request167(nonce,set,page);int want=set?10:58;
  for(int s=0;s<=1;s++){
   if(a[s]!=0xa0&&a[s]!=0xa1)continue;
   if(a[s+3]!=want||a[s+5]!=q[6]||a[s+7]!=0x7a)continue;
   if(BitConverter.ToUInt32(a,s+8)!=nonce||a[s+12]!=q[13]||a[s+13]!=q[14])continue;
   if(BitConverter.ToUInt16(a,s+14)!=0x0166)throw new IOException("unexpected schema");
   var w=new uint[12];Buffer.BlockCopy(a,s+16,w,0,48);
   return new Snapshot167{W=w,Set=set,Page=page,Raw=BitConverter.ToString(a).Replace("-",""),Utc=DateTime.UtcNow.ToString("o")};
  }
  return null;
 }
 internal Snapshot167 Once167(bool set,int page){
#if EMULATE
  throw new Exception("offline only");
#else
  if(ViaReceiver)throw new IOException("wired 37B0:0042 only");
  uint n=0;using(var rng=RandomNumberGenerator.Create()){var b=new byte[4];while(n==0){rng.GetBytes(b);n=BitConverter.ToUInt32(b,0);}}
  var q=Request167(n,set,page);Check(HidD_SetFeature(handle,q,65),"set feature failed");
  for(int i=0;i<10;i++){Thread.Sleep(30);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"get feature failed");var s=Decode167(a,n,set,page);if(s!=null)return s;}
  throw new IOException("response timeout; command is not repeated automatically");
#endif
 }
}
internal class Snapshot167 {
 internal uint[] W;internal string Raw,Utc;internal bool Set;internal int Page;
 static string Pin(uint v){if((v&0x80000000)!=0)return "disconnected";return "P"+((v>>5)&15)+"."+(v&31);}
 static string Ch(uint v){if((v&0x80000000)==0)return "-";return "CH"+(v&255);}
 internal string Describe(){
  var w=W;
  if(Page==0&&!Set){
   uint t=w[1];
   return String.Format("DPPIC133 CHEN = 0x{0:X2}\n\n"+
    "TIMER131 PRESCALER={1} BITMODE={2} SHORTS=0x{3:X} CC0..5={4}/{5}/{6}/{7}/{8}/{9}\n"+
    "TIMER131 PUB0=CH{10} SUB0=CH{11} PUB4=CH{12} SUB1=CH{13}\n\n"+
    "SPIM130 ENABLE={14} PRESCALER={15} CONFIG=0x{16:X} CSNPOL={17}\n"+
    "PSEL.CSN={18} CSNDUR={19} SCK/MOSI/MISO={20}/{21}/{22}\n"+
    "SUBSCRIBE_START={23} PUBLISH_END={24}\nGPIO P0.07 PIN_CNF=0x{25:X4} OUT7={26}",
    w[0]&255,t&255,(t>>8)&255,(t>>16)&0xffff,w[2]&0xffff,w[2]>>16,w[3]&0xffff,w[3]>>16,w[4]&0xffff,w[4]>>16,
    w[5]&255,(w[5]>>8)&255,(w[5]>>16)&255,(w[5]>>24)&255,w[6]&255,(w[6]>>8)&255,(w[6]>>16)&255,(w[6]>>24)&255,
    Pin(w[7]),w[8]&255,(w[8]>>8)&255,(w[8]>>16)&255,(w[8]>>24)&255,Ch(w[9]),Ch(w[10]),w[11]&0xffff,(w[11]>>16)&1);
  }
  if(Page==1&&!Set){
   uint flags=w[5];
   return String.Format("UICR PERIPHCONF enable=0x{0:X8} address=0x{1:X8} max=0x{2:X}\n"+
    "IronSide boot report magic=0x{3:X8} version=0x{4:X8}\nFNV-1a(first 174)=0x{5:X8}\n"+
    "extra entries={6} slot174_is_DPPIC133_CH0={7} read_fault={8}\nslot174..177=0x{9:X8} 0x{10:X8} 0x{11:X8} 0x{12:X8}",
    w[0],w[1],w[2],w[3],w[4],w[6],flags&255,(flags>>8)&1,(flags>>16)&1,w[8],w[9],w[10],w[11]);
  }
  if(Page==2&&!Set){
   string bits="";for(int i=0;i<8;i++)if(((w[1]>>i)&1)!=0)bits+="CH"+i+" ";
   return String.Format("DPPIC133 CHEN probe (self restoring)\nbefore=0x{0:X2} after_set=0x{1:X2} after_clear=0x{2:X2}\nchannels={3}",
    w[0],w[1],w[2],bits==""?"none":bits);
  }
  if(Page==3&&!Set){
   uint st=w[0];
   return String.Format("bench mode={0} phase={1} mask=0x{2:X2} status=0x{3:X2}\nframes={4} errors={5} last=0x{6:X8}\n"+
    "endpoints START={7} SUSPEND={8} RESUME={9}\nRX={10:X8} {11:X8} {12:X8} {13:X8}",
    st&255,(st>>8)&255,(st>>16)&255,(st>>24)&255,w[1],w[2],w[3],Ch(w[4]),Ch(w[5]),Ch(w[6]),w[7],w[8],w[9],w[10]);
  }
  return String.Format("SET page={0} acknowledged W={1:X8} {2:X8} {3:X8} {4:X8}",Page,w[0],w[1],w[2],w[3]);
 }
}
internal class Panel167:Form {
 Label data,status;Button snap,grant,probe,stats,arm,stop,save;readonly List<string> log=new List<string>();bool pending;
 Button Make(string name,int x,int w,EventHandler f){var b=new Button{Text=name,Location=new Point(x,96),Size=new Size(w,38)};b.Click+=f;Controls.Add(b);return b;}
 protected override void OnFormClosing(FormClosingEventArgs e){if(pending&&e.CloseReason==CloseReason.UserClosing){e.Cancel=true;status.Text="waiting for device response";}base.OnFormClosing(e);}
 internal Panel167(){
  Text="ORCUS W167 Hardware FrameSync Diagnostics";ClientSize=new Size(900,560);Font=new Font("Microsoft YaHei UI",10);StartPosition=FormStartPosition.CenterScreen;
  BackColor=Color.FromArgb(19,26,36);ForeColor=Color.White;
  Controls.Add(new Label{Text="ORCUS ZERO / W167 hardware trigger prototype",Location=new Point(24,16),Size=new Size(850,30),ForeColor=Color.Turquoise,Font=new Font(Font,FontStyle.Bold)});
  Controls.Add(new Label{Text="Wired 37B0:0042 only. Read snapshot/grant first; probe/arm require confirmation.",Location=new Point(24,48),Size=new Size(850,30)});
  snap=Make("Snapshot",24,120,async(s,e)=>await Run(false,0,"snapshot"));grant=Make("Grant info",150,120,async(s,e)=>await Run(false,1,"grant"));
  probe=Make("DPPIC probe",276,130,async(s,e)=>await Run(false,2,"probe"));stats=Make("Stats",412,100,async(s,e)=>await Run(false,3,"stats"));
  arm=Make("Arm hardware",520,140,async(s,e)=>await Run(true,8,"arm"));stop=Make("Stop/restore",666,140,async(s,e)=>await Run(true,9,"stop"));
  save=Make("Save CSV",812,70,Save);
  data=new Label{Location=new Point(24,150),Size=new Size(850,360),Text="Read snapshot first.",BackColor=Color.FromArgb(33,43,56),Padding=new Padding(12),ForeColor=Color.White};Controls.Add(data);
  status=new Label{Location=new Point(24,520),Size=new Size(850,30),ForeColor=Color.Turquoise,Text="idle"};Controls.Add(status);
 }
 async Task Run(bool set,int page,string label){
  if(pending)return;pending=true;snap.Enabled=grant.Enabled=probe.Enabled=stats.Enabled=arm.Enabled=stop.Enabled=save.Enabled=false;
  try{
   if(page==2&&MessageBox.Show(this,"Write DPPIC133 CHENSET=0xFF then CHENCLR=0xFF?","W167",MessageBoxButtons.YesNo,MessageBoxIcon.Warning)!=DialogResult.Yes)return;
   if(page==8&&MessageBox.Show(this,"Take over TIMER131/DPPIC133/SPIM130 with hardware CS P0.07 and send 8 MHz sequence? Requires >=3 granted DPPIC133 channels. May stall sensor.","W167",MessageBoxButtons.YesNo,MessageBoxIcon.Warning)!=DialogResult.Yes)return;
   Snapshot167 a=await Task.Run(()=>{using(var d=new Orcus(false))return d.Once167(set,page);});
   log.Add(a.Utc+","+label+","+a.Raw);data.Text=a.Describe();status.Text="ack: "+label;
   if(page==8||page==9){await Task.Delay(50);var b=await Task.Run(()=>{using(var d=new Orcus(false))return d.Once167(false,3);});log.Add(b.Utc+",stats,"+b.Raw);data.Text=a.Describe()+"\n\n"+b.Describe();}
  }catch(Exception ex){data.Text="No confirmed state; old reading cleared.";status.Text=ex.Message;}
  finally{pending=false;snap.Enabled=grant.Enabled=probe.Enabled=stats.Enabled=arm.Enabled=stop.Enabled=save.Enabled=true;}
 }
 void Save(object sender,EventArgs e){using(var d=new SaveFileDialog{FileName="W167-"+DateTime.Now.ToString("yyyyMMdd-HHmmss")+".csv",Filter="CSV|*.csv"})if(d.ShowDialog()==DialogResult.OK)File.WriteAllLines(d.FileName,new[]{"host_utc,action,report_hex"}.Concat(log),Encoding.UTF8);}
 [STAThread] static void Main(){Application.EnableVisualStyles();Application.Run(new Panel167());}
}
}
