import sys
sys.path.insert(0, '.')
sys.path.insert(0, '../W225-LAB')
import firmware87


def snap(ext):
    try:
        b, im = firmware87.build(extended=ext)
    except ValueError:
        b = LAST['b']
    out = {}
    for al in b.allocations:
        out[al['name']] = (al['address'], al['bytes'])
    pools = [(hex(a), e - a) for a, e in b.pools if e - a > 0]
    return out, pools


LAST = {}


def snap2(ext):
    import superlamzu.common as C
    import types
    orig = C.Builder.__dict__.get('code')

    def patched(self, name, source):
        try:
            return orig(self, name, source)
        except ValueError:
            LAST['b'] = self
            raise
    C.Builder.code = patched
    try:
        return snap(ext)
    finally:
        if orig is not None:
            C.Builder.code = orig
        else:
            del C.Builder.code


a248, p248 = snap2(248)
a250, p250 = snap2(250)
print('W248 pools:', p248)
print('W250 pools:', p250)
names = sorted(set(a248) | set(a250))
for n in names:
    x, y = a248.get(n), a250.get(n)
    if x != y:
        print(f'{n:20s} W248={x} W250={y}')
