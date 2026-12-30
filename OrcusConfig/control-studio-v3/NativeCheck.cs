#if !EMULATE
#error Test requires simulated config transport.
#endif
using System;
using System.Linq;
using System.IO;
using System.Windows.Forms;

namespace OrcusConfig {
internal sealed class NativeMockDevice {
    internal int Profile=2,Rate=64,Lod=0x87,Stage=2,Angle=0,Sleep=300,Sensor=4,Writes,Speed,PairQueries;
    internal int[] X={400,800,1600},Y={400,800,1600};
    internal bool[] Flags={false,false,false,false,false,false};
    internal bool Reject,IgnoreStage,BadPair,BadVersion,WrongTarget;
    int calls;
    byte[] Ack(byte[] q,params byte[] d){
        byte[] a=new byte[65];int p=++calls%2;
        a[p]=0xa1;a[p+2]=(byte)(WrongTarget?3:q[3]);a[p+3]=(byte)d.Length;a[p+4]=q[5];a[p+5]=q[6];Array.Copy(d,0,a,p+6,d.Length);
        return a;
    }
    internal byte[] Send(byte[] q){
        if(q.Length!=65 || q[3]>2 || q[0]!=0)throw new Exception("wrong native packet");
        byte g=q[5],c=q[6],p=q[7];
        if(Reject){byte[] err=Ack(q);err[err[0]==0?1:0]=0xa2;return err;}
        if(q[3]==1&&g==0&&c==0x8b){PairQueries++;return Ack(q,2,0,0x37,0xb0,0,(byte)(BadPair?0x48:0x42));}
        if((q[3]==0||q[3]==2)&&g==0&&c==0x81)return Ack(q,0,0,1,(byte)(BadVersion?8:9));
        if(q[3]==2&&g==0&&c==0x83)return Ack(q,0,80);
        if(q[3]!=2)throw new Exception("unexpected receiver command");
        if(g==0&&c==0x85)return Ack(q,(byte)Profile);
        if(g==1&&c==0x8f)return Ack(q,(byte)Sensor,0);
        if(g==0&&c==5){Profile=p;Writes++;return Ack(q,p);}
        if(p!=Profile)throw new Exception("unselected profile");
        if(g==0&&c==0x9a)return Ack(q,p,(byte)(Speed&1),(byte)(Speed>>1));
        if(g==0&&c==0x87)return Ack(q,p,(byte)(Sleep>>8),(byte)Sleep);
        if(g==1&&c==0x80)return Ack(q,p,(byte)Rate);
        if(g==1&&c==0x88)return Ack(q,p,(byte)Lod);
        if(g==1&&c==0x82)return Ack(q,p,(byte)Stage);
        if(g==1&&c==0x81){
            if(q[4]!=10||q[8]!=6)throw new Exception("wrong get dpi envelope");
            byte[] d=new byte[2+X.Length*4];d[0]=p;d[1]=(byte)X.Length;
            for(int i=0;i<X.Length;i++){d[2+i*4]=(byte)(X[i]>>8);d[3+i*4]=(byte)X[i];d[4+i*4]=(byte)(Y[i]>>8);d[5+i*4]=(byte)Y[i];}
            return Ack(q,d);
        }
        if(g==1&&c==0x94)return Ack(q,p,unchecked((byte)Angle));
        int flag=Array.IndexOf(Orcus.NativeFlagOps,(byte)(c-0x80));
        if(g==1&&c>=0x80&&flag>=0)return Ack(q,p,(byte)(Flags[flag]?1:0));
        Writes++;
        if(g==1&&c==0)Rate=q[8];
        else if(g==1&&c==8)Lod=q[8];
        else if(g==1&&c==2){if(!IgnoreStage)Stage=q[8];}
        else if(g==1&&c==1){
            if(q[4]!=26||q[8]!=X.Length)throw new Exception("dpi count changed");
            for(int i=0;i<X.Length;i++){X[i]=q[9+i*4]*256+q[10+i*4];Y[i]=q[11+i*4]*256+q[12+i*4];}
        }else if(g==1&&c==20)Angle=(sbyte)q[8];
        else if(g==0&&c==7)Sleep=q[8]*256+q[9];
        else if(g==0&&c==26)Speed=q[8]|(q[9]<<1);
        else if(g==0&&c==13){Rate=1;Lod=1;Stage=2;Angle=0;Sleep=600;Flags=new bool[6];Speed=0;X=new[]{400,800,1600};Y=(int[])X.Clone();}
        else{
            int i=Array.IndexOf(Orcus.NativeFlagOps,c);if(g!=1||i<0)throw new Exception("unapproved command");Flags[i]=q[8]==1;
        }
        return Ack(q,p,q[8]);
    }
}
internal static class NativeCheck{
    static int count;
    static void Check(bool b,string text){if(!b)throw new Exception(text);count++;Console.WriteLine("PASS "+text);}
    static void Refuse(Action action,string label){bool bad=false;try{action();}catch(IOException){bad=true;}Check(bad,label);}
    [STAThread]static int Main(){
        try{
            var m=new NativeMockDevice();Orcus.NativeMock=m.Send;
            using(var o=new Orcus()){
                var s=o.ReadNative();
                Check(s.Profile==2&&s.Poll==4000&&s.Lod==0x87&&s.Stage==2&&s.X[1]==800&&s.Sensor==4,"read selected factory profile (no write)");
                Check(m.Writes==0,"initial view read-only");
                foreach(int rate in Orcus.NativeRates)s=o.NativeChange(s,"rate",rate);
                Check(s.Poll==8000&&m.Writes==5&&s.X.SequenceEqual(new[]{400,800,1600}),"five supported wired rates round-trip");
                foreach(byte lod in Orcus.NativeLodCodes)s=o.NativeChange(s,"lod",lod);
                Check(s.Lod==0x17&&m.Writes==10,"all five LOD codes round-trip");
                Refuse(()=>o.NativeChange(s,"rate",125),"unsupported ORCUS wired rate refused");
                Refuse(()=>o.NativeChange(s,"lod",2),"unproven LOD code refused");
                Refuse(()=>o.NativeChange(s,"stage",5),"unavailable DPI stage refused");
                Refuse(()=>o.NativeChange(s,"dpi",0,new[]{800},new[]{800}),"changing DPI count refused");
                Refuse(()=>o.NativeChange(s,"dpi",0,new[]{400,900,1600},new[]{400,800,1600}),"separate XY requires switch");
                s=o.NativeChange(s,"dpi",0,new[]{400,1000,1600},new[]{400,1000,1600});
                Check(s.X[1]==1000&&s.Y[1]==1000&&s.Stage==2,"DPI edit preserves active stage and count");
                s=o.NativeChange(s,"f4",1);s=o.NativeChange(s,"dpi",0,new[]{400,1100,1600},new[]{400,990,1600});
                Check(s.X[1]==1100&&s.Y[1]==990,"independent XY verified");
                s=o.NativeChange(s,"stage",3);Check(s.Stage==3,"active stage only");
                foreach(int i in new[]{0,1,2,3,5})s=o.NativeChange(s,"f"+i,1);
                Check(s.Flags.All(z=>z),"six independent native feature flags");
                s=o.NativeChange(s,"speed",3);Check(s.Speed==3,"two native rapid-trigger slots round-trip");
                s=o.NativeChange(s,"profile",3);Check(s.Profile==3,"active factory profile switch verified");
                s=o.NativeChange(s,"angle",-30);Check(s.Angle==-30,"signed angle encoding");
                s=o.NativeChange(s,"sleep",1200);Check(s.Sleep==1200,"sleep seconds big endian");
                m.Stage=2;int before=m.Writes;Refuse(()=>o.NativeChange(s,"rate",1000),"external state change aborts");
                Check(m.Writes==before,"stale profile prevented write");
                s=o.ReadNative();m.IgnoreStage=true;Refuse(()=>o.NativeChange(s,"stage",1),"readback discrepancy refused");m.IgnoreStage=false;
                s=o.ReadNative();m.Sensor=2;var other=o.ReadNative();Refuse(()=>o.NativeChange(other,"lod",0x13),"other sensor-model LOD disabled");
                m.Sensor=4;s=o.ReadNative();s=o.NativeChange(s,"reset",0);
                Check(s.Poll==1000&&s.Lod==1&&s.Stage==2&&!s.Flags.Any(z=>z),"factory reset refreshes actual model state");
                m.Reject=true;Refuse(()=>o.ReadNative(),"negative response is a hard failure");m.Reject=false;
            }
            var relay=new NativeMockDevice();Orcus.NativeMock=relay.Send;
            using(var o=new Orcus(true)){
                var s=o.ReadNative();
                Check(s.ViaReceiver && relay.PairQueries==2 && relay.Writes==0,"receiver verifies paired target before and after read only");
                s=o.NativeChange(s,"rate",8000);Check(s.Poll==8000 && relay.Writes==1 && relay.PairQueries>=7,"receiver native write rechecks identity and readback");
                int n=relay.Writes;
                Refuse(()=>o.NativeChange(s,"rate",500),"receiver refuses wired-only rate");
                Refuse(()=>o.NativeChange(s,"reset",0),"receiver refuses full reset");
                Refuse(()=>o.Run(),"ZERO extension hard rejected by receiver transport");
                relay.BadPair=true;Refuse(()=>o.ReadNative(),"wrong paired mouse refused");
                Refuse(()=>o.NativeChange(s,"rate",1000),"paired identity drift stops write");
                Check(relay.Writes==n,"no extra receiver writes after rejected targets");
                relay.BadPair=false;relay.BadVersion=true;Refuse(()=>o.ReadNative(),"unknown receiver/mouse base version refused");
                relay.BadVersion=false;relay.WrongTarget=true;Refuse(()=>o.ReadNative(),"reply with wrong routing target refused");
            }
            byte[] req=Orcus.NativePacket(1,0x81,10,new byte[]{2,6});
            Check(req[3]==2&&req[4]==10&&req[5]==1&&req[6]==0x81&&req[7]==2&&req[8]==6,"official report framing");
            var bad=new byte[65];bad[1]=0xa1;bad[4]=2;bad[5]=1;bad[6]=0x82;
            Check(Orcus.NativeDecode(bad,1,0x81)==null,"unrelated stale ack rejected");
            bad[6]=0x81;bad[4]=59;Refuse(()=>Orcus.NativeDecode(bad,1,0x81),"malformed payload bounds checked");
            Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
            MainForm.NativeOfflineUiTest();
            Console.WriteLine("Native host tests "+count+" + UI checks");
            return 0;
        }catch(Exception e){Console.Error.WriteLine(e);return 1;}
    }
}
sealed partial class MainForm{
    internal static void NativeOfflineUiTest(){
        using(var f=new MainForm()){
            f.Opacity=0;f.Show();Application.DoEvents();
            f.ShowPage(12);
            if(f.nRate.Enabled||f.nLod.Enabled||f.nDpi.Enabled||f.nReset.Enabled||f.native!=null)
                throw new Exception("native writes enabled before connection");
            var m=new NativeMockDevice();Orcus.NativeMock=m.Send;
            using(var o=new Orcus())f.native=o.ReadNative();
            f.nativeStale=false;f.LoadNativeUi();
            if(!f.nRate.Enabled||!f.nDpi.Enabled||!f.nLod.Enabled||f.stagePick.SelectedIndex!=1||f.dpiX[1].Value!=800||f.dpiX[4].Enabled)
                throw new Exception("native actual controls not bound/availability mismatch");
            f.ShowPage(13);
            if(!f.nFlagWrites.All(x=>x.Enabled)||!f.nReset.Enabled)throw new Exception("native flags unavailable");
            f.nativeStale=true;f.RenderNative();
            if(f.nFlagWrites.Any(x=>x.Enabled)||f.nReset.Enabled||f.nDpi.Enabled)throw new Exception("stale gating failed");
            f.linkPick.SelectedIndex=1;
            using(var o=new Orcus(true))f.native=o.ReadNative();
            f.nativeStale=false;f.LoadNativeUi();f.Render();
            if(f.nReset.Enabled||f.regRead.Enabled||f.apply.Enabled||!f.nRate.Enabled)throw new Exception("receiver UI isolation");
            f.pollPick.SelectedIndex=0;
            if(f.nRate.Enabled)throw new Exception("receiver 500Hz enabled");
            f.linkPick.SelectedIndex=0;
            if(f.native!=null||f.nRate.Enabled)throw new Exception("connection switch did not invalidate snapshots");
            var sample=new Orcus.State{Sensor=new byte[42]};sample.Sensor[35]=0xce;
            if(RegValue(sample,35,false)!="CE"||RegValue(sample,35,true)!="—"||RegValue(sample,42,false)!="—")
                throw new Exception("register whitelist stale and length guard");
            Console.WriteLine("PASS native and receiver UI pages, target change, register whitelist and stale gates");
        }
    }
}
}