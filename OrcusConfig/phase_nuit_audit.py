"""Offline Orcus feasibility checks for Nuitfanee fea7ab57. No device IO."""
import json

TARGET = (3, 3, 0x8f, 0x70, 0x19)
REGS = ((6,0x53),(6,0x62),(6,0x6d),(6,0x6e),(7,0x42))


def recipes():
    from phase_sensor_timing_gate_audit import Image, T, S, bracket_from_events, sha256, EXPECTED_IMAGE_SHA256
    path = T.IMAGES["mouse"].path
    assert sha256(path) == EXPECTED_IMAGE_SHA256
    image = Image(path)
    rows = {}
    for m in (2,3,4,6,7):
        for v in (1,2,3):
            samples = set()
            for rd in (0,165,255):
                trace = S.run(image,S.DISPATCH,rd_value=rd,args=(m,v))
                bracket_from_events(trace)
                values = {(e["page"],e["reg"]):e["value"] for e in trace if e["op"]=="write"}
                samples.add(tuple(values[k] for k in REGS))
            assert len(samples)==1
            rows[f"{m}.{v}"] = samples.pop()
    return {name: [k for k,r in rows.items() if r==vals] for name,vals in
            (("A",(3,2,143,112,20)),("B",(1,1,120,96,37)),("sync",TARGET))}


def dma_probe(image):
    from phase_bridge_w15 import spi as s
    out = []
    for n in (6,8):
        with s.Arm(image,layout=s.S.LAYOUT) as c:
            s.setup(c)
            c.uc.mem_write(s.tx-4,b"\xdd"*48)
            assert c.run(0xe06dc34,0x16,n)==1
            assert c.u32(s.spi+0x740)==c.u32(s.spi+0x708)==n+1
            assert bytes(c.uc.mem_read(s.tx-4,48))==b"\xdd"*4+b"\x16"+bytes(n)+b"\xdd"*(43-n)
            assert c.run(0xe06dc34,0x16,n)==0
            out.append(n+1)
    return out


def audit():
    import phase_bridge_w15 as b
    from phase_sensor_family_probe import status_gate
    _,(image,_),res=b.verify()
    digest=res["mouse"]["hex_sha256"]
    assert digest=="70fc15529d453975072b071d9c0c8763e9f1cdbb091cd375b1e372c609e4cfe2"
    return dict(w15=digest,launch_bytes=dma_probe(image),native=status_gate(image),
                stock_matches=recipes(),hardware_tested=False)


if __name__=="__main__":
    print(json.dumps(audit(),indent=2))
