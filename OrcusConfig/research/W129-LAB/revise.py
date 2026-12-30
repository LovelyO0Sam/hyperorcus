from pathlib import Path
def change(file,*pairs):
 p=Path(file);s=p.read_text('utf-8-sig')
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 p.write_text(s,'utf-8-sig')
change('Protocol.cs',('W118=0x0118','W118=0x0118,W127=0x0127'),(':"未知";',':schema==W127?"W127 / 0x0127":"未知";'),('||schema==W118;', '||schema==W118||schema==W127;'))
change('Check125.cs',('Check125','Check129'),('W125   有线功能验收','W129   有线 / 无线检查'),('static bool Match(string name){','''static bool radio;
 static bool Match(string name){
 if(radio)return name.StartsWith(@"\\\\?\\HID#VID_37B0&PID_0036&MI_00#",StringComparison.OrdinalIgnoreCase);
'''),('请只连接一只有线 ORCUS','同类设备不唯一'),('找不到有线 0042 MI_00','找不到所选 MI_00 输入接口'),
('  using(var w=new WiredGetTransport()){','  if(radio)return 0;\n  using(var w=new WiredGetTransport()){'),
(' readonly Label info=', ''' readonly ComboBox mode=new ComboBox{DropDownStyle=ComboBoxStyle.DropDownList,Dock=DockStyle.Top};
 bool Pause{get{return mode.SelectedIndex>=2;}}
 string Source{get{return radio?"接收器 0036（未读鼠标版本）":Protocol.Name(version);}}
 Recovery recovery;
 readonly Label info='''),
('开始 20 秒有线检查','开始 20 秒检查'),('new Size(640,360)','new Size(720,430)'),
('  info.Text="点击开始后', '''  Controls.Add(mode);
  mode.Items.AddRange(new object[]{"有线 · 移动及五键","无线 · 移动及五键","有线 · 停止与恢复","无线 · 停止与恢复"});
  mode.SelectedIndexChanged+=delegate{
   radio=(mode.SelectedIndex%2)==1;
   info.Text=(radio?"只统计接收器 0036。测试前拔掉鼠标数据线。":"只统计有线 0042，首尾核对版本。")+"\\n"+
    (Pause?"按提示画圈 5 秒，静止 10 秒，再画圈 5 秒。\\n只统计 Windows 收到的非零位移，不测传感器延迟。":"点击开始后'''),
('只统计有线 ORCUS 的 Windows 原始输入。','只统计所选设备的 Windows 原始输入。'),
('不自动刷写。";','不自动刷写。");\n  };mode.SelectedIndex=0;'),
('    start.Enabled=false;', '    start.Enabled=false;mode.Enabled=false;recovery=new Recovery();'),
('    Stop(Protocol.Name(version)+','    if(Pause)Stop(Source+"\\n"+recovery);else Stop(Source+'),
('start.Enabled=true;','mode.Enabled=true;start.Enabled=true;'),
('void RefreshCounts(){info.Text=Protocol.Name(version)+','''void RefreshCounts(){
   if(Pause){long ms=clock.ElapsedMilliseconds;
    info.Text=Source+"\\n\\n"+(ms<5000?"请连续画圈":ms<15000?"请停止移动，保持静止":"请恢复画圈")+"    "+Math.Max(0,((ms<5000?5000:ms<15000?15000:20000)-ms+999)/1000)+" 秒\\n\\n"+recovery.Count+" 个非零位移包";return;}
   info.Text=Source+'''),
('     else trial.Add(Marshal.ReadInt32(buffer,h+12),Marshal.ReadInt32(buffer,h+16),Marshal.ReadInt16(buffer,h+4));','''     else {
      int x=Marshal.ReadInt32(buffer,h+12),y=Marshal.ReadInt32(buffer,h+16);
      if(Pause){if(x!=0||y!=0)recovery.Add(clock.ElapsedTicks);}
      else trial.Add(x,y,Marshal.ReadInt16(buffer,h+4));
     }'''),
('    Console.WriteLine("offline OK");','''    radio=true;if(Match(p)||!Match(p.Replace("0042","0036")))return 7;
    Recovery.Test(); Console.WriteLine("offline OK");'''),
('   if(args.Length!=0)return 7;', '''   if(args.Length==1&&args[0]=="--receiver"){radio=true;Find();Console.WriteLine("0036 MI_00 present only");return 0;}
   if(args.Length!=0)return 7;'''))
change('build.ps1',('Check125','Check129'),('Check129.cs','Check129.cs Recovery.cs'))
Path('Check129.cs').write_bytes(Path('Check125.cs').read_bytes())
