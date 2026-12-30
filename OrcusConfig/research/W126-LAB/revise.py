from pathlib import Path
def edit(name,*pairs):
 p=Path(name)
 s=p.read_text('utf-8-sig')
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 p.write_text(s,'utf-8-sig')
edit('FactoryProtocol.cs',('    internal bool Same(','''    internal bool OnlyRequestedChange(FactoryState after,string field){
        if(field=="profile")return Sensor==after.Sensor;
        var expected=(FactoryState)MemberwiseClone();
        expected.Flags=(bool[])Flags.Clone();
        switch(field){
            case "stage":expected.Stage=after.Stage;break;
            case "rate":expected.Rate=after.Rate;break;
            case "lod":expected.Lod=after.Lod;break;
            case "sleep":expected.Sleep=after.Sleep;break;
            case "speed":expected.Speed=after.Speed;break;
            case "angle":expected.Angle=after.Angle;break;
            case "dpi":expected.X=after.X;expected.Y=after.Y;break;
            default:int i=field[1]-'0';expected.Flags[i]=after.Flags[i];break;
        }
        return expected.Same(after);
    }
    internal bool Same('''),('if(field=="dpi")FactoryWire.Check(after.Stage==before.Stage,"Active DPI stage changed; do not retry");','FactoryWire.Check(before.OnlyRequestedChange(after,field),"其他读回字段发生变化，请重新读取并检查。");'))
edit('FactoryForm.cs',('Factory Config |','Factory 126 |'),('y[row].Value=x[row].Value;};','y[row].Value=x[row].Value;Render();};\n            y[i].ValueChanged+=(s,e)=>Render();'),
('dpiWrite.Enabled=ok;','''bool valid=ok;
        if(ok)for(int j=0;j<state.X.Length;j++)
            valid &= x[j].Value>=50 && y[j].Value>=50 && (state.Flags[4]||x[j].Value==y[j].Value);
        dpiWrite.Enabled=valid;'''),
('        dpiNote.Text=state==null?', '        dpiNote.Text=ok&&!valid?"请检查各档 DPI（50–50000），未分离时 X/Y 须相同。":state==null?'),
('        if(MessageBox.Show(this,description','''        if(field=="dpi")description+="\\n"+string.Join("    ",xx.Select((v,i)=>(i+1)+" 档 "+v+" × "+yy[i]));
        if(MessageBox.Show(this,description'''),
('            f.state=null;f.Render();','''            f.x[0].Value=49;
            if(f.dpiWrite.Enabled||f.y[0].Value!=49)throw new Exception("Invalid DPI draft");
            f.x[0].Value=50;
            if(!f.dpiWrite.Enabled||f.y[0].Value!=50)throw new Exception("Valid DPI draft");
            f.state.Flags[4]=true;f.Render();f.y[0].Value=1;
            if(f.dpiWrite.Enabled)throw new Exception("Independent Y range");
            f.state=null;f.Render();'''))
edit('FactoryTests.cs',('internal bool IsSet;', 'internal bool IsSet,Drift;'),('if(OtherSchemaAfterWrite)', 'if(Drift)Stage=1;\n        if(OtherSchemaAfterWrite)'),('            var m=new FactoryMock(schema);var f=Session(m);var s=f.Read();','''            var mixed=new FactoryMock(schema){Drift=true};var session=Session(mixed);var snapshot=session.Read();
            Refuse(()=>session.Change(snapshot,"rate",2000),"unexpected active stage change");
            Assert(mixed.Writes==1,"no retry after unrelated change");
            var m=new FactoryMock(schema);var f=Session(m);var s=f.Read();'''))
for p in [*Path('.').glob('*.cs'),Path('build.ps1')]:edit(p,('OrcusFactory123','OrcusFactory126'))
