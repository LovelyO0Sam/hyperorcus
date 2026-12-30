"""Read-only native configuration audit of ORCUS 0.0.1.9.
Runs firmware Thumb handlers in emulated memory, not an actual device.
Covers stock inactive profile transactions (no actual flash/peripheral change).
"""
import sys,struct,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from phase_sensor_family_probe import O,Image,Arm,S
from ORCUS import mouse as M
im=Image(O.IMAGES["mouse"].path)
assert hashlib.sha256(O.IMAGES["mouse"].path.read_bytes()).hexdigest()==O.IMAGES["mouse"].sha256
CASES=0
def run(cpu,group,cmd,payload=(),length=None):
    q=bytearray(64);q[0]=0xa0;q[2]=2
    q[3:6]=bytes([len(payload) if length is None else length,group,cmd])
    q[6:6+len(payload)]=bytes(payload)
    cpu.uc.mem_write(M.PACKET,bytes(q))
    cpu.run(M.GROUP1 if group else 0xe071fe8)
    r=bytes(cpu.uc.mem_read(M.PACKET,64))
    assert r[0]==0xa0 and r[4:6]==bytes([group,cmd])
    # Outer stock dispatcher at 0x0e0724d8 converts A0 -> A1 on completion.
    return r[6:6+r[3]]
def write_read(cpu,group,setop,readop,p,val):
    global CASES
    cpu.calls.clear()
    run(cpu,group,setop,(p,*val))
    assert any(a==M.SCHEDULE_SAVE for a,*_ in cpu.calls),("profile schedule save",group,setop)
    assert run(cpu,group,readop,(p,),1+len(val))==bytes([p,*val])
    CASES+=1
with Arm(im,layout=S.LAYOUT) as a:
    # Native queue/NVM scheduling and hardware-specific callbacks are explicit stubs.
    a.stub(M.SCHEDULE_SAVE,0);a.stub(0xe06ff90,0);a.stub(0xe06ffc8,1)
    a.uc.mem_write(M.SETTINGS+4,b'\x00') # profile 1 active; test 2/3 only
    a.uc.mem_write(0x2300d38c,b'\x04')
    assert run(a,0,0x85,length=1)==bytes([1]);CASES+=1
    assert run(a,1,0x8f,length=1)[:1]==bytes([4]);CASES+=1
    # Stock polling selector table enumerates 7 codes; only model-advertised 5 are enabled in V3.
    ptr=im.u32(((0x0e06ffaa+4)&~3)+0x18)
    assert im.get(ptr,7)==bytes([8,4,2,1,32,64,128])
    for p in (2,3):
        addr=M.SETTINGS+M.PROFILE_STRIDE*(p-1)
        a.uc.mem_write(addr+0x3f,bytes([1,0]))
        for code in [2,1,32,64,128]:write_read(a,1,0,0x80,p,[code])
        for count in range(1,6):
            raw=[]
            for i in range(count):
                for v in (400*(i+1),401*(i+1)):raw.extend(v.to_bytes(2,"big"))
            data=[p,count]+raw
            data+=([0]*(26-len(data)))
            a.calls.clear();run(a,1,1,tuple(data))
            assert run(a,1,0x81,(p,6),10)==bytes([p,count,*raw])
            CASES+=1
        for stage in range(1,6):write_read(a,1,2,0x82,p,[stage])
        for code in [0x87,1,0x13,0x15,0x17]:write_read(a,1,8,0x88,p,[code])
        for op in [4,9,10,11,13,19]:
            for value in (0,1):write_read(a,1,op,op+0x80,p,[value])
        for first in (0,1):
            for second in (0,1):write_read(a,0,26,0x9a,p,[first,second])
        for angle in (-30,0,30):write_read(a,1,20,0x94,p,[angle&255])
        a.stub(0xe06ffc8,0)
        for secs in [60,300,600,900,1200,1500]:
            write_read(a,0,7,0x87,p,[secs>>8,secs&255])
        a.stub(0xe06ffc8,1)
    a.stub(0x0e070b80,0) # profile application external callback; not real input
    for p in (2,3,1):
        a.calls.clear(); run(a,0,5,(p,))
        assert run(a,0,0x85,length=1)==bytes([p])
        assert any(x[0]==M.SCHEDULE_SAVE for x in a.calls)
        CASES+=1
    # Reset command is the stock group0 command 0x0d (factory profile copy + scheduled save).
    # Actual default-data initialization and live profile-reset behavior NOT verified here.
receiver=Image(O.IMAGES["receiver_cpurad"].path)
assert hashlib.sha256(O.IMAGES["receiver_cpurad"].path.read_bytes()).hexdigest()==O.IMAGES["receiver_cpurad"].sha256
assert receiver.get(0x0e0c3681,19)==bytes.fromhex("06ffff0900a10109001500250175089540b102")
print(json.dumps(dict(receiver_config_descriptor=True,receiver_pairing_actual_tested=False,cases=CASES,read_only_stock_image=True,physical_hid=False,
                      active_profile_query=True,sensor_type=True,real_group0_group1_thumb=True,
                      profile_reset_full_defaults_tested=False),ensure_ascii=False))
