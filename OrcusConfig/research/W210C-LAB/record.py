from release210 import dst,verify,save,sha,shutil,Path,json
verify(dst)
out=dst/'Evidence/Live'
out.mkdir(exist_ok=True)
for pattern in ('wired-*.json','radio-*.json','measure.py','*stats*.json','LIVE.md','check_aba.py','aba-*.json','stats.py','port2*.json','rapid*','windows.*','summarize.py','summary.json'):
 for f in Path('.').glob(pattern):shutil.copy2(f,out/f.name)
m=dst/'manifest.json'
x=json.loads(m.read_text())
x.update(verification='021C via R41 relay, image hash on device not read',wireless_8k_verified=False,exposure_lock_verified=False)
for link in ('wired','radio'):
 for f in sorted(out.glob(link+'-*.json')):
  summary=json.loads(f.read_text())['summary']
  if summary['rows']>1:
   x.update(physical_tested=True,mouse_schema='021C')
   x[link+'_windows']=json.loads(Path('windows.json').read_text())
if (out/'LIVE.md').exists():
 p=dst/'README.md'
 p.write_text('> [W210C 实机结果](Evidence/Live/LIVE.md)\n\n'+Path('README.md').read_text(encoding='utf8'),encoding='utf8')
sums=dst/'SHA256SUMS.txt'
x['sha256']={p.relative_to(dst).as_posix():sha(p) for p in dst.rglob('*') if p.is_file() and p not in (m,sums)}
save(m,x)
sums.write_text(''.join(sha(f)+'  '+f.relative_to(dst).as_posix()+'\n' for f in sorted(dst.rglob('*')) if f.is_file() and f!=sums),encoding='utf8')
verify(dst);verify(dst/'Recovery')
print('verified',len(x['sha256']))

