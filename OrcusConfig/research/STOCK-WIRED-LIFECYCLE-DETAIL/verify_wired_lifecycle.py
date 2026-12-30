"""Ordinary wired mouse USB class readiness / application lifecycle only.
Public standard SDK callbacks, bounded normal virtual CPU; no device, MMIO, firmware changes.
The real USBD message registration/publisher is not located. App delivery is a fixture.
"""
from pathlib import Path
import hashlib,sys,json,struct
HERE=Path(__file__).resolve().parent;R=HERE.parent;ROOT=R.parent
PINS={
'research/STOCK-FUNCTION-MAP-USB/catalog.json':'16e175fed69ac43abf3736a77dfebdbef8b782be7f4b4436f88a1af80e7c6c37',
'research/STOCK-FUNCTION-MAP-USB/audit.py':'4d988c0a18163644fdd9511533bf752a08d429a3934bf3b95d0102a7f34ca1e2',
'research/W151-LAB/audit151.py':'780611c2f41019e788235e61c65dcfca2b555df473460d2082af0c4cf9aa12b4',
'research/W151-LAB/evidence.json':'ec2e7f2865790c447577815304ef503f7935800c87bfcd8668b2f90439258ec8',
'research/W152-LAB/audit152.py':'4bfdbbce8e54f16e1b42847361277a177984a0256c98cc4309d8cec7c9d9d13e',
'research/W153-LAB/evidence.json':'6738d073aad8f81d7ee10cf18080d2f7dd471a88ab4f07e97a4379e5d4c6ec51',
'research/W154-LAB/evidence.json':'d0c8ea6d54eb942d65b032c15561269a6582c1fd9b492c4c4e407df529abf681',
'research/STOCK-IDLE-LIFECYCLE-DETAIL/evidence.json':'f23b017c8d20999db9c69198dd5d8859522d5fd9bf0f85a84f33351f7ac36546',
'research/STOCK-FUNCTION-MAP-MASTER-V4/master.json':'b83a4ed7f7a29a64a8a21e0974125e4e5de8c982e25a777316a58eb8d567e008',
'phase_usb_submit_lifecycle.py':'a5b959c83bf6f7e8e752ff02fb6c0d4c8ff1fcc6f1364936378f9775e426f554',
'phase_usb_submit_copy_candidate.py':'87dfe0c0c33032ab0e1361bb30a0dd48243c7c8b481e0d24135ce3b2db9f2b72'}
SDK_ROOT='https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/'
SDK_REFERENCES=[SDK_ROOT+'include/zephyr/usb/usbd_msg.h',
    SDK_ROOT+'include/zephyr/usb/class/usbd_hid.h',SDK_ROOT+'include/zephyr/usb/usbd.h']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for p,h in PINS.items():assert sha(ROOT/p)==h,p
sys.path.insert(0,str(R/'W151-LAB'))
from audit151 import Arm,S,pinned,setup,publish,worker,body,nodes,payload,depth,observe_calls,MODE,BUSY,CONNECTED,Q,EQ,SUSPEND,RESUME
from phase_usb_submit_lifecycle import CLASS,CLASS_DATA,CONFIG,DEVICE,MESSAGE,CALLBACK_TABLE,LIFE
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
LOOKUP=0xe0731a8;READY_CB=0xe08053c;ENABLE=0xe0825a4;DISABLE=0xe082582
CLASS_SUSPEND=0xe0824b4;CLASS_RESUME=0xe0825e6
ENABLE_STOP=0xe0825d6;OPAQUE_ENABLE_TAIL=0xe07da7c
RECORD=0x23006db4;READY_BYTE=RECORD+0x5a;READY_MARK=RECORD+0x58
SAVED_MODE=0x2300e6fb;SOURCE_GATE=0x2300bb8c;SOURCE_MARK=0x2300a7f0
SET_CLEAR=0xe08047c;SOURCE_CLEAR=0xe06df48;SOURCE_SET=0xe06df14;RING_RESET=0xe08048a
FOLLOW=(0xe06d6f8,0xe06d734,0xe070018,0xe070084,0xe0700dc)
STACK_ENABLE=0xe08175a;STACK_DISABLE=0xe0817b6
MAPPED_EVENTS={0:'vbus-ready',1:'vbus-removed',2:'resume',3:'suspend',4:'reset',5:'configuration'}
def raw(im,a,n):return im.get(S.flash_source(a)if a>=0x23000000 else a,n)
def u32(im,a):return int.from_bytes(raw(im,a,4),'little')
def ins(im,a):
    i=next(Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(raw(im,a,4),a,1))
    return i.mnemonic,i.op_str
