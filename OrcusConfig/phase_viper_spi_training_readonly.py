"""Read-only Viper V4 Pro official Suit2 SPI training trace; NOT an Orcus patch.
Parse the locally authorized public stock archive without executing it.
Execute only its original instruction fragment in Unicorn with simulated RAM,
MMIO, timer observations, and stubbed sensor writes. Never access devices,
write hardware registers, emit firmware, or port vendor-specific controls.
"""
import hashlib,io,itertools,json,re,struct,zipfile
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_MODE_MCLASS,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R4,UC_ARM_REG_SP,UC_ARM_REG_PC,UC_ARM_REG_LR
ROOT=Path(__file__).resolve().parent
BASE=0x0801c000
STOCK='069b584a7e4d49fbc27cc44cf2704b933694f71c1b8f01006e53baa1ba7a3472'
COPIES=((0x08020b78,0x04018000,0x040434a0),(0x0801c336,0x04000000,0x04003360),
        (0x080e3c14,0x040434a0,0x04043b34),(0x080e42a8,0x04043b34,0x040443cc),
        (0x080e4b40,0x04060000,0x04060c94))
CONTROLLERS=(0x421f0000,0x42200000,0x400a0000)
def read_image():
    p=ROOT.parent/'tools/ViperV4Pro_00E600E5_FirmwareUpdater_v1.04.01_r1.exe'
    data=p.read_bytes();n=struct.unpack_from('<I',data,0x1fa3d)[0]
    assert 0x1fa45+n<=len(data)
    with zipfile.ZipFile(io.BytesIO(data[0x1fa45:0x1fa45+n])) as z:
        rs=z.read('DeviceUpdater.resources')
    s=io.BytesIO(rs)
    def i():return struct.unpack('<I',s.read(4))[0]
    def var():
        n=0
        for k in range(5):
            b=s.read(1)[0];n|=(b&127)<<(7*k)
            if b<128:return n
        raise ValueError('resource string length overflow')
    def st(enc='utf8'):return s.read(var()).decode(enc)
    assert i()==0xbeefcace and i()==1
    s.seek(i(),1)
    assert i()==2;nr,nt=i(),i();assert nt==0 and nr==1913
    s.seek((s.tell()+7)&~7);s.seek(4*nr,1);positions=[i() for _ in range(nr)]
    datastart=i();namestart=s.tell();items={}
    # Only read the known byte-array firmware resource chunks; never deserialize.
    for p in positions:
        s.seek(namestart+p);name=st('utf-16le');dp=i()
        m=re.fullmatch(r'Suit2FWData(\d+)',name)
        if m:
            s.seek(datastart+dp);assert var()==32
            k=int(m.group(1));assert k not in items
            items[k]=s.read(i())
    assert set(items)==set(range(920))
    b=b''.join(items[k] for k in range(920))
    assert len(b)==942080 and hashlib.sha256(b).hexdigest()==STOCK
    return b

