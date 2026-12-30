from pathlib import Path
from collections import Counter
import csv,struct,json,sys,hashlib
def load(path):
 pages=[[],[]];nonces=set();reject=0
 for row in csv.DictReader(path.open(encoding='utf-8-sig')):
  p=int(row['page']);assert p in (0,1)
  if row['raw']=='A3':reject+=1;continue
  a=bytes.fromhex(row['raw'])
  assert len(a)==65 and a[:9]==bytes.fromhex('00a100003a0196007a') and a[13:17]==bytes([71+p,126,6,1])
  assert a[9:13]!=bytes(4) and a[9:13] not in nonces
  nonces.add(a[9:13]);pages[p].append(a[17:])
 assert all(pages)
 return pages,reject
def audit(path):
 (a,b),reject=load(path)
 w=[struct.unpack('<12I',r) for r in a]
 d=[struct.unpack('<3I8H16B4B',r) for r in b]
 assert all((v[2]-v[0])%2**32<=8 and v[1]<2**21 for v in w)
 return dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),accepted=[len(a),len(b)],reject=reject,
 pin_low=sum(not(v[1]>>20) for v in w),bracket_us=Counter((v[2]-v[0])%2**32 for v in w),
 resources=Counter(r[12:].hex() for r in a),route=Counter(r[:12].hex() for r in b),
 channels=Counter(str(v[3:11]) for v in d),cc_indices=Counter(str(v[11:27]) for v in d),
 status=Counter(r[44:].hex() for r in b),grant_confirmed=False,optical_feedback_verified=False)
if __name__=='__main__':print(json.dumps([audit(Path(s)) for s in sys.argv[1:]],indent=2))
