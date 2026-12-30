from release85 import *
expected=json.loads((ROOT/'release/W85-R35-DIAGNOSTIC/manifest.json').read_text())['artifacts']
for _ in range(2):
 b,mouse=build();_,rx,_=build_receiver35()
 with tempfile.TemporaryDirectory(dir=LAB) as d:
  dest=Path(d)/T.IMAGES['mouse'].filename
  b.write(dest)
  assert sha(dest)==expected['mouse']['sha256']
  assert digest(hid.render_image(rx,T.IMAGES['receiver_cpurad']))==expected['receiver_cpurad']['sha256']
print('PASS 2 repeated builds match published HEX hashes')