def static(stock,new):
    old=json.loads((R/'STOCK-FUNCTION-MAP-MASTER-V4/master.json').read_text('utf-8-sig'))
    old_entries={int(e['entry_address'],16)for e in old['catalogue']if e['image_role']=='mouse_cpurad'}
    old_anchors={int(e['address'],16)for e in old['nonentry_anchors']if e['image_role']=='mouse_cpurad'}
    api=u32(stock,CONFIG+8);assert api==u32(new,CONFIG+8)==0x23007030
    for off,a in ((0x14,CLASS_SUSPEND),(0x18,CLASS_RESUME),(0x20,ENABLE),(0x24,DISABLE)):
        assert u32(stock,api+off)==u32(new,api+off)==(a|1)
    assert u32(stock,CALLBACK_TABLE)==u32(new,CALLBACK_TABLE)==(READY_CB|1)
    assert u32(stock,0xe0731d4)==u32(new,0xe0731d4)==RECORD
    assert u32(stock,0xe06df60)==u32(new,0xe06df60)==SOURCE_GATE
    assert u32(stock,0xe06df64)==u32(new,0xe06df64)==SOURCE_MARK
    assert ins(stock,0xe080540)==('bl','#0xe0731a8')
    assert ins(stock,0xe0825ce)==('blx','r3') and ins(stock,0xe0825a0)==('bx','r3')
    assert ins(stock,0xe0733fe)==ins(stock,0xe0734b2)==('bl','#0xe06df48')
    assert ins(stock,0xe073476)==('bl','#0xe06d6f8')
    assert raw(stock,CLASS_SUSPEND,2)==raw(stock,CLASS_RESUME,2)==b'\x70\x47'
    assert raw(stock,0xe0733be,6)==raw(new,0xe0733be,6)==bytes([45,43,28,35,39,3])
    assert raw(stock,0xe07345c,4)==raw(new,0xe07345c,4)==bytes([20,16,25,2])
    # Initial normal SDK message callback field only (no private fields or scanning).
    # Its zero static value is not evidence that actual startup never registers a callback.
    assert u32(stock,DEVICE+0x1c)==u32(new,DEVICE+0x1c)==0
    entries=[]
    for label,a,n,g,note in (
      ('ordinary_mouse_class_ready_record_lookup',LOOKUP,0x28,'N+','ordinary registered mouse class lookup; no unknown device branch exercised'),
      ('ordinary_registered_iface_ready_callback',READY_CB,0x1e,'N+','sets per-class ready byte; transition to true sets an additional existing ordinary marker'),
      ('ordinary_generic_class_enable_prefix',ENABLE,ENABLE_STOP-ENABLE,'N+','normal active bit / callback true; stop before opaque additional service'),
      ('ordinary_generic_class_disable',DISABLE,0x22,'N+','normal active bit clear / callback false'),
      ('ordinary_generic_class_suspended_noop',CLASS_SUSPEND,2,'N+','confirmed one-instruction return; class ready state unchanged'),
      ('ordinary_generic_class_resumed_noop',CLASS_RESUME,2,'N+','confirmed one-instruction return; class ready state unchanged'),
      ('ordinary_lifecycle_clear_source_gate_and_mark',SOURCE_CLEAR,0x16,'N+','normal source gate and mark clear; not source FIFO flush'),
      ('ordinary_source_gate_atomic_store',SET_CLEAR,0x0e,'N+','existing normal software atomic store invoked by source clear'),
      ('ordinary_application_lifecycle_consumer',LIFE,0x10c,'N+','existing recognized app events0..5; ordinary lower services stubbed, real message publisher not located'),
      ('ordinary_1unit_request_existing_boundary',FOLLOW[0],0x20,'B','confirmed normal app direct caller; actual request implementation not executed here')):
        b=raw(stock,a,n);assert b==raw(new,a,n)
        status='existing_entry_evidence_upgrade' if a in old_entries else 'prior_nonentry_anchor_promotion'if a in old_anchors else'new_ordinary_entry_or_boundary'
        entries.append(dict(label=label,address=hex(a),comparison_span_not_function_length=n,grade=g,meaning=note,status=status,
           sha256=hashlib.sha256(b).hexdigest(),stock_W134_equal=True,
           complete_one_instruction_return=a in (CLASS_SUSPEND,CLASS_RESUME),complete_nontrivial_function_claim=False))
    return dict(entries=entries,ordinary_sdk_references=SDK_REFERENCES,matched_public_sdk_names_are_reference_not_actual_message_emitter_proof=True,
      application_msg_types_reference_only=MAPPED_EVENTS,registered_HID_iface_ready_pointer=hex(READY_CB|1),
      existing_ordinary_class_api_slots={'enable':hex(ENABLE|1),'disable':hex(DISABLE|1),'suspended':hex(CLASS_SUSPEND|1),'resumed':hex(CLASS_RESUME|1)},
      newly_identified_app_direct_followup_call_anchor=dict(address='0xe073476',target=hex(FOLLOW[0])),
      initial_USBD_application_callback_field_zero=True,actual_USBD_app_callback_registration_publisher_known=False)
