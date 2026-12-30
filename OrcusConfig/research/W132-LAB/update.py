from pathlib import Path
for p in [*Path('.').glob('*.cs'),Path('build.ps1')]:
 s=p.read_text('utf-8-sig').replace('Factory128','Factory132').replace('Factory 128','Factory 132').replace('W112 / W118 / W127','W112 / W118 / W127 / W131').replace('W112/W118/W127','W112/W118/W127/W131')
 if p.name=='FactoryProtocol.cs':
  s=s.replace('W127=0x0127;','W127=0x0127,W131=0x0131;').replace('||s==W127;', '||s==W127||s==W131;').replace(':"Unknown";',':s==W131?"W131 / 0x0131":"Unknown";')
  s=s.replace('        FactoryWire.Check(before.OnlyRequestedChange','''        if(field=="rate")FactoryWire.Check(after.RawRate==data[1],"回报率显示相同，但原始码与本次请求不符。请重新读取。");
        FactoryWire.Check(before.OnlyRequestedChange''')
 if p.name=='FactoryTests.cs':
  s=s.replace('schema==FactoryWire.W127?', 'schema==FactoryWire.W131?"W131-mock.bin":schema==FactoryWire.W127?').replace('FactoryWire.W118,FactoryWire.W127}', 'FactoryWire.W118,FactoryWire.W127,FactoryWire.W131}').replace('bool IsSet,Drift,', 'bool IsSet,AltCode,Drift,').replace('if(Drift)Stage=1;', 'if(AltCode)Rate=16;\n        if(Drift)Stage=1;')
  s=s.replace('            var mixed=', '''            var alias=new FactoryMock(schema){AltCode=true};var altWire=Session(alias);var orig=altWire.Read();
            Refuse(()=>altWire.Change(orig,"rate",1000),"readback alias differs from actual request");
            Assert(alias.Writes==1,"rate mismatch never auto-retries");
            var mixed=''')
 if p.name=='FactoryForm.cs':
  s=s.replace('    async void ReadDevice(){','''    string OtherDrafts(string current){
        if(state==null)return "";
        var names=new List<string>();
        Action<string,string,bool> add=(id,name,changed)=>{if(changed&&id!=current)names.Add(name);};
        add("profile","配置档",profile.SelectedIndex+1!=state.Profile);
        add("rate","回报率",rate.SelectedIndex!=Array.IndexOf(FactoryWire.Rates,state.Rate));
        add("lod","LOD",lod.Enabled&&lod.SelectedIndex!=Array.IndexOf(FactoryWire.Lods,(byte)state.Lod));
        add("stage","活动档",stage.SelectedIndex+1!=state.Stage);
        add("dpi","DPI",Enumerable.Range(0,state.X.Length).Any(i=>x[i].Value!=state.X[i]||y[i].Value!=state.Y[i]));
        for(int i=0;i<6;i++)add("f"+i,flags[i].Text,flags[i].Checked!=state.Flags[i]);
        add("angle","角度",angle.Enabled&&angle.Value!=state.Angle);
        add("sleep","睡眠",sleep.Enabled&&sleep.SelectedIndex!=Array.IndexOf(FactoryWire.Sleeps,state.Sleep));
        add("speed","快触",speedWrite.Enabled&&((fastA.Checked?1:0)|(fastB.Checked?2:0))!=state.Speed);
        return string.Join("、",names);
    }
    async void ReadDevice(){''')
  s=s.replace('        state=null;busy=true;LoadState();','''        string dirty=OtherDrafts(null);
        if(dirty!=""&&MessageBox.Show(this,"重新读取会丢弃以下未应用的修改。\\n"+dirty+"\\n继续读取吗？","重新读取",MessageBoxButtons.OKCancel,MessageBoxIcon.Question,MessageBoxDefaultButton.Button2)!=DialogResult.OK)return;
        state=null;busy=true;LoadState();''')
  s=s.replace('        if(MessageBox.Show(this,description+', '''        string dirty=OtherDrafts(field);
        if(dirty!="")description+="\\n\\n继续会丢弃以下其他草稿。\\n"+dirty+"\\n确认仅应用所选项";
        if(MessageBox.Show(this,description+''').replace('MessageBoxButtons.OKCancel,MessageBoxIcon.Question)!=','MessageBoxButtons.OKCancel,MessageBoxIcon.Question,MessageBoxDefaultButton.Button2)!=')
  s=s.replace('            f.x[0].Value=49;', '''            if(f.OtherDrafts(null)!="")throw new Exception("clean UI marked dirty");
            f.x[0].Value=49;
            if(f.OtherDrafts("dpi")!=""||f.OtherDrafts("rate")!="DPI")throw new Exception("DPI draft warning");
            f.flags[2].Checked=!f.flags[2].Checked;
            if(f.OtherDrafts("dpi")!=f.flags[2].Text||f.OtherDrafts("f2")!="DPI")throw new Exception("flag draft warning");
            f.flags[2].Checked=!f.flags[2].Checked;''')
 p.write_text(s,'utf-8-sig')
p=Path('native_differential.py')
s=p.read_text().replace('W112/W118/W127','W112/W118/W127/W131').replace('paths={"W127":','paths={"W131":LAB.parent/"W131-LAB/W131-OFFLINE.hex","W127":').replace('expected={"W127":','expected={"W131":"42302a191bd6f21c95392bf4e329b5c2655195cf1c17134c302ebe325900811f","W127":').replace('compared_images=4,total_transactions=4','compared_images=5,total_transactions=5')
p.write_text(s)
