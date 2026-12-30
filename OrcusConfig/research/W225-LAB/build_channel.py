"""Build the offline fixed-channel experiment W224 (mouse) / R44 (receiver).

Starts from the authenticated W223/R43 artifacts and applies only the
data-only channel lock from channel_lock.py (rows, anchor pool, anchor/static
tables on both sides).  No code bytes are changed.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'W63-V3-DPLL-LAB'))
from pair import Image, T, hid, replace
import channel_lock as CL

W223_SHA = 'f8df5f5f5fa853d668cee29388adf08fd49378e29f856db20dcfd36c4f29d186'
R43_SHA = 'ba0ee0be213b96f7b00527fb2e0563df88ce337ea84c4f19b76246147513fe43'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def render_from(image, template):
    """Rewrite a hex template's data records from an Image (same record set)."""
    out = []
    upper = 0
    for raw in Path(template).read_bytes().splitlines(keepends=True):
        body = raw.rstrip(b'\r\n')
        term = raw[len(body):]
        rec = bytearray.fromhex(body[1:].decode())
        n, addr, kind = rec[0], int.from_bytes(rec[1:3], 'big'), rec[3]
        if kind == 4:
            upper = int.from_bytes(rec[4:6], 'big') << 16
        elif kind == 2:
            upper = int.from_bytes(rec[4:6], 'big') << 4
        elif kind == 0:
            data = bytes(image.mem[upper + addr + i] for i in range(n))
            if data != bytes(rec[4:4 + n]):
                rec[4:4 + n] = data
                rec[-1] = (-sum(rec[:-1])) & 0xff
                out.append(b':' + rec.hex().upper().encode() + term)
                continue
        out.append(raw)
    return b''.join(out)


def build():
    assert sha(HERE / 'W223.hex') == W223_SHA, 'W223 input changed'
    assert sha(HERE / 'rx/R43.hex') == R43_SHA, 'R43 input changed'
    mouse = Image(HERE / 'W223.hex')
    receiver = Image(HERE / 'rx/R43.hex')
    w224 = CL.patch_image(mouse, replace, CL.MOUSE)
    r44 = CL.patch_image(receiver, replace, CL.RX)

    mouse_hex = render_from(w224, HERE / 'W223.hex')
    (HERE / 'W224.hex').write_bytes(mouse_hex)
    assert Image(HERE / 'W224.hex').mem == w224.mem

    rx_hex = hid.render_image(r44, T.IMAGES['receiver_cpurad'])
    (HERE / 'rx/R44.hex').write_bytes(rx_hex)
    assert Image(HERE / 'rx/R44.hex').mem == r44.mem

    meta = dict(channel=CL.CHANNEL, anchor=CL.ANCHOR,
                mouse=dict(file='W224.hex', sha256=hashlib.sha256(mouse_hex).hexdigest()),
                receiver=dict(file='rx/R44.hex', sha256=hashlib.sha256(rx_hex).hexdigest()))
    (HERE / 'rx/pair44.json').write_text(json.dumps(meta, indent=2), encoding='utf8')
    return meta


if __name__ == '__main__':
    print(json.dumps(build(), indent=2))
