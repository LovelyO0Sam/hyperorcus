"""Read-only exact W74/R27 payload pairing audit. No HID or MMIO hardware."""
import sys,json,hashlib,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'W74-LONG-LEASE-LAB'))
from firmware import *
from pair import P,SEVEN,R
from phase_rf_closedloop import NativeHarness,M_SEQ,PACKET,R_TIMER
from phase_rf_ack_lifecycle import ordinary
from phase_stock_probe import mapped
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS

def load():
    rel=ROOT/'release/W74-R27-DIAGNOSTIC'
    meta=json.loads((rel/'manifest.json').read_text())
    ims={}
    with tempfile.TemporaryDirectory(dir=HERE) as td:
        for device in ('mouse','receiver'):
            spec=meta[device]; p=rel/spec['file']
            assert sha(p)==spec['sha256']
            data=P._payload(P._run(SEVEN,'x','-so',str(p),P.PAYLOAD,cwd=HERE),{*P.SUPPORT_FILES,*(T.IMAGES[x].filename for x in spec['images_in_order'])})
            for role in spec['images_in_order']:
                name=T.IMAGES[role].filename;q=Path(td)/name;q.write_bytes(data[name]);assert sha(q)==meta['artifacts'][role]['sha256']
                ims[role]=Image(q)
    return ims

def check():
    im=load();rx,m=im['receiver_cpurad'],im['mouse'];cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
    inst=[(i.address,i.mnemonic,i.op_str) for i in cs.disasm(m.get(S.flash_source(0x23003998),10),0x23003998)]
    assert inst[0][0]==0x23003998 and inst[1][1]=='cmp' and inst[1][2]=='r3, #0xa8' and inst[2][2]=='#0x230038ae'
    rows=ordinary(rx,m,R,S,Arm)
    cases=0
    for seq in (0,1):
      for hdr in (0,2):
       for marker in (0,0xde,0xdb,0xff):
        for phase in (0,64,124,125,255):
         h=NativeHarness(rx,m,R,S,Arm)
         try:
          a=h.m;a.uc.mem_write(M_SEQ,bytes([seq]))
          data=bytes([6,hdr,0xa8,marker,phase,42,0x5c])
          a.uc.mem_write(PACKET+0x146,data)
          orig=a.uc.mem_read(R_TIMER+0x540,28)
          a.setreg('r4',PACKET);a.run(h.apply)
          assert a.byte(M_SEQ)==seq and a.uc.mem_read(R_TIMER+0x540,28)==orig
          cases+=1
         finally:h.close()
    return dict(mouse_sha256=sha(ROOT/'release/W74-R27-DIAGNOSTIC/ORCUS-H20-W74-MOUSE-ONLY.exe'),receiver_sha256=sha(ROOT/'release/W74-R27-DIAGNOSTIC/CRYSTAL-8K-R27-RECEIVER-ONLY.exe'),tagged_idle_ignored=cases,ordinary_scenarios=len(rows),ordinary_acknowledged=sum(x['ordinary_received'] for x in rows),native_apply_disassembly=inst,actual_hardware_tested=False,model_only=True,device_accesses=0,notes='W74 ignores native type A8, including R27 tagged idle feedback. No RF phase actuator was enabled; ordinary lifecycle replay has modeled ordinary acceptance and hardware reconnect stubs.')
if __name__=='__main__':
    result=check()
    (HERE/'evidence.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
