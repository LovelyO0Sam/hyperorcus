"""Offline audit of factory LAMZU bank18:41 runtime LOD path.
Read-only original HEX; no device access, firmware generation, or register writes.
The SPI write helper and native RTOS queue are explicit test doubles.
"""
import hashlib,json
from pathlib import Path
from phase_sensor_family_probe import O,S,T,Q,M,Arm,Image,THORN_LAYOUT,sensor_run
TABLE=(0xc2,0xc7,0xce,0xd2,0xd9)
CODES={0x87:1,0x01:2,0x13:3,0x15:4,0x17:5}
EXPECTED=['a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed',
          'd1149721c9ab73cd7fa55c8114fc3cbe9c7cf651ad22dabed7fc1b1d575becfd',
          'f09bb0222f8ca3f2c2a886d8ba7bf9f6ad8abbd184859dd0002b60249d1220b1']
def orcus_native(im):
    assert im.u32(0x0e08a50e+0x1b)==0x0e07ed95
    with Arm(im,layout=S.LAYOUT) as c:
        message=[];writes=[];page=0
        def send(a):
            assert a.reg('r0')==0x2300deb8
            message.append(tuple(a.u32(a.reg('r1')+i) for i in (0,4,8)));return 0
        def recv(a):
            assert a.reg('r0')==0x2300deb8
            for i,v in enumerate(message[-1]):a.put32(a.reg('r1')+i*4,v)
            return 0
        def write(a):
            nonlocal page
            r,v=a.reg('r0')&255,a.reg('r1')&255
            writes.append((page,r,v))
            if r==0x7f:page=v
            return 0
        c.stub(0x0e087d84,effect=send);c.stub(0x0e07d494,effect=recv)
        c.stub(0x0e087d88,0);c.stub(S.WRITE,effect=write)
        c.uc.mem_write(0x2300f382,b'\x01');c.put32(0x2300df7c,0)
        c.ends.add(0x0e07f4f8)
        count=0
        for x in range(256):
            for prior in range(6):
                message.clear();writes.clear();page=0
                c.uc.mem_write(0x2300f37d,bytes([prior]))
                c.run(0x0e07ed94,x)
                assert message==[(5,x,0)]
                c.run(0x0e07f3b0)
                k=CODES.get(x,prior)
                assert c.byte(0x2300f37d)==k and c.byte(0x2300f37e)==x
                assert writes==([(0,0x7f,0x18),(0x18,0x41,TABLE[k-1]),(0x18,0x7a,0),(0x18,0x7f,0)] if k else [])
                count+=1
        return count

def run():
    paths=(O.IMAGES['mouse'].path,Path(r'D:\SuperLamzu\firmware')/T.STOCK.name,Q.STOCK)
    assert [hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]==EXPECTED
    o,t,m=map(Image,paths)
    thorn=lambda im,e,args:sensor_run(im,e,T.WR,T.RD,0xa5,args=args,mapped=True,layout=THORN_LAYOUT)
    entries=((o,'ORCUS',S.run,0x0e07eb74,0x0e08a509),
             (t,'Thorn V2',thorn,0x0e07e290,0x0e089764),
             (m,'Maya X V2',M.run,0x16cb0,0x363f4))
    facts={}
    for im,name,runner,entry,tab in entries:
        assert im.get(tab,5)==bytes(TABLE)
        for i,v in enumerate(TABLE,1):
            ev=runner(im,entry,args=(i,))
            assert [(e['op'],e['page'],e['reg'],e['value']) for e in ev]==[
                ('write',0x18,0x7f,0x18),('write',0x18,0x41,v),
                ('write',0x18,0x7a,0),('write',0,0x7f,0)]
        facts[name]=dict(native_setter=hex(entry),table=hex(tab),valid_cases=5,returns_bank0=True)
    return dict(original_images=EXPECTED,native_runtime_lod_worker_cases=orcus_native(o),
                code_to_preset={hex(k):v for k,v in CODES.items()},
                preset_to_bank18_41={str(i):hex(v) for i,v in enumerate(TABLE,1)},
                matching_family_native_setters=facts,physical_transfer=False,frame_phase_control_proven=False)
if __name__=='__main__':print(json.dumps(run(),indent=2))