class Lab:
    def __init__(self,image,m):
        self.m=m;self.f=setup(m,True,result='ok')
        self.trace=observe_calls(m,(READY_CB,LOOKUP,ENABLE,DISABLE,CLASS_SUSPEND,CLASS_RESUME,
           0xe0825d0,OPAQUE_ENABLE_TAIL,SOURCE_CLEAR,SET_CLEAR,RING_RESET,SUSPEND,RESUME,STACK_ENABLE,STACK_DISABLE)+FOLLOW)
        assert m.u32(CLASS_DATA+4)==CALLBACK_TABLE
        assert m.u32(CALLBACK_TABLE)==READY_CB|1 and m.u32(RECORD)==CLASS
        self.disable();self.enable()
        assert m.byte(READY_MARK)==1
        # Known legitimate ordinary report A accepted by the existing endpoint fixture; B remains
        # actual owned source heap node. No fabricated hardware completion/cancel.
        assert publish(m,body(1,5,-3))==1;worker(m)
        assert publish(m,body(-1,8,2))==1
        assert depth(m)==1 and m.u32(BUSY)==1 and len(nodes(m))==1
        self.ring=bytes(m.uc.mem_read(Q,640))
        self.source_fifo=bytes(m.uc.mem_read(EQ,16))
        self.source_owner=nodes(m)[0];self.source_payload=payload(m,self.source_owner)
        # Existing normal recovery source-gate/time path; actual time service remains fixture.
        m.stub(0xe085ca2,value=1000);m.run(SOURCE_SET)
        assert m.u32(SOURCE_GATE)==1 and any(m.uc.mem_read(SOURCE_MARK,8))
        self.trace.clear()
    def names(self):return [a[0]for a in self.trace]
    def assert_ready_callback(self,want):
        a=[x for x in self.trace if x[0]==READY_CB]
        assert a and a[-1][1:3]==(CLASS,want)
        assert LOOKUP in self.names() and self.m.byte(READY_BYTE)==want
    def enable(self):
        m=self.m;self.trace.clear()
        a=m.u32(m.u32(CONFIG+8)+0x20)&~1;assert a==ENABLE
        # Existing generic normal ready callback has executed when reaching this point.
        # Stop before an additional opaque service tail; do not simulate or skip its behavior.
        m.ends.add(ENABLE_STOP);m.run(a,CONFIG);m.ends.remove(ENABLE_STOP)
        self.assert_ready_callback(1)
        assert 0xe0825d0 in self.names() and OPAQUE_ENABLE_TAIL not in self.names()
        assert m.u32(CLASS_DATA+0x10)&1
    def disable(self):
        m=self.m;self.trace.clear()
        a=m.u32(m.u32(CONFIG+8)+0x24)&~1;assert a==DISABLE
        m.run(a,CONFIG);self.assert_ready_callback(0)
        assert not m.u32(CLASS_DATA+0x10)&1
    def cls_power(self,which):
        m=self.m
        a=m.u32(m.u32(CONFIG+8)+(0x14 if which=='suspend' else 0x18))&~1
        assert a==(CLASS_SUSPEND if which=='suspend'else CLASS_RESUME)
        b=(m.byte(READY_BYTE),m.u32(CLASS_DATA+0x10),m.byte(READY_MARK),m.u32(BUSY))
        self.trace.clear();m.run(a,CONFIG)
        assert self.names()==[a] and b==(m.byte(READY_BYTE),m.u32(CLASS_DATA+0x10),m.byte(READY_MARK),m.u32(BUSY))
    def state(self):
        m=self.m
        assert bytes(m.uc.mem_read(Q,640))==self.ring and depth(m)==1
        assert bytes(m.uc.mem_read(EQ,16))==self.source_fifo and nodes(m)==[self.source_owner]
        assert payload(m,self.source_owner)==self.source_payload
        return dict(mode=m.byte(MODE),saved_prior_mode=m.byte(SAVED_MODE),connected=m.byte(CONNECTED),
             mouse_ready=m.byte(READY_BYTE),mouse_class_software_active=bool(m.u32(CLASS_DATA+0x10)&1),
             busy=m.u32(BUSY),ring_depth=depth(m),source_depth=len(nodes(m)),source_owner_and_payload_unchanged=True,
             source_gate=m.u32(SOURCE_GATE),source_mark_nonzero=any(m.uc.mem_read(SOURCE_MARK,8)))
    def application(self,event,preceding):
        if preceding=='enable':self.enable()
        if preceding=='disable':self.disable()
        if preceding in ('suspend','resume'):self.cls_power(preceding)
        self.state() # preceding normal class callback did not retire ordinary ring/FIFO.
        self.trace.clear()
        m=self.m
        # SDK ordinary application delivery input (not a proven original publisher).
        m.uc.mem_write(MESSAGE,struct.pack('<II',event,1 if event==5 else 0))
        m.run(LIFE,DEVICE,MESSAGE)
        out=self.state();calls=self.names()
        assert RING_RESET not in calls and SUSPEND not in calls and RESUME not in calls
        out.update(event=MAPPED_EVENTS[event],event_number=event,preceding_class_callback=preceding,
            actual_source_clear_calls=calls.count(SOURCE_CLEAR),
            actual_source_gate_atomic_clear_calls=calls.count(SET_CLEAR),
            ordinary_ring_reset_or_owner_suspend_resume_calls=0,
            existing_opaque_followup_calls=[hex(a)for a in calls if a in FOLLOW],
            external_stack_enable_disable_calls=[hex(a)for a in calls if a in (STACK_ENABLE,STACK_DISABLE)])
        assert out['actual_source_clear_calls']==out['actual_source_gate_atomic_clear_calls']
        return out
