"""Audit existing ORCUS RF stretch and stock GPIO-read paths offline only.

No device/HID access, builds, flash output, or modifications to images.
"""
from pathlib import Path
import sys,hashlib,json
ROOT=Path(__file__).resolve().parent
RADIO=0x53028000
PACKET=0x23020000

def mapped(a,copies):
    return next((d+a-f for f,d,n in copies if f<=a<f+n),a)


def rf_probe(rx,mouse,receiver,sensor,Arm):
    from unicorn import UC_HOOK_MEM_WRITE
    ack=mapped(0x0E0C4B8C,receiver.LAYOUT.copies)
    fallback=mapped(0x0E0C5BF8,receiver.LAYOUT.copies)
    apply=mapped(0x0E08C158,sensor.COPIES)
    apply_end=mapped(0x0E08C1C6,sensor.COPIES)
    restore=mapped(0x0E08C9FA,sensor.COPIES)
    restore_end=mapped(0x0E08C99A,sensor.COPIES)
    good=repeat=0
    with Arm(rx,layout=receiver.LAYOUT) as d, Arm(mouse,layout=sensor.LAYOUT) as m:
        m.ends.update([apply_end,restore_end])
        m.uc.mem_map(RADIO,4096)
        writes=[]
        m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,x:writes.append((p-RADIO,z,v)),
                   begin=RADIO,end=RADIO+4095)
        # 8k radio rate mapping in stock 0x0E08C4E0: P=125 and mode=1.
        m.uc.mem_write(0x23007d08,(125).to_bytes(2,'little'))
        m.uc.mem_write(0x23007d00,b'\x01')
        # Only exercise native ACK data semantics; no claim all 256 values are
        # safe to use on air. Exhaustion proves there is no range clamp.
        def expected(p):
            return [(0x54c,4,p),(0x548,4,p-17),(0x544,4,p-16),
                    (0x540,4,0),(0x550,4,0),(0x554,4,p-47),(0x558,4,p-10)]
        for stretch in range(256):
            d.uc.mem_write(0x2300456a,bytes([stretch,1]))
            d.uc.mem_write(PACKET,b'\xa5'*8)
            d.run(ack,PACKET)
            payload=bytes(d.uc.mem_read(PACKET,4))
            assert payload==bytes([3,0xa5,0xaa,stretch])
            # The builder does not clear pending; exact-once producer rules
            # cannot be inferred from these two native primitives.
            assert d.byte(0x2300456b)==1
            for seq in (0,1):
                m.uc.mem_write(0x23007bf2,bytes([seq]))
                m.uc.mem_write(PACKET+0x147,bytes([seq<<1,payload[2],payload[3]]))
                m.uc.mem_write(RADIO,bytes(4096))
                m.put32(RADIO+0x54c,125)
                writes.clear()
                m.setreg('r4',PACKET);m.run(apply)
                assert writes==expected(125+stretch)
                assert m.byte(0x23007bf2)==seq^1 and m.byte(0x23007d01)==1
                good+=1
                # Duplicate with the same one-bit sequence is ignored.
                writes.clear();m.setreg('r4',PACKET);m.run(apply)
                assert not writes and m.byte(0x23007bf2)==seq^1
                repeat+=1
                # The real event-COMPARE3 path invokes this restore variant;
                # here execute just that verified branch, not the whole ISR.
                writes.clear();m.run(restore)
                assert writes==(expected(125) if stretch else [])
        d.stub(fallback,value=0)
        d.uc.mem_write(0x2300456b,b'\0')
        d.uc.mem_write(PACKET,b'\xa5'*8);d.run(ack,PACKET)
        assert bytes(d.uc.mem_read(PACKET,3))==b'\x02\xa5\xa8'
    return dict(ack_runtime=hex(ack),apply_runtime=hex(apply),restore_runtime=hex(restore),
                decoded_values=256,sequence_cases=good,duplicate_cases=repeat,
                receiver_pending_not_cleared_by_builder=True,
                range_checked_by_mouse=False,stock_no_pending_header='0xa8',
                producer_and_end_to_end_delivery_unverified=True)


