"""W8/R7 offline SPI dispatch, USB return paths and RF staging."""
import copy
import json
import phase_hid_pair as pair
import phase_spi_tx_init_candidate as spi
import phase_receiver_record_init_candidate as rf
import phase_usb_submit_lifecycle as usb
from phase_hid_fused import hid, T, assemble

DIGEST = ('17e051d9ef9a951a7a9545928b1a3ae6866608bb066bb6d7830ff8bcbab16a71',
          '38bc151c33ed81fb11e3b4733e1dfe7dfccf45fd43fd92a1bb0cce01d150410b')


def replace(image, edits):
    out = copy.copy(image)
    out.mem = image.mem.copy()
    for address, data in edits:
        assert all(address+i in image.mem for i in range(len(data)))
        out.mem.update(enumerate(data, address))
    out.data = bytes(out.mem.get(a,255) for a in range(out.base,out.end))
    return out


def mouse(image):
    # LDRB zero-extends directly into r8. This value also clears a
    # peripheral event later in the launch path and must remain live.
    a = 0xe06dc4c
    busy = assemble(['ldrb.w r8,[r7]','cmp.w r8,#0'],a) + image.get(a+8,2)
    assert len(busy)==10
    md = spi.Cs(spi.CS_ARCH_ARM,spi.CS_MODE_THUMB|spi.CS_MODE_MCLASS)
    assert list(md.disasm(busy,a))[-1].op_str == '#0xe06dc44'
    # Duplicate position-independent epilogues in the existing branch
    # and padding slots. Preserve both original exits for other callers.
    f = spi.S.flash_source
    edits = [(a,busy)]
    for start,end,n in [(0xe06e0f6,0xe06e100,6),(0x23002c94,0x23002c9e,10)]:
        assert image.get(f(start),10)==assemble([f'b.w #{end:#x}'],start)+bytes.fromhex('00bf')*3
        ep = image.get(f(end),n)
        ins = list(md.disasm(ep,end))
        assert sum(i.size for i in ins)==n and ins[-1].op_str.endswith(('pc}', '#4'))
        assert all('pc' not in i.op_str for i in ins[:-1])
        edits.append((f(start),ep))
    # Reject other direct entries into the overwritten instructions.
    spans = [(a,a+10),(0xe06e0f6,0xe06e100),(0x23002c94,0x23002c9e),
             (f(0x23002c94),f(0x23002c9e))]
    for base,data in [(image.base,image.data)]+[(d,image.get(s,n)) for s,d,n in spi.S.LAYOUT.copies]:
        for lo,hi in spans:
            for dest in range(lo+2,hi):
                assert dest.to_bytes(4,'little') not in data
        for off in range(0,len(data)-3,2):
            h=int.from_bytes(data[off:off+2],'little')
            if h&0xf800 not in (0xe000,0xf000) and h&0xf000!=0xd000 and h&0xf500!=0xb100:
                continue
            ins=next(md.disasm(data[off:off+4],base+off,count=1),None)
            if ins and ins.mnemonic.startswith(('b','cb')) and '#' in ins.op_str:
                try:
                    target=int(ins.op_str.split('#')[-1],0)&~1
                except ValueError:
                    continue
                assert not any(lo<target<hi for lo,hi in spans), (ins.address,target)
    return replace(image,edits)


def receiver(image):
    # Existing allocator returns aligned private records. No publication
    # until after the copy. Keep header, payload bounds and FIFO untouched.
    block = image.get(rf.R.flash_source(rf.A),rf.E-rf.A)
    stores = assemble([f'str r2,[r4,#{i}]' for i in (8,12,16,20)],rf.A)
    assert block.count(stores)==1
    addr = rf.A + block.index(stores)
    code = assemble(['strd r2,r2,[r4,#8]','strd r2,r2,[r4,#16]'],addr)
    assert len(code)==len(stores)==8
    return replace(image,[(rf.R.flash_source(addr),code)])


def verify():
    if not __debug__:
        raise RuntimeError('verification needs assertions')
    builders,(m,r),_ = pair.verify()
    roles = ('mouse','receiver_cpurad')
    for im,role,digest in zip((m,r),roles,DIGEST):
        assert hid.hash_image(im,T.IMAGES[role])==digest
    w,rx = mouse(m),receiver(r)
    audit = rf.static(r,rx)
    a,b = spi.matrix(m),spi.matrix(w)
    assert len(a)==len(b)==12096
    for x,y in zip(a,b):
        assert x[:-2]==y[:-2] and x[-1]==y[-1], [(i,v,z) for i,(v,z) in enumerate(zip(x,y)) if v!=z]
        assert x[-2]-y[-2] in ((1,) if x[0] else (0,1))
    assert spi.lifecycle(m)==spi.lifecycle(w)
    assert spi.interleavings(m,True)==spi.interleavings(w,True)
    paths = usb.explore(m,True)
    assert paths==usb.explore(w,True)
    rows,cost = rf.matrix(r)
    other,newcost = rf.matrix(rx)
    assert rows==other and len(cost)==len(newcost)
    assert all(ok==ok2 and x-y==2*int(ok) for (x,ok),(y,ok2) in zip(cost,newcost))
    assert rf.exhaustion(r)==rf.exhaustion(rx)
    assert rf.interleave(r,True)==rf.interleave(rx,True)
    flow=rf.rf_flow(r,m)
    assert flow==rf.rf_flow(rx,w)
    assert hid.receiver_route(r)==hid.receiver_route(rx)
    assert hid.mouse_life(m,hid.SPECS['mouse'])==hid.mouse_life(w,hid.SPECS['mouse'])
    result = {}
    for key,role,old,new,digest in zip(('mouse','receiver'),roles,(m,r),(w,rx),DIGEST):
        result[key]=dict(baseline_sha256=digest,hex_sha256=hid.hash_image(new,T.IMAGES[role]),
                         changed_bytes=sum(old.mem[k]!=v for k,v in new.mem.items()))
    result['mouse'].update(spi_cases=len(a),usb_cases=list(map(len,paths)))
    result['receiver'].update(audit=audit,records=len(rows),rf_cases=len(flow))
    return builders,(w,rx),result


if __name__=='__main__':
    print(json.dumps(verify()[2],indent=2))

