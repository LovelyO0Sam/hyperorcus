from pathlib import Path
import sys, hashlib
LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87


def build():
    return firmware87.build(extended=265)


def _diag():
    # Print the free fragment layout whenever a code/alloc placement fails.
    from types import MethodType
    from superlamzu.common import Builder

    def _frags(self):
        return sorted(((e - ((a + 1) & ~1), hex((a + 1) & ~1))
                       for a, e in self.pools if e > a), reverse=True)

    oc = Builder.code
    trail = []
    def code(self, name, source):
        try:
            a = oc(self, name, source)
            trail.append((name, a, self.symbols[name]))
            return a
        except ValueError:
            f = _frags(self)
            for n, a0, a1 in trail[-10:]:
                print('  %-20s %s' % (n, hex(a1)))
            raise ValueError(f"code {name} free={f[:10]} total={sum(x for x, _ in f)}")
    Builder.code = code
    Builder._trail = trail
    oa = Builder.alloc
    def alloc(self, name, data, alignment=2):
        try:
            return oa(self, name, data, alignment)
        except ValueError:
            f = _frags(self)
            raise ValueError(f"alloc {name} need={len(bytes(data))} free={f[:10]} total={sum(x for x, _ in f)}")
    Builder.alloc = alloc


if __name__ == "__main__":
    _diag()
    b, im = build()
    path = LAB / "W265.hex"
    b.write(path)
    print(hashlib.sha256(path.read_bytes()).hexdigest(), b.pools)