def run(image):
    cases=[
      ('class_ready_suspend_resume',False,[(3,'suspend'),(2,'resume')],[(3,1,1,2),(2,1,0,2)],
         [[FOLLOW[0]],[FOLLOW[1]]],[0,1]),
      ('conditional_duplicate_suspend',False,[(3,'suspend'),(3,'suspend'),(2,'resume')],[(3,1,1,2),(3,1,1,3),(3,1,0,3)],
         [[FOLLOW[0]],[],[]],[0,0,1]),
      ('class_not_ready_suspend_resume',True,[(3,'suspend'),(2,'resume')],[(3,1,1,2),(2,0,0,2)],
         [[],[0xe070084]],[0,2]),
      ('ordinary_reset_configure',False,[(4,'disable'),(5,'enable')],[(1,1,1,0),(2,0,0,0)],
         [[0xe070018],[0xe070084]],[0,1]),
      ('ordinary_remove_attach_configure',False,[(1,'disable'),(0,None),(5,'enable')],[(0,1,1,0),(1,1,1,0),(2,0,0,0)],
         [[0xe0700dc],[0xe070018],[0xe070084]],[0,0,1]),
      ('same_mode_reconfigure_notification',False,[(5,None)],[(2,1,1,0)],[[]],[0])]
    rows=[]
    for name,unready,steps,expect,follows,clears in cases:
        with Arm(image,layout=S.LAYOUT)as m:
            a=Lab(image,m)
            if unready:a.disable()
            traces=[]
            for ev,pre in steps:traces.append(a.application(ev,pre))
            assert [(x['mode'],x['busy'],x['source_gate'],x['saved_prior_mode'])for x in traces]==expect,(name,traces)
            assert [[int(a,16)for a in x['existing_opaque_followup_calls']]for x in traces]==follows
            assert [t['actual_source_clear_calls']for t in traces]==clears
            assert [x['source_mark_nonzero']for x in traces]==[bool(t[2])for t in expect]
            assert all(x['ring_depth']==1 and x['source_depth']==1 for x in traces)
            if name=='ordinary_remove_attach_configure':
                assert [x['connected']for x in traces]==[0,1,1]
                assert [x['external_stack_enable_disable_calls']for x in traces]==[[hex(STACK_DISABLE)],[hex(STACK_ENABLE)],[]]
            else:assert all(x['connected']==1 and not x['external_stack_enable_disable_calls']for x in traces)
            rows.append(dict(case=name,steps=traces,ring_and_source_entire_selected_state_retained=True,
               actual_hardware_cancel_delivery_or_full_followup_not_executed=True))
    return rows
def main():
    im,stock=pinned();stat=static(stock,im);a=run(stock);b=run(im)
    assert a==b and len(a)==6
    print(json.dumps(dict(scope='normal wired mouse standard USB class API, scoped app callback, known ordinary virtual state only',
        source_pins=PINS,static=stat,native_stock_W134_equal=True,application_cases_per_image=len(a),
        ordinary_application_event_callbacks_per_image=sum(len(x['steps'])for x in a),cases=a,
        actual_USBD_application_message_publish_and_registration_proven=False,
        conditional_duplicate_suspend_physical_reachability_proven=False,
        actual_enable_tail_followups_and_hardware_cancel_proven=False,
        hardware_tested=False,device_access=False,firmware_generated=False),indent=2,ensure_ascii=True))
if __name__=='__main__':main()

