"""Read XBAB Mousepad Capture PNGs offline. No HID or device access.
Format reference: https://ctrl.xbabtech.com/mousepad/ (browser-side PNG writer).
"""
import argparse,csv,json,statistics
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
def inspect(path):
 with Image.open(path) as check:
  if check.format!='PNG' or check.mode!='L' or check.width*check.height>40000000:
   raise ValueError('Expected bounded 8-bit grayscale PNG')
  check.verify()
 with Image.open(path) as im:
  im.load()
  if 'XBAB' not in im.info:raise ValueError('Missing XBAB metadata')
  meta=json.loads(im.info['XBAB'])
  if not isinstance(meta,dict):raise ValueError('Invalid metadata')
  n=meta.get('frameCount');cols=meta.get('columns');ts=meta.get('timestampsUs')
  if not (type(n) is int and n>0 and type(cols) is int and 1<=cols<=min(n,100)
          and meta.get('frameWidth')==meta.get('frameHeight')==36
          and im.size==(36*cols,36*((n+cols-1)//cols))):
   raise ValueError('Inconsistent tile geometry')
  if not isinstance(ts,list) or len(ts)!=n or any(type(t) is not int or t<0 for t in ts) or ts[0]!=0 or any(x>y for x,y in zip(ts,ts[1:])):
   raise ValueError('Invalid browser timestamps')
  if type(meta.get('demo')) is not bool:raise ValueError('Missing source flag')
  prev=None;rows=[];run=0
  for k,t in enumerate(ts):
   x,y=36*(k%cols),36*(k//cols)
   frame=im.crop((x,y,x+36,y+36))
   st=ImageStat.Stat(frame)
   diff=ImageStat.Stat(ImageChops.difference(frame,prev)).mean[0] if prev is not None else None
   run=run+1 if diff==0 else 1
   rows.append(dict(frame=k,browser_us=t,interval_us=t-ts[k-1] if k else None,
    mean=round(st.mean[0],4),contrast_sd=round(st.stddev[0],4),mean_abs_change=round(diff,5) if k else None,
    equal_run=run,flat=st.extrema[0][0]==st.extrema[0][1]))
   prev=frame
 intervals=[r['interval_us'] for r in rows[1:]]
 return dict(demo=meta['demo'],frames=n,clock='browser_performance_now',
  median_interval_us=statistics.median(intervals) if intervals else None,max_interval_us=max(intervals,default=None),
  equal_adjacent=sum(r['equal_run']>1 for r in rows),longest_equal_run=max(r['equal_run'] for r in rows),
  flat_frames=sum(r['flat'] for r in rows),optical_exposure_verified=False,stall_verified=False),rows
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('png',type=Path);p.add_argument('--csv',type=Path)
 args=p.parse_args();summary,rows=inspect(args.png)
 if args.csv:
  with args.csv.open('x',encoding='utf-8-sig',newline='') as f:
   writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
 print(json.dumps(summary,indent=2))
