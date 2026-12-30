import json,tempfile
from pathlib import Path
from PIL import Image,PngImagePlugin
from raw_stream import inspect
def test():
 with tempfile.TemporaryDirectory() as td:
  p=Path(td)/'capture.png'
  image=Image.new('L',(72,108))
  for k,b in enumerate([0,0,255,73,73]):
   x,y=36*(k%2),36*(k//2);image.paste(b,(x,y,x+36,y+36))
  def write(**kw):
   data=dict(name='fixture',frameWidth=36,frameHeight=36,columns=2,frameCount=5,timestampsUs=[0,1000,1000,7500,8600],durationMs=10000,demo=True)
   data.update(kw);png=PngImagePlugin.PngInfo();png.add_itxt('XBAB',json.dumps(data));image.save(p,pnginfo=png)
  write();s,rows=inspect(p)
  assert s['demo'] and s['frames']==5 and s['equal_adjacent']==2 and s['max_interval_us']==6500
  assert [r['mean'] for r in rows]==[0,0,255,73,73] and not s['stall_verified']
  for kw in [dict(columns=3),dict(frameCount=6),dict(timestampsUs=[0,10,9,11,12]),dict(demo=1),dict(frameWidth=35)]:
   write(**kw)
   try:inspect(p)
   except ValueError:continue
   raise AssertionError(kw)
  image.save(p)
  try:inspect(p)
  except ValueError:pass
  else:raise AssertionError()
  return dict(synthetic_only=True,valid=1,rejected=6,summary=s)
if __name__=='__main__':
 out=test();Path('raw_test.json').write_text(json.dumps(out,indent=2));print(out)
