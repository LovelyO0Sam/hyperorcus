from release88 import *
expected=json.loads((ROOT/'release/W88-R38-DIAGNOSTIC/manifest.json').read_text())['artifacts']
for _ in range(2):
 b,mouse=build();_,rx,_=build_receiver()
 with tempfile.TemporaryDirectory(dir=LAB) as d:
  dest=Path(d)/T.IMAGES['mouse'].filename
  b.write(dest)
  assert sha(dest)==expected['mouse']['sha256']
  assert digest(hid.render_image(rx,T.IMAGES['receiver_cpurad']))==expected['receiver_cpurad']['sha256']
print('PASS two repeated builds match published HEX hashes')