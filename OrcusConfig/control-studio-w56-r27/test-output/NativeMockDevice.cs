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

}
