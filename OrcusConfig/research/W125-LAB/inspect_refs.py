from concurrent.futures import ThreadPoolExecutor
import urllib.request as u
import re
def inspect(item):
 repo,sha=item.split()
 path={'ViperV3Pro-OpenConfig':'OpenV3Pro/openv3_stage3.c','ViperV3ProFirmwareTools':'framesync_v3p.c'}.get(repo.split('/')[1],'README.md')
 url=f'https://raw.githubusercontent.com/{repo}/{sha}/{path}'
 s=u.urlopen(url,timeout=15).read().decode('utf8','replace')
 matches=[f'{j}: {line[:170]}' for j,line in enumerate(s.splitlines(),1) if re.search('0x42|stale|stall|recover|MOTION|FrameSync|曝光|锁相|停帧|调相|帧率|相位|重锁',line,re.I)]
 return url+'\n'+'\n'.join(matches[:12])
with ThreadPoolExecutor(4) as pool:
 for result in pool.map(inspect,open('upstream.py').read().split('"""')[1].splitlines()):print(result)

