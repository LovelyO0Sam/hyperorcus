"""Inspect only solicited diagnostic reply headers. No control operation."""
import panel211 as ui,w167_diag as d
from collections import Counter
import ctypes,time,secrets,json
path,=d.find_mouse(True)
h=d.k32.CreateFileW(path,0,3,None,3,0,None)
if h==d.INVALID:raise OSError()
out=[]
try:
 for page in [7,4,7]:
  before=ui.radio(h,0)
  nonce=secrets.randbelow(0xffffffff)+1
  q=bytearray(d.request(nonce,False,page));q[3]=2
  if not d.hid.HidD_SetFeature(h,bytes(q),65):raise OSError()
  counts=Counter()
  for j in range(30):
   time.sleep(.02)
   a=ctypes.create_string_buffer(65)
   if not d.hid.HidD_GetFeature(h,a,65):raise OSError()
   a=a.raw
   match=a[9:15]==q[9:15]
   counts[(a[:9].hex(),match,a[15:17].hex() if match else None)]+=1
  out.append(dict(page=page,before=before,after=ui.radio(h,0),headers=[[*k,v] for k,v in counts.items()]))
finally:d.k32.CloseHandle(h)
print(out)
open('baseline/headers.json','w').write(json.dumps(out,indent=2))
