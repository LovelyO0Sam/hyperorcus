"""Bounded ordinary motion queue differential: existing Unicorn fixture only.
No device IO, no firmware writes/builds, no installer execution.
"""
import sys, json, hashlib, struct
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'W206-LAB'))
from test134 import Image, Arm, S, q, w, motion, cb


def net(records):
    vals = [struct.unpack('<hh', b[2:6]) for b in records]
    return [sum(a[i] for a in vals) for i in range(2)]


def record(i, pattern):
    if pattern == "mixed_status": return bytes(((0,8,128,136)[i%4],0))+struct.pack("<hh", i+1, -(i+2))
    if pattern == "large_delta": return bytes((0x80,0))+struct.pack("<hh", 20000,-20000)
    if pattern == "cancel": return bytes((0x80,0))+struct.pack("<hh", (1 if i%2==0 else -1)*20000, (1 if i%2 else -1)*20000)
    return bytes((0x80, 0))+struct.pack("<hh", i+1, -(i+2))


def case(image, mode, direct, depth, per_item, pattern):
    out=[]
    with Arm(image, layout=S.LAYOUT) as m:
        m.stub(motion.NATIVE_CALLBACK, effect=lambda c: out.append(cb(c)) or 0)
        w.configure(m, mode, direct, 1)
        records=[record(i,pattern) for i in range(depth)]
        for data in records:
            q.produce(m, data)
            if per_item:
                m.run(q.THREAD)
        if not per_item:
            for _ in range(min(m.u32(q.Q+32), 8)):
                m.run(q.THREAD)
        expected=[q.decode(v) for v in records]
        expected_tail=expected if per_item else expected[-8:]
        tail_matches=(out==expected_tail)
        expected_net=net(expected); actual=net(out)
        return dict(pattern=pattern, mode_fixture=mode,direct_fixture=direct,depth=depth,drain_each=per_item,expected_samples=depth,actual_callbacks=len(out),expected_xy=expected_net,callback_xy=actual,delta_xy=[expected_net[i]-actual[i] for i in range(2)],conserved=actual==expected_net,tail_matches=tail_matches,callback_samples=[struct.unpack("<hh",v[2:6]) for v in out])


def main():
    results={}
    for ver in (204,205,206):
        path=ROOT / f'W{ver}-LAB' / f'W{ver}.hex'
        image=Image(path)
        rows=[case(image, mode, direct, depth, drain, pattern) for pattern in ("constant", "mixed_status", "large_delta", "cancel") for mode,direct in ((0,0),(1,1)) for depth in (1,8,9,16,17,65) for drain in (False,True)]
        # Do not treat any specific overflow policy as conservation.
        results[f'W{ver}']={'hex_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'tested':len(rows),'loss_cases':sum(not r['conserved'] for r in rows),'rows':rows}
    print(json.dumps({'model_only':True,'target_scope':'ordinary producer/consumer fixture; no USB/device access','versions':results},indent=2))

if __name__ == '__main__': main()