def gpio_probe(image,M,sensor,Arm,request):
    from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
    from phase_gpio import parse_payload
    ports=(0,1,2,9)
    base=0x5f938000
    with Arm(image,layout=sensor.LAYOUT) as a:
        a.uc.mem_map(base,0x2000)
        def clk(cpu):cpu.setreg('r1',0);return 1234
        # Unrelated time/driver/mode getters are explicit stubs because the
        # complete device boot/state is not simulated. GPIO serializer and
        # actual Group1 command dispatch remain real Thumb instructions.
        a.stub(0xe085ca2,effect=clk)
        a.stub(0xe088858,value=0)
        a.stub(0xe06ffc8,value=1)
        reads=[];writes=[]
        a.add_hook(UC_HOOK_MEM_READ,lambda u,x,p,z,v,d:reads.append((p,z)),begin=base,end=base+0x1fff)
        a.add_hook(UC_HOOK_MEM_WRITE,lambda u,x,p,z,v,d:writes.append((p,z,v)),
                   begin=0x50000000,end=0x5fffffff)
        for n in range(4):
            want_ret={};want_in={}
            for i,p in enumerate(ports):
                want_ret[p]=0x12340000+i+n
                want_in[p]=0xface0000+i+(n<<4)
                a.put32(base+p*0x200+0x40,want_ret[p])
                a.put32(base+p*0x200+0xc,want_in[p])
            reads.clear();writes.clear()
            status,payload=request(a,0x9d,(1,),target=M)
            assert status==0xa0 and len(payload)==47
            value=parse_payload(payload)
            assert value['retain']==want_ret and value['input']==want_in
            assert reads==[(base+p*0x200+reg,4) for reg in (0x40,0xc) for p in ports]
            assert not writes
    return dict(group=1,opcode='0x9d',selector=1,payload_bytes=47,
                cases=4,emulated_gpio_read_count=8,emulated_mmio_writes=0,
                non_gpio_getters_stubbed=True)


def read_sites(image,sensor):
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS,CS_GRP_CALL
    from capstone.arm import ARM_OP_IMM,ARM_OP_REG,ARM_REG_R0
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);md.detail=True
    rd=sensor.READ
    # Exact literal veneer target is resolved, not inferred from its name.
    true=0xe08f210
    false=sensor.READ_VENEER
    assert image.u32(true+4)==rd|1
    assert image.u32(false+4)==0xe06c15d
    targets={rd,true,false}
    found=[]
    for addr in range(image.base,image.end-3,2):
        q=image.get(addr,4)
        if int.from_bytes(q[:2],'little')&0xf800 !=0xf000:continue
        i=next(md.disasm(q,addr,count=1),None)
        if not i or not i.group(CS_GRP_CALL) or i.operands[-1].type!=ARM_OP_IMM:continue
        t=i.operands[-1].imm
        if t not in targets:continue
        val=None
        if t!=false:
            # Walk alternate preceding instruction boundaries, then find the
            # nearest statically resolved write to r0 leading into the call.
            for start in range(addr-2,addr-18,-2):
                seq=list(md.disasm(image.get(start,addr+4-start),start))
                if not seq or seq[-1].address!=addr:continue
                for j in reversed(seq[:-1]):
                    if j.group(CS_GRP_CALL):break
                    _,written=j.regs_access()
                    if ARM_REG_R0 not in written:continue
                    if (j.mnemonic in ('movs','mov','mov.w','movw')
                            and j.operands[-1].type==ARM_OP_IMM):
                        val=j.operands[-1].imm
                    break
                if val is not None:break
            if val is None:raise ValueError(f'unresolved SPI read r0 at {addr:#x}')
        found.append((hex(addr),hex(t),val))
    real=[s for s in found if int(s[1],16)!=false]
    other=[s for s in found if int(s[1],16)==false]
    assert len(real)==27 and len(other)==2
    assert all(s[2]!=0x53 for s in real)
    return dict(real_read_sites=real,non_spi_getter_sites=other,
                actual_spi_veneer=hex(true),descriptor_named_read_veneer_is_not_spi=True,
                frame_counter_0x53_not_found_in_direct_read_sites=True)


def run():
    sys.path.insert(0,str(ROOT/'bin'/'source'))
    from ORCUS import build,target,receiver,sensor,mouse as M
    from superlamzu.hexfile import Image
    from superlamzu.emulation import Arm
    from superlamzu.verify import request
    assert target.RELEASE=='ZERO-beta10'
    manifest=json.loads((ROOT/'release/beta10/installers.json').read_text(encoding='utf8'))
    out={}
    for which in ('stock','beta10'):
        images={}
        for role in ('mouse','receiver_cpurad'):
            path=target.IMAGES[role].path if which=='stock' else build.OUTPUT/build.FILENAMES[role]
            want=target.IMAGES[role].sha256 if which=='stock' else manifest['firmware'][role]['sha256']
            assert hashlib.sha256(path.read_bytes()).hexdigest()==want
            images[role]=Image(path)
        out[which]=dict(rf=rf_probe(images['receiver_cpurad'],images['mouse'],receiver,sensor,Arm),
                        gpio=gpio_probe(images['mouse'],M,sensor,Arm,request))
        if which=='stock':out[which]['sensor']=read_sites(images['mouse'],sensor)
    print(json.dumps(out,indent=2))

if __name__=='__main__':run()