def run(b,controller,wait_polls):
    def u(a):return struct.unpack_from('<I',b,a-BASE)[0]
    assert (u(0x0801c2c0),u(0x0801c2c4),u(0x0801c2c8))==COPIES[0]
    assert u(0x080ce2fc)==0x0401ef41
    assert u(0x080ceca4)==0x0401ef59
    assert u(0x0807a090)==0x04004840
    uc=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
    uc.mem_map(BASE,(len(b)+4095)&~4095);uc.mem_write(BASE,b)
    uc.mem_map(0x04000000,0x64000)
    for src,dst,end in COPIES:uc.mem_write(dst,b[src-BASE:src-BASE+end-dst])
    assert bytes(uc.mem_read(0x0401ef40,32))==b[0x08027ab8-BASE:0x08027ab8-BASE+32]
    for p in CONTROLLERS:uc.mem_map(p,4096)
    def put(a,v):uc.mem_write(a,struct.pack('<I',v))
    def reg(r):return uc.reg_read(r)
    def get(a):return struct.unpack('<I',uc.mem_read(a,4))[0]
    # Synthetic protection fixture with a marked range outside the two
    # original aligned transfer buffers. The actual stock validator executes.
    # This is NOT a statement of real permissions or a hardware setup recipe.
    uc.mem_map(0xe0180000,0x1000);uc.mem_map(0xe0190000,0x1000)
    put(0xe0180000,1);put(0xe018002c,1)
    put(0xe0190000,0x04060000);put(0xe0190040,0x04060010)
    put(0x04050004,0x04050100)
    uc.mem_write(0x04050104,bytes([controller]))
    uc.reg_write(UC_ARM_REG_R4,0x04050000);uc.reg_write(UC_ARM_REG_SP,0x04051000)
    put(0x04051004,0x04050000)
    trace=[];writes=[];regs=[];waits=[];descriptor=[];pointer_checks=[]
    def ret(v):
        uc.reg_write(UC_ARM_REG_R0,v);uc.reg_write(UC_ARM_REG_PC,reg(UC_ARM_REG_LR))
    def hook(u,p,n,d):
        if p==0x08079ae0:
            regs.append((reg(UC_ARM_REG_R1),reg(UC_ARM_REG_R2)));ret(0)
        elif p==0x08051d80:
            waits.append(reg(UC_ARM_REG_R0));ret(int(len(waits)%wait_polls==0))
        elif p in (0x080ce2d0,0x080ce7e0):ret(0)
        elif p==0x080ceca0:
            a=reg(UC_ARM_REG_R1)
            descriptor.append(tuple(get(a+off) for off in (0,4,8,12)))
        elif p==0x040222ec:
            trace.append((reg(UC_ARM_REG_R0),reg(UC_ARM_REG_R1),reg(UC_ARM_REG_R2)))
        elif p==0x04020a44:pointer_checks.append(reg(UC_ARM_REG_R0))
    def write(u,access,p,n,v,d):writes.append((p,n,v))
    uc.hook_add(UC_HOOK_CODE,hook)
    for p in CONTROLLERS:uc.hook_add(UC_HOOK_MEM_WRITE,write,begin=p,end=p+4095)
    uc.emu_start(0x08079fe2|1,0x0807a052,count=50000)
    assert reg(UC_ARM_REG_PC)==0x0807a052
    assert regs==[(0x7f,0x18),(0x40,0x11),(0x43,0x80),(0x43,0),(0x41,0x11),(0x40,0x41)]
    assert descriptor==[(0x04004850,1,0x04004840,8)] and uc.mem_read(0x04004850,1)==b'\x16'
    assert pointer_checks==[0x04004850,0x04004840]
    assert waits==[125]*(40*wait_polls)
    assert trace==[(controller,1,0)]+[(controller,1,1)]*40
    p=CONTROLLERS[controller]
    assert [q for q in writes if q[0] in (p,p+4,p+0x28)]==[(p,4,0x04004850),(p+4,4,0x04004840)]+[(p,4,0x04004850),(p+4,4,0x04004840),(p+0x28,4,1)]*40
    return dict(controller=controller,polls_per_wait=wait_polls,start_writes=40,descriptor_setup=1,tx_byte=0x16,
                tx_count=1,rx_count=8,wait_threshold_native_ticks=125,actual_sensor_frames_observed=False)

def main():
    b=read_image();cases=[run(b,c,w) for c,w in itertools.product(range(3),(1,2,3))]
    print(json.dumps(dict(stock_suit2_sha256=STOCK,ram_target='0x0401EF40',flash_source='0x08027AB8',
        cases=cases,mode_a_native_bank18_register_trace=['40=11','43=80','43=00','41=11','40=41'],
        trained_action='re-trigger preconfigured SPI motion burst, not an MCU GPIO pulse',
        physical_transfer_exposure_timing_and_timer_units_not_measured=True,firmware_written=False),indent=2))
if __name__=='__main__':main()

