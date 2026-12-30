import json,glob
for f in glob.glob('wired-*.json')+glob.glob('radio-*.json'):
 rows=json.load(open(f))['rows']
 if len(rows)<2:continue
 a,b=rows[0],rows[-1]
 n=b['frames']-a['frames']
 dt=(b['ref']-a['ref'])%2**32
 net=sum((y['short']-x['short'])%65536-(y['long']-x['long'])%65536 for x,y in zip(rows,rows[1:]))
 print(f,dt,n,dt/n,net/n, (16*dt+net)/n)
 print([(x['phase'],round(((x['ref']-a['ref'])%2**32-125*(x['frames']-a['frames']))%125)) for x in rows[:14]])
