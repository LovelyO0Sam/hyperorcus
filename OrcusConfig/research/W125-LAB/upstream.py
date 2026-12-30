from concurrent.futures import ThreadPoolExecutor
import urllib.request as u,json
def get(item):
 repo,sha=item.split()
 try:
  url=f'https://api.github.com/repos/{repo}/git/trees/{sha}?recursive=1'
  tree=json.load(u.urlopen(url,timeout=12))
  paths=[i['path'] for i in tree['tree'] if i['path'].lower().endswith(('.c','.md')) and any(t in i['path'].lower() for t in ['sync','stage3','readme','lock','phase'])]
  print(repo,paths[:16])
  open(repo.split('/')[1]+'.json','w').write(json.dumps(paths))
 except Exception as e:print(repo,e)
with ThreadPoolExecutor(4) as pool:list(pool.map(get,"""shaiuxx/WLMouse-Beast-X-V2-PureSync 14ae0b6806671271c35418093a5432686d6583fe
Qiye-Theideamaker/ViperV4Pro-OpenConfig 25a23e46e89bdbb69df43b937f9a7a954e717882
Qiye-Theideamaker/ViperV3Pro-OpenConfig 83d39592ba45c50eeee487c1078d1dcd03a5ed6c
qimosakuyu/ViperV3ProFirmwareTools a075e552975f452791a0de5c3b0c19247c747b81""".splitlines()))
