from pair import *
import shutil,subprocess,zipfile
from mouse23 import mouse
from replay import verify
from routes import transport
from phase_timing_w9 import check_entries

def control(tmp,candidate):
 from replay import init,command
 _,im,fn,_=candidate
 frames=[]
 for mode in (1,11,13,15,2,12,14,16,64):
    with Arm(im,layout=S.LAYOUT) as m:
        st,sensor=init(m,im,fn,mode)
        command(m,fn,0)
        m.put32(M.TIMER+0x304,0x10000);m.run(fn['worker'])
        for op in (None,mode,0):
            raw=command(m,fn,op,3 if op and op>=2 else None)
            assert raw[0]==0xa0 and raw[3]==50
            frames.append(raw)
 (tmp/'thumb.bin').write_bytes(b''.join(frames))
 csc=Path('C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe')
 inputs=[HERE/'Control.cs',ROOT/'control-studio-v3/OrcusTransport.cs',HERE/'NativeProtocol.cs',ROOT/'Advanced.cs',ROOT/'Timings.cs',ROOT/'WiredProtocol.cs']
 def run(*args):
    subprocess.run(list(map(str,args)),cwd=tmp,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
 run(csc,'/nologo','/define:EMULATE','/main:OrcusConfig.Mock','/out:Mock.exe',HERE/'Mock.cs',*inputs)
 run(tmp/'Mock.exe')
 run(csc,'/nologo','/optimize+','/out:W63-Control.exe',*inputs)
 return tmp/'W63-Control.exe'

def archive(folder):
 dest=folder.with_suffix('.zip')
 with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(folder.iterdir()):z.write(p,p.name)
 with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None
    for p in folder.iterdir():assert z.read(p.name)==p.read_bytes()
 print(dest,sha(dest))

def build():
 if not __debug__:raise RuntimeError('assertions required')
 from feedback import check as feedback_check
 assert feedback_check()==json.loads((HERE/'feedback.json').read_text())
 old=baseline()
 check_entries(old,R.LAYOUT,[(EARLY,EARLY+4),(0x23002280,0x2300229c),(0x2300371c,0x23003774),(0x230037f4,0x230037f8),(0x23003810,0x23003814),(0x23003814,0x23003868),(R.CALLBACK,R.CALLBACK_END),(R.CALLBACK_RAM,R.CALLBACK_RAM+208),(0x23002870,0x230028c0),(RF(0x23002870),RF(0x230028c0)),(SETUP,SETUP+148)],
               relocated_edges=[(0x23003836,0x2300373a),(R.IRQ_PATCH,0xe0c57c8)])
 check_entries(Image(T.IMAGES['mouse'].path),S.LAYOUT,[(0xe07c2fe,0xe07c30c),(0x23003856,0x23003860),(0x23004440,0x23004448),(M.SLOT,M.SLOT+8),(0x230043a8,0x230043b0)])
 r=receiver(old)
 candidate=mouse();b,m,fn,_=candidate
 crc=receiver(old,True)
 from probes import probes,late,jitter,stalls,sof_reacquire,airtime_and_cascade,sof_reacquire_short
 from lifecycle_guard import check as lifecycle
 from start_deadline import load as load_model
 from end_epoch import check as end_epoch
 from edge_capture_lab import check as edge_lab
 from sense_guard import check as sense_guard
 from owner_gate import check as owner_gate
 from factory_evidence import check as evidence
 from w52_guard import check as guard52
 from cooldown_guard import check as cooldown_guard
 tests=verify(candidate,r,crc)
 tests['w63_cooldown']=cooldown_guard(candidate)
 tests['factory_evidence']=evidence()
 tests['w52_guard']=guard52(candidate)
 from w53_owner import check as guard53
 tests['w53_guard']=guard53(candidate)
 from w54_rf_claim import check as guard54
 tests['w54_rf_claim']=guard54(candidate,r)
 from fresh_edge_model import check as fresh_edge
 tests['fresh_edge_model']=fresh_edge()
 from tail_queue_regression import check as queue_check
 tests['queue_experiment']=queue_check()
 from ring_bounds_regression import check as ring_check
 tests['ring_bounds']=ring_check()
 from ring_read_regression import check as read_check
 tests['ring_read']=read_check()
 from single_status_regression import check as status_check
 tests['single_status']=status_check()
 tests['owner_gate']=owner_gate(candidate)
 tests['sense_alias']=sense_guard(candidate)
 tests['extended_end_epoch']=end_epoch(candidate)
 tests['edge_capture_lab']=edge_lab(candidate)
 tests['u_model']=load_model('w49_model',HERE.parent/'W49-U-LIFECYCLE-LAB'/'lifecycle_model.py').check()
 tests['u_native']=lifecycle(candidate)
 tests['motion_windows']=probes(candidate)
 tests['late_stages_restored']=late(candidate)
 tests['sof_synthetic']=jitter(r)
 tests['stall_recovery']=stalls(candidate)
 tests['sof_reacquire']=sof_reacquire(r)
 tests['crc_irq_reacquire']=sof_reacquire_short(crc)
 tests['airtime_and_cascade']=airtime_and_cascade(candidate,r,old)
 from resource_replay import run as resource_replay
 tests['resource_evidence']=resource_replay()
 from address_anchor_replay import run as address_anchor
 tests['address_anchor_offline_only']=address_anchor()
 from native_guard import check
 tests['native_same_packet_guard']=check(r)
 from anchor_guard import check as anchor_guard
 tests['address_capture_guard']=anchor_guard(r)
 from epoch_guard import check as epoch_guard
 tests['atomic_epoch_guard']=epoch_guard(receiver_short(old))
 from full_epoch_guard import check as full_epoch_guard
 tests['full_epoch_guard']=full_epoch_guard(r)
 from full_epoch_guard import isolate
 tests['full_epoch_isolation']=isolate(r,m)
 from ack_compare import check as ack_compare
 tests['r26_ack_compare']=ack_compare(receiver_short(old),r)
 from stationary_guard import check as stationary_guard
 tests['stationary_recovery_guard']=stationary_guard(candidate)
 from closure_guard import check as closure_guard
 tests['dual_actuator_guard']=closure_guard(candidate,r)
 from spi_hotpath import check as spi_hotpath
 tests['spi_completion_hotpath']=spi_hotpath(candidate)
 from link_boundary import check as link_boundary
 tests['rf_link_loss_guard']=link_boundary(candidate,r)
 from deadline_guard import check as deadline_guard
 tests['deadline_guard']=deadline_guard(candidate)
 from mode_transition import check as mode_transition
 tests['mode_transition']=mode_transition(candidate)
 from start_deadline import check as start_deadline
 tests['start_deadline']=start_deadline(candidate)
 from commit_atomic import check as commit_atomic
 tests['commit_atomic']=commit_atomic(candidate)
 from rf_expiry import check as rf_expiry
 tests['rf_expiry']=rf_expiry(candidate,r)
 from bank_recovery import check as bank_recovery
 tests['bank_recovery']=bank_recovery(candidate)
 from pulse_end_guard import check as pulse_end_guard
 tests['pulse_end_guard']=pulse_end_guard(candidate)
 from window_epoch_guard import check as window_epoch_guard
 tests['window_epoch_guard']=window_epoch_guard(candidate)
 from vote_atomic import check as vote_atomic
 tests['vote_atomic']=vote_atomic(candidate)
 from wired_period_guard import check as wired_period_guard
 tests['wired_period_guard']=wired_period_guard(candidate)
 from sof_preempt_guard import check as sof_preempt_guard
 tests['sof_preempt_guard']=sof_preempt_guard(candidate)
 from compare_deadline import check as compare_deadline
 tests['compare_deadline']=compare_deadline(candidate)
 from short_launch_guard import check as short_launch_guard
 tests['short_launch_guard']=short_launch_guard(candidate)
 from period_epoch_guard import check as period_epoch_guard
 tests['period_epoch_guard']=period_epoch_guard(candidate)
 from observation_deadline import check as observation_deadline
 tests['observation_deadline']=observation_deadline(candidate)
 from window_owner_guard import check as window_owner_guard
 tests['window_owner_guard']=window_owner_guard(candidate)
 from pre_sample_hotpath import check as pre_sample_hotpath
 tests['pre_sample_hotpath']=pre_sample_hotpath(candidate)
 from probe_gate_replay import check as passive_probe
 tests['passive_probe']=passive_probe(candidate)
 from usb_head_guard import check as usb_head_guard
 tests['usb_head_guard']=usb_head_guard(receiver_r26(old),r)
 from wired_head_guard import check as wired_head_guard
 from start_deadline import load
 tests['wired_head_guard']=wired_head_guard(load('w34_old_mouse',HERE.parent/'W34-R27'/'mouse23.py').mouse()[1],m)
 tests['hardware_model_note']='hardware_model=true denotes the offline-only CRCOK-qualified IRQ timestamp variant, not a hardware DPPI capture. R26 uses no added DPPI channels.'
 tests['offline_only_r18c_routes']=transport(m,crc,old)
 from phase_rf_ack_lifecycle import ordinary
 assert tests['ordinary']==ordinary(crc,m,R,S,Arm)
 tests['routes']=transport(m,r,old)
 tests['recipes']=S.verify(b)
 out=ROOT/'release/W63-R27-V3-DPLL-LAB'
 recovery=ROOT/'release/W63-R27-RECOVERY'

 for p in [out,recovery]:assert not p.exists() and not p.with_suffix('.zip').exists()
 with tempfile.TemporaryDirectory(dir=HERE) as d:
    tmp=Path(d);pub=tmp/'test';back=tmp/'recovery';pub.mkdir();back.mkdir()
    shutil.copy2(control(tmp,candidate),pub)
    shutil.copy2(HERE/'README.md',pub)
    shutil.copy2(HERE/'V3-PORT.md',pub)
    shutil.copy2(HERE/'feedback.json',pub)
    shutil.copy2(HERE/'ATK-REFERENCE-EVIDENCE.md',pub)
    shutil.copy2(HERE/'V3-UPSTREAM-EVIDENCE.md',pub)
    shutil.copy2(HERE/'QY-UPSTREAM-FRAMESYNC.md',pub)
    shutil.copy2(HERE/'dppic133_audit.json',pub)
    shutil.copy2(HERE/'UPSTREAM-W53.md',pub)
    shutil.copy2(HERE/'TAIL-QUEUE.md',pub)
    shutil.copy2(HERE/'SENSOR-EVIDENCE-SUMMARY.md',pub)
    shutil.copy2(HERE/'RECOVERY.md',back)
    report=dict(artifacts={},hardware_tested=False,automatic_flash=False,enabled_by_default=False,
                time_reference='DSTS.SOFFN + GRTC lower envelope at SOF IRQ; stock RADIO ADDRESS-reset TIMER020 CC5 snapshot at qualified ACK',exposure_verified=False, hardware_sof_capture=False, hardware_crc_capture=False, crc_irq_model_only=True, hardware_address_reset_reconstruction=True, physical_validation=False)
    for role,image in [('mouse',m),('receiver_cpurad',r),('receiver_cpuapp',None)]:
        fact=T.IMAGES[role];assert sha(fact.path)==fact.sha256
        dest=tmp/fact.filename
        if role=='mouse':b.write(dest)
        elif image is None:shutil.copy2(fact.path,dest)
        else:dest.write_bytes(hid.render_image(image,fact))
        baseline_im=Image(fact.path);parsed=Image(dest)
        assert parsed.entry==baseline_im.entry and parsed.mem.keys()==baseline_im.mem.keys()
        assert parsed.mem==(image.mem if image is not None else baseline_im.mem)
        report['artifacts'][role]=dict(file=dest.name,sha256=sha(dest))
    assert sha(tmp/T.IMAGES['receiver_cpuapp'].filename)=='d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1'
    for key,name in [('mouse','ORCUS-H20-W63-MOUSE-ONLY'),('receiver','CRYSTAL-8K-R27-RECEIVER-ONLY')]:
        spec=dict(P.PACKAGES[key],name=name+'.exe',title=name+' EXPERIMENT')
        stock,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
        report[key]=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,tmp,report,SEVEN,tmp)
        shutil.copy2(tmp/spec['name'],pub)
        shutil.copy2(stock,back/('STOCK-'+key+'.exe'))
    prior=ROOT/'release/W62-R27-MOTION-SNAPSHOT-LAB'
    assert sha(prior.with_suffix('.zip'))=='ae94cc70ec44b24e325b4e1d007fa7a7003b95848776c86ae2f01c662ddc354d'
    with zipfile.ZipFile(prior.with_suffix('.zip')) as z:
        for name in ['CRYSTAL-8K-R27-RECEIVER-ONLY.exe','ORCUS-H20-W62-MOUSE-ONLY.exe','W62-Control.exe']:
            assert z.read(name)==(prior/name).read_bytes()
            shutil.copy2(prior/name,back)
    assert report['artifacts']['receiver_cpurad']==json.loads((prior/'manifest.json').read_text())['artifacts']['receiver_cpurad']
    (pub/'offline.json').write_text(json.dumps(tests,indent=2))
    report['files']={p.name:sha(p) for p in pub.iterdir()}
    (pub/'manifest.json').write_text(json.dumps(report,indent=2))
    for f in (pub,back):
        (f/'SHA256SUMS.txt').write_text(''.join(sha(p)+'  '+p.name+'\n' for p in sorted(f.iterdir())))
    for src,dest in [(back,recovery),(pub,out)]:
        shutil.copytree(src,dest);archive(dest)
if __name__=='__main__':build()

