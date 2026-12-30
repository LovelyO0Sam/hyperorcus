"""Exact W112/W118/W127/W131/W134 image factory configuration differential.
No device access. Real Thumb group0/group1 dispatch, emulated profile RAM;
physical hardware, flash persistence and active-profile application are stubs.
Derived from V3 stock-native-audit; Qiye-Theideamaker attribution retained.
"""
from pathlib import Path
import sys,json,hashlib
LAB=Path(__file__).resolve().parent
ROOT=LAB.parents[1]
sys.path.insert(0,str(ROOT))
from phase_sensor_family_probe import O,Image,Arm,S
from ORCUS import mouse as M

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def run_image(path):
    image=Image(path)
    results=[]
    with Arm(image,layout=S.LAYOUT) as a:
        a.stub(M.SCHEDULE_SAVE,0)
        a.stub(0xe06ff90,0)
        a.stub(0xe06ffc8,1)
        a.uc.mem_write(M.SETTINGS+4,b'\x00')
        a.uc.mem_write(0x2300d38c,b'\x04')
        def call(group,cmd,payload=(),length=None):
            q=bytearray(64);q[0]=0xa0;q[2]=2
            q[3:6]=bytes([len(payload) if length is None else length,group,cmd])
            q[6:6+len(payload)]=bytes(payload)
            a.calls.clear()
            a.uc.mem_write(M.PACKET,bytes(q))
            a.run(M.GROUP1 if group else 0xe071fe8)
            r=bytes(a.uc.mem_read(M.PACKET,64))
            # Original outer dispatcher converts A0 to A1; no physical frame sent.
            assert r[0]==0xa0 and r[2]==2 and r[4:6]==bytes([group,cmd])
            assert r[3]<=58
            result=r[6:6+r[3]]
            saves=sum(x[0]==M.SCHEDULE_SAVE for x in a.calls)
            results.append((group,cmd,tuple(payload),length,result.hex(),saves,
                            hashlib.sha256(bytes(a.uc.mem_read(M.SETTINGS,3*M.PROFILE_STRIDE))).hexdigest()))
            return result,saves
        def wr(group,op,read,p,val):
            _,saves=call(group,op,(p,*val))
            assert saves>=1,(group,op,p,val)
            v,_=call(group,read,(p,),1+len(val))
            assert v==bytes([p,*val]),(group,op,p,val,v)
        assert call(0,0x85,length=1)[0]==bytes([1])
        assert call(1,0x8f,length=1)[0][:1]==bytes([4])
        for p in (2,3):
            addr=M.SETTINGS+M.PROFILE_STRIDE*(p-1)
            a.uc.mem_write(addr+0x3f,bytes([1,0]))
            for code in [2,1,32,64,128]:wr(1,0,0x80,p,[code])
            for count in range(1,6):
                raw=[]
                for i in range(count):
                    for v in (400*(i+1),401*(i+1)):raw.extend(v.to_bytes(2,"big"))
                data=[p,count,*raw]+[0]*(26-2-len(raw))
                _,saves=call(1,1,data,26)
                assert call(1,0x81,(p,6),10)[0]==bytes([p,count,*raw])
            # Retain stage count and current DPI set; edge values are transport
            # and profile-storage checks, not proof of sensor CPI/accuracy.
            raw=[]
            for v in (50,50000,800,800,1600,1600,3200,3200,6400,6400):
                raw.extend(v.to_bytes(2,"big"))
            data=[p,5,*raw]+[0]*4
            _,saves=call(1,1,data,26)
            assert call(1,0x81,(p,6),10)[0]==bytes([p,5,*raw])
            for stage in range(1,6):wr(1,2,0x82,p,[stage])
            for code in [0x87,1,0x13,0x15,0x17]:wr(1,8,0x88,p,[code])
            for op in [4,9,10,11,13,19]:
                for value in (0,1):wr(1,op,op+0x80,p,[value])
            for first in (0,1):
                for second in (0,1):wr(0,26,0x9a,p,[first,second])
            for angle in (-30,0,30):wr(1,20,0x94,p,[angle&255])
            a.stub(0xe06ffc8,0)
            for secs in [60,300,600,900,1200,1500]:wr(0,7,0x87,p,[secs>>8,secs&255])
            a.stub(0xe06ffc8,1)
        a.stub(0x0e070b80,0)
        for p in (2,3,1):
            assert call(0,5,(p,))[1]>=1
            assert call(0,0x85,length=1)[0]==bytes([p])
    return results

def main():
    paths={"W134":LAB.parent/"W134-LAB/W134-OFFLINE.hex","W131":LAB.parent/"W131-LAB/W131-OFFLINE.hex","W127":LAB.parent/"W127-LAB/W127-OFFLINE.hex","stock":O.IMAGES["mouse"].path,
          "W112":ROOT/"release/W112-HOTPATH-WIRED/W112-RELEASE.hex",
          "W118":ROOT/"release/W118-HOTPATH-QUEUE-WIRED/W118-RELEASE.hex"}
    expected={"W134":"345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620","W131":"42302a191bd6f21c95392bf4e329b5c2655195cf1c17134c302ebe325900811f","W127":"2cdb7c5491bc9d338e6f2b104dc23b9740a6603f993b9c7a4e6bb1d3053c03ff","stock":O.IMAGES["mouse"].sha256,
              "W112":"59caff9a5fdefc7620b4578dcc307af2d3485a1ed7728bb0442dfdce431e8d2e",
              "W118":"aed6ff05a38aa90441ea62708ed9e7b726d0ec97e3c713b7c01f79cbe04195e7"}
    assert {k:sha(p) for k,p in paths.items()}==expected
    base=run_image(paths["stock"])
    assert all(run_image(p)==base for k,p in paths.items() if k!="stock")
    print(json.dumps(dict(images_sha256=expected,each_image_cases=len(base),
                         compared_images=6,total_transactions=6*len(base),
                         responses_and_profile_ram_and_save_count_equal=True,
                         unique_command_pairs=sorted(set((x[0],x[1]) for x in base)),
                         save_scheduling_stubbed=True,active_profile_apply_stubbed=True,
                         profile_reset_not_tested=True,physical_hid=False,
                         rf_native_relay_tested=False,sensor_cpimapping_measured=False),indent=2))
if __name__=="__main__":main()



