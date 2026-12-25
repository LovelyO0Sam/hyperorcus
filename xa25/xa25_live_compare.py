"""Compare local XA25 page copy with live page; extract inline scripts; check for crypto logic."""
import re, hashlib, sys
from pathlib import Path
live = Path(r'D:\code\xa25\pub_xa25v0200.fw').read_text(encoding='utf-8')
local = Path(r'D:\code\xa25\index.html').read_text(encoding='utf-8')
def scripts(t):
    return [m.group(1) for m in re.finditer(r'<script[^>]*>(.*?)</script>', t, re.S)]
for nm,t in (('LIVE',live),('LOCAL',local)):
    ss=scripts(t)
    print(nm,'html len',len(t),'sha',hashlib.sha256(t.encode()).hexdigest()[:16],'inline scripts',len(ss))
    for i,x in enumerate(ss):
        print('   script%d len=%d sha=%s head=%s'%(i,len(x),hashlib.sha256(x.encode()).hexdigest()[:16],x[:70].replace('\n',' ')))
    txt='\n'.join(ss)
    for k in ('decrypt','encrypt','crypto','subtle','importKey','deriveKey','AES','signature','manifest','sendFeatureReport','fetch('):
        print('   %-18s %d'%(k,txt.count(k)))
ls=scripts(live); cs=scripts(local)
print('\nscript1.js len',len(Path(r'D:\code\xa25\scripts\script1.js').read_text()),'sha',hashlib.sha256(Path(r'D:\code\xa25\scripts\script1.js').read_bytes()).hexdigest()[:16])
