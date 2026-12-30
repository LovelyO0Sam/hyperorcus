from pathlib import Path
p=Path('Protocol.cs')
s=p.read_text('utf-8-sig').replace('W127=0x0127;', 'W127=0x0127,W131=0x0131;').replace('||schema==W127;','||schema==W127||schema==W131;').replace(':"未知";',':schema==W131?"W131 / 0x0131":"未知";')
p.write_text(s,'utf-8-sig')
p=Path('build.ps1');p.write_text(p.read_text().replace('129','133'))
s=Path('../W129-LAB/Check129.cs').read_text('utf-8-sig').replace('Check129','Check133').replace('W129','W133')
s=s.replace(' bool Pause{',''' bool Combined{get{return mode.SelectedIndex>=4;}}
 int Limit{get{return Combined?30000:20000;}}
 bool Pause{''')
s=s.replace('new Size(720,430)','new Size(760,490)').replace('"无线 · 停止与恢复"','"无线 · 停止与恢复","有线 · 综合检查","无线 · 综合检查"')
s=s.replace('   info.Text=(radio?', '''   start.Text="开始 "+(Limit/1000)+" 秒检查";
   info.Text=(radio?''').replace('(Pause?"按提示','(Combined?"前 10 秒画圈并依次按下松开五键。\\n再按提示画圈 5 秒、静止 10 秒、恢复画圈 5 秒。\\n仅测主机输入。":Pause?"按提示').replace('mode.SelectedIndex=2;', 'mode.SelectedIndex=4;')
s=s.replace('clock.ElapsedMilliseconds<20000','clock.ElapsedMilliseconds<Limit')
s=s.replace('if(Pause)Stop(Source+', '''if(Combined)Stop(Source+(trial.Pass?"   五键和移动通过":"   五键或移动不完整")+"\\n"+trial+"\\n\\n"+recovery);
    else if(Pause)Stop(Source+''')
s=s.replace('   if(Pause){long ms=clock.ElapsedMilliseconds;', '''   long ms=clock.ElapsedMilliseconds;
   if(Combined&&ms<10000){
    info.Text=Source+"\\n请画圈并按下松开五键    "+(10-ms/1000)+" 秒\\n\\n"+trial;return;
   }
   if(Combined)ms-=10000;
   if(Pause){''')
s=s.replace('      if(Pause){if(x!=0||y!=0)recovery.Add(clock.ElapsedTicks);}\n      else trial.Add(x,y,Marshal.ReadInt16(buffer,h+4));','''      long ticks=clock.ElapsedTicks;
      int flags=Marshal.ReadInt16(buffer,h+4);
      if(Combined&&ticks<10*Stopwatch.Frequency)trial.Add(x,y,flags);
      else if(Pause){
       if(x!=0||y!=0)recovery.Add(ticks-(Combined?10*Stopwatch.Frequency:0));
      }else trial.Add(x,y,flags);''')
assert 'ticks<10*Stopwatch.Frequency' in s
Path('Check133.cs').write_text(s,'utf-8-sig')
p=Path('Recovery.cs');s=p.read_text('utf-8-sig').replace('  int segment=-1;', '''  int segment=-1;
  int[] gaps=new int[2];
  int clustered,remaining;
''').replace('   if(segment==s)worst=Math.Max(worst,tick-previous);','''   if(segment==s){
    long delta=tick-previous;
    worst=Math.Max(worst,delta);
    if(delta*1000>=5*Stopwatch.Frequency){gaps[s]++;remaining=2;}
    else if(remaining>0){
     if(delta*1000000<=50*Stopwatch.Frequency){clustered++;remaining=0;}
     else remaining--;
    }
   }else remaining=0;''')
s=s.replace('    "\\n包含手部', '''    "\\n≥5 ms 间隔   前 "+gaps[0]+" / 后 "+gaps[1]+"     随后紧邻输入   "+clustered+
    "\\n包含手部''')
s=s.replace('   r=new Recovery();r.Add(7*t);', '''   r=new Recovery();r.Add(t);r.Add(t+t/100);r.Add(t+t/100+1);r.Add(16*t);
   if(r.gaps[0]!=1||r.gaps[1]!=0||r.clustered!=1)throw new Exception();
   r=new Recovery();r.Add(t);r.Add(t+t/100);r.Add(16*t);r.Add(16*t+1);
   if(r.clustered!=0)throw new Exception();
   r=new Recovery();r.Add(7*t);''')
p.write_text(s,'utf-8-sig')
