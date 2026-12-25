"""Scan EGG PE (and config tools) for crypto/compression algorithm constants & key-like blobs. Read-only."""
import sys, struct, hashlib, re, collections, math
sys.path.insert(0, r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig\bin\env\Lib\site-packages')
import pefile

FILES=[r'D:\code\egg\Endgame Gear EL1 Firmware Updater 1.03.exe',
       r'D:\code\egg\Endgame Gear OP1 8k v2 Firmware Updater 1.13.exe',
       r'D:\code\egg\Endgame Gear EL1 Configuration Tool v1.01.exe',
       r'D:\code\egg\Endgame Gear OP1 8k v2 Configuration Tool v1.07.exe']

PATTERNS = {
 'AES S-box': bytes.fromhex('637c777bf26b6fc53001672bfed7ab76'),
 'AES inv S-box': bytes.fromhex('52096ad53036a538bf40a39e81f3d7fb'),
 'SHA256 K[0..3]': struct.pack('>4I',0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5),
 'SHA1 K': struct.pack('>4I',0x5a827999,0x6ed9eba1,0x8f1bbcdc,0xca62c1d6),
 'MD5 T[1..2]': struct.pack('<2I',0xd76aa478,0xe8c7b756),
 'CRC32 table head': struct.pack('<4I',0,0x77073096,0xee0e612c,0x990951ba),
 'CRC16/CCITT table': struct.pack('<4H',0,0x1021,0x2042,0x3063),
 'TEA delta 0x9e3779b9': struct.pack('<I',0x9e3779b9),
 'zlib/deflate fixed lit tree': bytes.fromhex('00000000ffffffff'),
 'LZMA props': bytes.fromhex('5d00008000'),
 'ChaCha sigma': b'expand 32-byte k',
 'Salsa sigma': b'expand 16-byte k',
 'RSA OAEP/ASN1': bytes.fromhex('3031300d060960864801650304020105000420'),
 'ECDSA P256 p': bytes.fromhex('ffffffff00000001000000000000000000000000ffffffffffffffffffffffff'),
 'Nuvoton/M483 boot magic': b'M480',
}
for f in FILES:
    raw=open(f,'rb').read()
    print('\n'+'='*90); print(f.split('\\')[-1], len(raw), hashlib.sha256(raw).hexdigest()[:16])
    for n,p in PATTERNS.items():
        locs=[m.start() for m in re.finditer(re.escape(p),raw)]
        if locs: print('  HIT %-26s %s'%(n,[hex(x) for x in locs[:8]]))
    # strings of interest (ascii + utf16)
    for enc in ('ascii','utf16'):
        txt = raw.decode('latin1') if enc=='ascii' else ''.join(chr(x) for x in raw[::1]) # handled below
    words=re.findall(rb'[ -~]{5,}',raw)
    kw=re.compile(rb'(?i)(aes|des|rc4|xor|crypt|key|seed|iv|nonce|sha|md5|crc|hash|sign|verif|decrypt|encrypt|compress|inflate|deflate|lzma|lz4|zlib|firmware|fwfile|block|boot|dfu|checksum)')
    hits=sorted(set(w.decode() for w in words if kw.search(w)))
    print('  ascii keyword strings (%d):'%len(hits))
    for h in hits[:120]: print('    ',h[:160])
    # utf16 strings
    u=re.findall(rb'(?:[ -~]\x00){4,}',raw)
    uh=sorted(set(x.decode('utf-16-le') for x in u if kw.search(x.replace(b'\x00',b''))))
    print('  utf16 keyword strings (%d):'%len(uh))
    for h in uh[:120]: print('    ',h[:160])
