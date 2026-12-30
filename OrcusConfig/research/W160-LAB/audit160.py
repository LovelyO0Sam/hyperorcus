"""Verify local public source references, without executing foreign firmware.
Only already downloaded source/docs and existing ordinary W reports are read.
No network, device, protected material, binary analysis or firmware generation.
"""
from pathlib import Path
import hashlib,json
from event_reference import tests
HERE=Path(__file__).resolve().parent;R=HERE.parent;H=R/'HY41-FRAME-LAB';REF=H/'refs'
PINS={
 'HY41-FRAME-LAB/UPSTREAM-EVIDENCE.md':'ef6f46afd6e6ce31f700621eab298656f745d4f6b1d86bf844167a35521f5100',
 'HY41-FRAME-LAB/refs/rawm/README.md':'d496236629b93a7e10993c974838899478835ac948724e66bcacade9a1d110ee',
 'HY41-FRAME-LAB/refs/rawm/STATUS.md':'1e1ce3cde08f7350fd080170009d0782857e3a6fd7909b56eaede35ce1af0db6',
 'HY41-FRAME-LAB/refs/rawm/nodes/h20/mouse/src/main.c':'f0c4f6930181e98d1e4434f2d4cbb56f00be43aa449929e6903f1a049a8374d7',
 'HY41-FRAME-LAB/refs/rawm/nodes/h20/common/src/usb_dev.c':'a7d8d6ee2d6441ee2de66dd36a33c052efac66a625c8d01a072e9ab58b4de0e4',
 'HY41-FRAME-LAB/refs/rawm/nodes/h20/common/src/hid_desc.c':'cb707d1228f39fce19bdaf7dc1d153b57e2e463b5505f4091d6e748a488e2871',
 'HY41-FRAME-LAB/refs/rawm/nodes/h20/dongle/src/main.c':'38719b76249a64cb050d6be87894e9302953aa4113ba655e801815cd8246d6cf',
 'HY41-FRAME-LAB/refs/dareu/firmware/main.c':'c9390cf2b869d0c9eaa5bca92ff7403078e0b75d72556c3c08f54503a9f42b2d',
 'HY41-FRAME-LAB/refs/dareu/firmware/usb.c':'dda7f53c2eda7fd256f50573cb5830438773b065d8f27937ed7afa4ae22d9397',
 'HY41-FRAME-LAB/refs/dareu/docs/default.md':'505995be89dea60904dde523cd37b01d0da8fe888a41c628eb4e94e23f80d4a6',
 'HY41-FRAME-LAB/refs/zaunkoenig/main.c':'7529f79479d6457f9a8a18b44a4bd0b3178135a1dc6bc98ef14056bfc13ffa2c',
 'HY41-FRAME-LAB/refs/titan1/firmware/main.c':'ccc3fd14dccce1c66f45010769911659877df77417f73b7ed696caedebf00f0f',
 'W159-LAB/REPORT.md':'34ac14d89d07f6f22f487f36d8b6905eb4162bb3741c283899895397883fcf70',
 'W152-LAB/REPORT.md':'ef9a76ee26830b834e7c5aa76811f559c9840474efce8ea824400a7555836d76',
 'W154-LAB/REPORT.md':'167f38cae074d20dc6ea1912ca8f91fe27981bbefa020f1e547f388c9955ea29',
}
HYPER=Path(r'D:\code\hyperdrako');HPINS={'README_rlock.md':'e437d3795053a613569ff55e291d69099efe96e448e7b9fa74428159dd2009eb','README_e2e_polling.md':'e310ce85f09b1564c44e8900a37762cf1b412367cf5faeb4d91dfcef04209921'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def txt(p):return p.read_text('utf-8-sig')
def ordered(s,*strings):
 previous=-1
 for x in strings:
  n=s.index(x,previous+1);assert n>previous;previous=n

def source_facts():
 for p,h in PINS.items():assert sha(R/p)==h,p
 for p,h in HPINS.items():assert sha(HYPER/p)==h,p
 provenance=txt(H/'UPSTREAM-EVIDENCE.md')
 for commit in ('eec154d','c2ba353','696f6a7','8bd978f'):assert commit in provenance
 mouse=txt(REF/'rawm/nodes/h20/mouse/src/main.c');usb=txt(REF/'rawm/nodes/h20/common/src/usb_dev.c')
 hid=txt(REF/'rawm/nodes/h20/common/src/hid_desc.c');dongle=txt(REF/'rawm/nodes/h20/dongle/src/main.c')
 status=txt(REF/'rawm/STATUS.md');assert 'hardware ainda' in status
 ordered(mouse,'k_timer_init(&tick','k_timer_start(&tick, K_USEC','while (true)','uint8_t b = (uint8_t)atomic_get(&buttons)','k_timer_status_sync(&tick)','m54_sensor_read(&dx, &dy)','m.buttons = b;','ipc_service_send(&ept')
 ordered(dongle,'m54_acc_add(&acc','k_sem_give(&data_ready)','k_sem_take(&data_ready','m54_usb_send_pending(hid, &acc)')
 ordered(usb,'static void report_done','k_sem_give(&report_free)','void m54_usb_send_pending','k_sem_take(&report_free, K_MSEC(2))','m54_acc_take(acc, m54_report)','hid_device_submit_report(hid, 7, m54_report) != 0','k_sem_give(&report_free);','return;')
 ordered(hid,'*acc -= v','void m54_acc_add','acc->buttons = buttons','bool m54_acc_take','take(&acc->dx, 32767)','r[0] = acc->buttons','take(&acc->wheel, 127)','acc->dirty = acc->dx || acc->dy || acc->wheel || acc->pan')
 # Source-derived ordinary counterexamples, explicitly not compiled/executed in
 # the public implementation. Two button samples before take expose last-state
 # collapsing; one wheel delta taken before rejected submit is not restored in
 # the known error branch. This is an interface mismatch, not a live defect rate.
 d=txt(REF/'dareu/firmware/main.c');du=txt(REF/'dareu/firmware/usb.c');dd=txt(REF/'dareu/docs/default.md')
 ordered(d,'for (;;) {','usb_poll();','wheel_poll();','if (ticks == last)','continue;','last = ticks;','pending.buttons = now.buttons;','pending.x = accumulate','if (last - last_tx >= REPORT_MS','usb_report(&pending)) {','last_tx = last;','pending.x = pending.y = pending.wheel = pending.pan = 0;')
 ordered(du,'bool usb_report(', 'return false;', 'return true;');assert 'USB keeps its 1 ms interval' in dd
 m1=txt(REF/'zaunkoenig/main.c');t1=txt(REF/'titan1/firmware/main.c')
 assert 'sync to usb frames (1ms)' in m1 and 'sync to 125us intervals' in m1 and 'untransmitted data still in bank' in m1
 assert 'while (!(UDINT & _BV(SOFI)))' in t1 and 'wheel_task();' in t1
 hypo=txt(HYPER/'README_rlock.md');assert 'With no live grid' in hypo and 'LOCKED on the user\'s mouse at 4 and 8 kHz' in hypo and 'sleep / wake not yet reported' in hypo
 ep=txt(HYPER/'README_e2e_polling.md');assert 'scan timer' in ep and 'separate and not synchronised' in ep
 return dict(public_snapshots_provenance='Existing HY41 source snapshots; no network update; stated commit identities from pinned provenance.',
    rawm={'commit':'eec154d','source_proven':True,'hardware_not_tested_as_reported':True,
          'ordinary_pattern':'sample timer + separate receiver data notification + USB completion semaphore',
          'counterexample_1_source_order':'button snapshot before wait can be stale by the next sampling interval',
          'counterexample_2_source_order':'USB accumulator take consumes before submission and known refusal branch lacks restoration',
          'counterexample_3_source_order':'latest button state in accumulator can collapse press and release before take',
          'blocking_wait_2ms_not_a_low_latency_or_no_loss_contract':True,'foreign_code_executed':False},
    dareu={'commit':'c2ba353','source_proven':True,
           'ordinary_pattern':'USB poll and wheel scan before sample tick check; clear pending only after accepted submission',
           'report_rate_gate':'report interval remains a distinct limit, latest button/pending accum semantics not general FIFO; no use of 1ms values on H20',
           'fixed_wheel_absolute_cadence_not_proven':True},
    m1k_titan={'commits':['696f6a7','8bd978f'],'source_proven':True,'pattern':'common frame reference on their wired AVR, separate 125us subintervals',
       'blocking_and_endpoint_bank_cancellation_not_portable':True,'not_H20':True},
    hyperdrako={'source_docs_only':True,'ordinary_pattern':'independent read/grid clock and explicit fallback when no live grid; old input scan timer separately documented on that mouse',
       'other_mouse_4_and_8k_10s_lock_reported_not_independently_reproduced':True,'sleep_wake_acceptance_not_reported_in_pinned_doc':True,
       'not_an_ORCUS_independent_timing_or_ownership_API':True},
    current_ORCUS={'independent_ordinary_transport_ready_notification_and_exact_report_owner_not_proved':True,
       'known_software_SOF_is_noop_and_shared_original_timer_maint_wheel':True,
       'ordinary_rate_115_unchanged':True,'adapter_for_new_design_absent':True})

def main():
 out={'no_network':True,'no_device':True,'no_firmware_changes':True,'no_protected_material':True,'source_facts':source_facts(),'model':tests()}
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
