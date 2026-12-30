"""Read-only page-8 probe through wired mouse and Crystal receiver relay."""
import argparse, ctypes, json, struct, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'W225-LAB'))
import w167_diag as w

class Device:
    def __init__(self, receiver):
        self.receiver = receiver
        paths = w.find_mouse(receiver=receiver)
        if len(paths) != 1:
            raise RuntimeError(f"expected one {'receiver' if receiver else 'wired'} config interface, found {len(paths)}")
        self.h = w.k32.CreateFileW(paths[0], 0, 3, None, 3, 0, None)
        if self.h == w.INVALID:
            raise RuntimeError('cannot open HID config interface')
        self.target = 2 if receiver else 0
    def close(self): w.k32.CloseHandle(self.h)
    def get(self, page):
        nonce = 0
        while nonce == 0:
            nonce = struct.unpack('<I', __import__('os').urandom(4))[0]
        q = bytearray(w.request(nonce, False, page))
        q[3] = self.target
        if not w.hid.HidD_SetFeature(self.h, bytes(q), 65):
            raise OSError(f'HidD_SetFeature failed page={page} WinError={ctypes.get_last_error()}')
        for _ in range(16):
            time.sleep(0.025)
            a = ctypes.create_string_buffer(65)
            if not w.hid.HidD_GetFeature(self.h, a, 65):
                raise OSError(f'HidD_GetFeature failed page={page} WinError={ctypes.get_last_error()}')
            raw = a.raw
            r = decode(raw, nonce, page, self.receiver)
            if r is not None:
                return r
        raise RuntimeError(f'page {page} response timeout')

def decode(a, nonce, page, receiver):
    for s in (0, 1):
        if a[s] not in ((0, 2, 0xa0, 0xa1, 0xa3) if receiver else (0xa0, 0xa1, 0xa3)):
            continue
        if a[s + 5] != 0x96 or a[s + 7] != 0x7a:
            continue
        if struct.unpack_from('<I', a, s + 8)[0] != nonce:
            continue
        magic = 0x7f50 + page
        if a[s + 12] != (magic & 255) or a[s + 13] != ((magic >> 8) & 255):
            continue
        if a[s] == 0xa3:
            return s, a[s], a[:]
        if a[s + 3] != 58:
            continue
        schema = struct.unpack_from('<H', a, s + 14)[0]
        if schema not in (0x0225, 0x0226, 0x0227, 0x0228):
            raise RuntimeError(f'unknown schema 0x{schema:04x}')
        return s, a[s], struct.unpack_from('<12I', a, s + 16)
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--page', type=int, default=8)
    a = ap.parse_args()
    for receiver in (False, True):
        d = Device(receiver)
        try:
            offset, st, words = d.get(a.page)
            out = dict(transport='receiver' if receiver else 'wired', offset=offset, status=f'{st:02x}',
                       words=[f'{x:08x}' for x in words])
            if a.page == 8:
                out.update(flags=words[0] & 255, fps_id=(words[0] >> 8) & 15,
                           high_dpi=(words[0] >> 12) & 15, deadzone=words[0] >> 6,
                           mode=(words[0] >> 16) & 255, state=(words[0] >> 24) & 255,
                           fps_hz=words[1], max_cpi=words[2])
            print(json.dumps(out))
        except Exception as e:
            print(json.dumps(dict(transport='receiver' if receiver else 'wired', error=str(e))))
        finally:
            d.close()

if __name__ == '__main__':
    main()
