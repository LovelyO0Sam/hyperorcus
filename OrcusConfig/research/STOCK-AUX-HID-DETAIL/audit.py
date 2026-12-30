"""Normal mouse + standard auxiliary HID software submit fixture only.
No device IO, no physical USB, no unknown callback execution, no firmware edit.
"""
import sys,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
R=HERE.parent
PINS={
    'research/W153-LAB/audit153.py':'05661f2fa5beeea67b8cd41db1881a4cbe6036da9dd7db0f69643c98820ceba2',
    'research/W152-LAB/audit152.py':'4bfdbbce8e54f16e1b42847361277a177984a0256c98cc4309d8cec7c9d9d13e',
    'phase_usb_submit_lifecycle.py':'a5b959c83bf6f7e8e752ff02fb6c0d4c8ff1fcc6f1364936378f9775e426f554',
    'research/STOCK-FUNCTION-MAP-USB/catalog.json':'16e175fed69ac43abf3736a77dfebdbef8b782be7f4b4436f88a1af80e7c6c37',
}
for path,digest in PINS.items():
    assert hashlib.sha256((R.parent/path).read_bytes()).hexdigest()==digest,path
sys.path.insert(0,str(R/'W153-LAB'))
from audit153 import (Arm,S,pinned,CTRL,CTRL_DATA,DEVICE,SOF_POST,DT,MUTEX,MLOCK,MUNLOCK,API,ALLOC,INNER_ENQUEUE,UC_HOOK_CODE,current)
from phase_usb_submit_lifecycle import REGISTER,FREE
MOUSE=0xe088e98
AUX=0xe088e70
MC=0x23006ff4
AC=0x23006fb8
# Only these known ordinary class tables and submit/lock ranges.
RANGES=((API,0x94),(0xe0823c6,0x36),(0xe082bac,0x50),(0xe08326a,0x40),(0xe083034,0x1c),(0xe083162,0x12))
def static(stock,im):
    assert all(stock.get(a,n)==im.get(a,n)for a,n in RANGES)
    rows=[]
    for image in (stock,im):
        pair=[]
        for hid,cb,name in ((MOUSE,0xe089754,'mouse'),(AUX,0xe089730,'auxiliary')):
            cfg=image.u32(hid+4)
            pair.append(dict(name=name,class_object=hex(hid),hid_config=hex(cfg),hid_data=hex(image.u32(hid+0x10)),
                 class_api=hex(image.u32(hid+8)),descriptor_allocation_context=hex(image.u32(cfg+0xc)),
                 known_ordinary_completion_pointer=hex(image.u32(cb+0x18)),sof_callback_pointer=hex(image.u32(cb+0x20))))
        assert pair[0]['class_api']==pair[1]['class_api']==hex(0xe089968)
        assert pair[0]['hid_data']!=pair[1]['hid_data']
        assert pair[0]['descriptor_allocation_context']!=pair[1]['descriptor_allocation_context']
        assert pair[1]['sof_callback_pointer']=='0x0'
        rows.append(pair)
    assert rows[0]==rows[1]
    return dict(known_ordinary_class_pair=rows[0],
                verified_stock_W134_ordinary_submit_and_lock_spans=[dict(address=hex(a),size=n)for a,n in RANGES],
                opaque_vendor_payload_not_examined=True)
