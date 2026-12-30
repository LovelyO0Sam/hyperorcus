from pathlib import Path
for p in [*Path('.').glob('*.cs'),Path('build.ps1')]:
 s=p.read_text('utf-8-sig').replace('Factory126','Factory128').replace('Factory 126','Factory 128').replace('W112 / W118','W112 / W118 / W127').replace('W112/W118','W112/W118/W127')
 if p.name=='FactoryProtocol.cs':
  s=s.replace('internal static class FactoryWire','internal sealed class UnsupportedSetting:IOException { internal UnsupportedSetting():base("Factory command refused"){} }\ninternal static class FactoryWire').replace('W118=0x0118;','W118=0x0118,W127=0x0127;').replace('||s==W118;','||s==W118||s==W127;').replace(':"Unknown";',':s==W127?"W127 / 0x0127":"Unknown";')
  s=s.replace('Check(a[p]!=0xa2&&a[p]!=0xa3,"Factory command refused");','if(a[p]==0xa2||a[p]==0xa3)throw new UnsupportedSetting();')
  a=s.index('    int OptionalSensor()');b=s.index('    internal FactoryState Read(',a)
  s=s[:a]+'''    int OptionalSensor(){
        try{var d=Call(1,0x8f,1);FactoryWire.Check(d.Length==1||d.Length==2,"Sensor response malformed");return d[0];}
        catch(UnsupportedSetting){return -1;}
    }
    int OptionalSleep(byte p){
        try{var d=Call(0,0x87,3,p);FactoryWire.Check(d.Length==3&&d[0]==p,"Sleep profile or length mismatch");return 256*d[1]+d[2];}
        catch(UnsupportedSetting){return -1;}
    }
    int OptionalSpeed(byte p){
        try{var d=Call(0,0x9a,3,p);FactoryWire.Check(d.Length==3&&d[0]==p&&d[1]<=1&&d[2]<=1,"Speed profile or flags malformed");return d[1]+2*d[2];}
        catch(UnsupportedSetting){return -1;}
    }
'''+s[b:]
  s=s.replace('int Schema,Profile,Rate,Lod','int Schema,Profile,Rate,RawRate,Lod').replace('&&Rate==s.Rate','&&RawRate==s.RawRate&&Rate==s.Rate').replace('expected.Rate=after.Rate;', 'expected.RawRate=after.RawRate;expected.Rate=after.Rate;').replace('Rate=FactoryWire.Rate(PByte(p,0x80))','RawRate=PByte(p,0x80)').replace('        var d=Call(1,0x81','        s.Rate=FactoryWire.Rate((byte)s.RawRate);\n        var d=Call(1,0x81')
 if p.name=='FactoryTests.cs':
  s=s.replace('schema==FactoryWire.W118?', 'schema==FactoryWire.W127?"W127-mock.bin":schema==FactoryWire.W118?').replace('FactoryWire.W112,FactoryWire.W118}', 'FactoryWire.W112,FactoryWire.W118,FactoryWire.W127}').replace('bool IsSet,Drift;', 'bool IsSet,Drift,WrongSleep,SensorIo,CorruptSpeed;')
  s=s.replace('if(g==1&&c==0x8f){','if(g==1&&c==0x8f){if(SensorIo)throw new IOException("sensor read failed");').replace('if(g==0&&c==0x87){','if(g==0&&c==0x87){if(WrongSleep)p=0;').replace('if(g==0&&c==0x9a){','if(g==0&&c==0x9a){if(CorruptSpeed){response=Ack(q,p,0,2);return;}')
  s=s.replace('            var mixed=', '''            foreach(var bad in new[]{new FactoryMock(schema){SensorIo=true},new FactoryMock(schema){CorruptSpeed=true},new FactoryMock(schema){WrongSleep=true}}){
                Refuse(()=>Session(bad).Read(),"optional corruption must abort");
                Assert(bad.Writes==0,"no writes after corrupt optional read");
            }
            var alt=new FactoryMock(schema){Rate=1};var altSession=Session(alt);var old=altSession.Read();alt.Rate=16;
            Refuse(()=>altSession.Change(old,"stage",1),"different raw rate with same display");
            Assert(alt.Writes==0,"rate drift must not write");
            var mixed=''')
 p.write_text(s,'utf-8-sig')
p=Path('native_differential.py')
s=p.read_text().replace('W112/W118 release','W112/W118/W127').replace('paths={"stock":','paths={"W127":LAB.parent/"W127-LAB/W127-OFFLINE.hex","stock":').replace('expected={"stock":','expected={"W127":"2cdb7c5491bc9d338e6f2b104dc23b9740a6603f993b9c7a4e6bb1d3053c03ff","stock":').replace('compared_images=3,total_transactions=3','compared_images=4,total_transactions=4')
p.write_text(s)
