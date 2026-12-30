from optical import analyze
def feed(n=10002,drop=-1,extra=-1,pause=-1):
 for i in range(n):
  t=i*125+(500 if 0<=pause<=i else 0)
  yield dict(time_us=t,event='sof')
  yield dict(time_us=t+10,event='exposure_end')
  if i!=drop:yield dict(time_us=t+12,event='motion_fall')
  if i==extra:yield dict(time_us=t+13,event='motion_fall')
  yield dict(time_us=t+124,event='rf_slot')
a=analyze(feed())
assert a['motion_one_per_cell_10k'] and a['unique_offset_us']['motion_fall']['median']==2
assert a['phase_vs_8k_sof']['rf_slot']['concentration']>.9999 and not a['sensorlock_verified']
b=analyze(feed(drop=3,extra=6))
assert not b['motion_one_per_cell_10k'] and b['motion_edges_per_cell']=={0:1,1:9998,2:1}
assert analyze(feed(pause=100))['excluded_gap_cells']==2
assert not analyze(feed(n=30))['motion_one_per_cell_10k']
for rows in ([],[r for r in feed(5) if r['event']!='exposure_end'],list(reversed(list(feed(10)))),[dict(time_us='nan',event='sof')]):
 try:analyze(rows)
 except ValueError:continue
 raise AssertionError()
print('PASS synthetic optical cells, dropout, duplicate, pause, short run, invalid inputs')