def run(im,speed,aux_first):
    with Arm(im,layout=S.LAYOUT)as m:
        # Registration mutex service stub: sequential setup only as prior W152.
        m.stub(MLOCK,value=0);m.stub(MUNLOCK,value=0);m.stub(0xe081632,value=speed)
        # Exact known ordinary descriptors / keyboard-consumer class; no third vendor class registration.
        for c,d,n,cb in ((MOUSE,0xe08a09f,0x5b,0xe089754),(AUX,0xe089ffc,0xa3,0xe089730)):
            assert m.run(REGISTER,c,d,n,cb)==0
        cn=0x23006d2c+speed*0x14
        m.put32(DEVICE+(0x58 if speed==0 else 0x60),cn)
        assert m.byte(m.u32(cn+4)+5)==1
        for a in (0x230094e8+speed*0x48,0x230094e8+speed*0x48+0x18):
            c=m.u32(m.u32(a+4));assert m.run(0xe082086,DEVICE,c,speed,1)==0
        assert m.u32(MC+4)==m.u32(AC+4)==DEVICE
        assert m.u32(DEVICE+0x18)==CTRL
        m.uc.mem_write(DEVICE+0x34,b'\2');m.uc.mem_write(DEVICE+0x3c,b'\1')
        m.put32(CTRL_DATA+0x9c,DEVICE);m.put32(CTRL_DATA+0x98,SOF_POST|1)
        m.stubs.pop(MLOCK);m.stubs.pop(MUNLOCK)
        # Original ordinary software controller init, stop before physical driver.
        m.ends.add(0xe083436);m.run(0xe0832aa,CTRL);m.ends.remove(0xe083436)
        assert m.u32(MUTEX)==m.u32(MUTEX+4)==MUTEX and m.u32(MUTEX+8)==m.u32(MUTEX+0xc)==0
        m.uc.mem_write(DT,bytes(200));current(m,DT,-8) # explicit single caller context, not aux producer identity
        api=m.u32(CTRL+8)
        for off in (0x34,0x2c,0x18):m.stub(m.u32(api+off)&~1,value=0)
        assert m.run(0xe082d1c,CTRL,SOF_POST|1,DEVICE)==0
        assert m.run(0xe082c8a,CTRL)==0
        # Valid hypothetical configured distinct IN EPs. Static template uses 0x81 for both.
        # Only the ordinary aux bus assignment bytes in VIRTUAL RAM are supplied as fixture.
        for a in (0x230079aa,0x230079b1):
            assert m.byte(a+2)==0x81
            m.uc.mem_write(a+2,b'\x82')
        eps={}
        for c,ep,packet in ((MOUSE,0x81,8),(AUX,0x82,64)):
            m.uc.mem_write(S.LAYOUT.stack,b'\1\0\0\0')
            assert m.run(0xe082a30,CTRL,ep,3,packet)==0
            e=m.run(0xe08284e,CTRL,ep)
            assert e and m.byte(e+0x18)==ep and m.byte(e+0x14)&1
            eps[c]=e
        assert eps[AUX]!=eps[MOUSE]
        for c in (MOUSE,AUX):m.put32(m.u32(c+0x10)+0x10,1) # active ordinary class fixture
        m.stub(0xe0816f2,value=0)
        descs=[0x23020080,0x230200c0];al=[];lock=[];inner=[];free=[]
        def alloc(c):
            d=descs[len(al)]
            al.append((c.reg('r0'),c.reg('r1'),d))
            c.uc.mem_write(d,bytes(32));c.uc.mem_write(d+8,b'\1')
            return d
        m.stub(ALLOC,effect=alloc)
        m.stub(FREE,effect=lambda c:free.append(c.reg('r0'))or 0)
        m.add_hook(UC_HOOK_CODE,lambda uc,p,n,_:lock.append((m.reg('r0'),m.reg('r1'),m.reg('r2'),m.reg('r3'))),begin=MLOCK,end=MLOCK)
        m.add_hook(UC_HOOK_CODE,lambda uc,p,n,_:inner.append((m.reg('r0'),m.reg('r1'),m.reg('r2'))),begin=INNER_ENQUEUE,end=INNER_ENQUEUE)
        # Standard consumer release or standard keyboard all-keys-released report; no vendor IDs.
        # Mouse ordinary one-count relative motion. No physical I/O or aux callback.
        aux_report=b'\1\0\0' if aux_first else b'\3'+bytes(8)
        ordinary=[(AUX,aux_report),(MOUSE,b'\0\0\1\0\0\0\0\0')]
        if not aux_first:ordinary.reverse()
        expect={};output=[]
        for i,(c,b) in enumerate(ordinary):
            buf=0x23021000+i*32;d=descs[i];m.uc.mem_write(buf,b)
            assert m.run(API,c,len(b),buf)==0
            ctx=m.u32(m.u32(c+4)+0xc)
            assert al[-1][0]==ctx and al[-1][2]==d
            assert lock[-1][0]==MUTEX and lock[-1][2:]==(0xffffffff,0xffffffff)
            assert inner[-1]==(CTRL,eps[c],d)
            assert m.u32(MUTEX+8)==m.u32(MUTEX+0xc)==0 # original unlock completed
            assert m.u32(d+0xc)==m.u32(d+0x14)==buf and bytes(m.uc.mem_read(buf,len(b)))==b
            assert int.from_bytes(m.uc.mem_read(d+0x1a,4),'little')==(MC if c==MOUSE else AC)
            expect[c]=d
            assert all(m.u32(ep)==m.u32(ep+4)==expect.get(hid,0)for hid,ep in eps.items())
            output.append(dict(class_role='mouse' if c==MOUSE else 'auxiliary-standard',
                  input_report_bytes=len(b),allocation_context=hex(ctx),native_mutex_address=hex(lock[-1][0]),
                  native_mutex_wait_argument='K_FOREVER (original ABI)',controller=hex(CTRL),endpoint_queue=hex(eps[c]),
                  other_accepted_queue_preserved=True,lock_returned_to_unowned=True))
        assert len(lock)==len(inner)==2 and not free
        assert al[0][0]!=al[1][0]
        return dict(speed_fixture=speed,auxiliary_first=aux_first,ordinary_submissions=output,
                    both_queued_without_completion=True,distinct_software_endpoint_queues=True,
                    same_software_controller_and_mutex=True,single_caller_context_fixture=True,
                    active_endpoint_assignment_fixture=True,no_physical_usb_or_completion_callback=True)
def main():
    im,stock=pinned()
    s=static(stock,im);a=[run(stock,speed,order)for speed in (0,1)for order in (True,False)]
    b=[run(im,speed,order)for speed in (0,1)for order in (True,False)]
    assert a==b
    print(json.dumps(dict(ordinary_static=s,stock=a,W134=b,ordinary_cases=8,source_pins=PINS,
        conclusion='Both ordinary classes can enqueue independent endpoint queues while another is pending, with the same serialized native controller mutex. Conditional mutex wait is possible for concurrent callers, but producer identity/priority, physical endpoint arbitration, actual contention and latency are unknown.',
        no_device_io=True,no_firmware_output=True,no_vendor_reports=True),indent=2))
if __name__=='__main__':main()
