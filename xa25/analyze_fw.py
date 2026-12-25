from pathlib import Path
import collections
import hashlib
import math
import re
import sys

path = Path(sys.argv[1] if len(sys.argv) > 1 else r'D:\code\xa25\xa25v0202.fw')
data = path.read_bytes()
print('size', len(data), 'sha256', hashlib.sha256(data).hexdigest())
for off in range(0, min(512, len(data)), 16):
    chunk = data[off:off + 16]
    print('%06x  %-48s  %s' % (off, chunk.hex(' '), ''.join(chr(x) if 32 <= x < 127 else '.' for x in chunk)))
counts = collections.Counter(data)
entropy = -sum((count / len(data)) * math.log2(count / len(data)) for count in counts.values())
print('entropy', round(entropy, 4), 'unique', len(counts))
for match in re.finditer(rb'[ -~]{4,}', data):
    print(hex(match.start()), match.group()[:120])
