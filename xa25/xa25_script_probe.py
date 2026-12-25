"""Extract firmware-update related regions from the minified XA25 control-page script."""
from pathlib import Path
s = Path(r'D:\code\xa25\scripts\script1.js').read_text(encoding='utf-8')
print('length', len(s))
keys = ['Firmware package is too small','fetch(','sendFeatureReport','could not be decrypted',
        'signature check failed','manifest','Firmware update failed (code', 'data-latest-firmware',
        '.fw','new Uint8Array(1296)','function e(e){','function m(','async function',
        'Firmware updated successfully','code 3','code 4','code 5','code 6','code 7']
for k in keys:
    p = s.find(k)
    print('\n%-45s @ %s' % (k, p))
    if p>=0:
        print(s[max(0,p-700):p+900])
