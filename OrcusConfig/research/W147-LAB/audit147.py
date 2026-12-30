"""Audit only existing ORCUS logs. No imports of firmware builders, no device
commands, no C# execution and no generated input data. Distinct runs remain
distinct. The program outputs descriptive measurement boundaries, not a
physical sensor/worker/USB timeline.
"""
from pathlib import Path
from collections import Counter
from datetime import datetime
import csv, hashlib, json, re, struct, sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
R=HERE.parent
M=ROOT/"measurements"
INPUTS={}
def opened(p):
 p=Path(p)
 assert p.is_file()
 assert p.resolve().is_relative_to(ROOT)
 data=p.read_bytes()
 INPUTS[str(p.relative_to(ROOT)).replace("\\","/")]=hashlib.sha256(data).hexdigest()
 return data.decode("utf-8-sig")
def t(s):return datetime.fromisoformat(s.replace("Z","+00:00"))
def raw(h,version,tag,marker):
 a=bytes.fromhex(h)
 assert len(a)==65 and a[0]==0 and a[1] in (161,2) and a[3]==0 and a[4]==58
 assert a[5]==1 and a[7]==0 and a[8]==tag and a[14]==marker
 assert int.from_bytes(a[15:17],"little")==version
 assert int.from_bytes(a[9:13],"little")!=0
 return a,struct.unpack("<12I",a[17:])
def clock(w):
 # These specific recorded samples contain a clean 52-bit word. Do not
 # strip flags, bridge rollovers or reinterpret another firmware schema.
 assert w[6]>>20==0
 return (w[6]<<32)|w[5]
def avg(elapsed_us,n):
 assert elapsed_us>0 and n>0
 return round(elapsed_us/n,6)
def host_seconds(a,b):return (t(b)-t(a)).total_seconds()
def monotonic(a):
 return all(t(b[0])>t(x[0]) for x,b in zip(a,a[1:]))

def read_legacy_pair(dirname,file,version,tag,mode):
 root=R/dirname
 src=opened(root/"firmware.py")
 assert "spi_end_entry" in src and "spi_end_sample" in src
 assert "strd r6,r7,[r4,#20]" in src
 data=list(csv.DictReader(opened(root/file).splitlines()))
 assert len(data)==4 and [x["page"] for x in data]==["resources","stats","stats","resources"]
 records=[];nonces=set()
 for row in data:
  a,w=raw(row["report_hex"],version,tag,tag)
  assert a[6]==0x96 and a[13]==(0x48 if row["page"]=="stats" else 0x47)
  assert a[9:13] not in nonces
  nonces.add(a[9:13])
  if row["page"]=="stats":records.append((row["host_utc"],w))
 assert monotonic(records)
 (ta,a),(tb,b)=records
 n_total=b[0]-a[0];n_sparse=b[1]-a[1];n_span=0
 ca,cb=clock(a),clock(b)
 assert cb>ca
 if mode=="all":
  # Every 64th valid callback, not necessarily motion.
  assert "inc(0),'tst r0,#63'" in src
  assert a[1]==a[0]//64 and b[1]==b[0]//64
  n_span=n_sparse*64
  eligible="all original valid SPI callbacks"
 elif mode=="period":
  # Two consecutive callback entries at ordinal mod64=0/1.
  assert "and r0,r0,#63','cmp r0,#1" in src
  def last_ord(n):return n-n%64+int(n%64>0)
  for w in (a,b):
   n=w[7]+w[8]
   assert w[1]==2*(n//64)+int(n%64>0)
  n_span=last_ord(b[7]+b[8])-last_ord(a[7]+a[8])
  eligible="qualified native motion burst callback entries"
 else:
  assert "motion_count" in src
  for w in (a,b):assert w[1]==(w[7]+w[8])//64
  n_span=n_sparse*64
  eligible="qualified native motion burst callback entries"
 result=dict(version=dirname.split("-")[0],run_file=file,
             utc_start=ta,utc_end=tb,eligible_counter=eligible,
             total_callback_count_delta=n_total,sparse_sample_delta=n_sparse,
             sampled_ordinal_distance=n_span,device_clock_delta_us=cb-ca,
             mean_us_per_sampled_ordinal=avg(cb-ca,n_span),
             descriptive_eligible_rate_hz=round(n_span*1e6/(cb-ca),3),
             host_snapshot_interval_s=round(host_seconds(ta,tb),6),
             raw_host_callback_count_estimate_hz=round(n_total/host_seconds(ta,tb),3))
 if mode!="all":
  assert b[7]-a[7]==n_total and b[8]==a[8]
  result.update(motion6_delta=b[7]-a[7],motion8_delta=b[8]-a[8])
 if mode=="period":
  result["sample_pair_period_us"]={
   "baseline_min":a[9]>>16,"baseline_max":a[10]&65535,
   "final_min":b[9]>>16,"final_last":b[9]&65535,
   "final_max":b[10]&65535,"valid_pair_delta":b[11]-a[11],
   "reject_delta":(b[10]>>16)-(a[10]>>16),
   "max_existed_before_first_snapshot":(a[10]&65535)==(b[10]&65535),
   "nominal_legacy_read_schedule_us":115,"nominal_8k_USB_service_us":125}
  assert result["sample_pair_period_us"]["final_max"]==126
 elif mode=="timer":
  result["timer_to_callback"]={
   "cumulative_min":b[2]>>16,"final_last":b[2]&65535,
   "cumulative_max":b[3]&65535,"accepted_sample_delta":b[4]-a[4],
   "rejected_sample_delta":(b[3]>>16)-(a[3]>>16),
   "ready_not_busy_timer_anchor_delta":b[9]-a[9],
   "not_total_irq_opportunity_count":True}
 if mode!="timer":
  result["producer_window_us"]={"baseline_last":a[2]&65535,"final_last":b[2]&65535,
                                "baseline_max":a[2]>>16,"final_cumulative_max":b[2]>>16,
                                "marker_scope":"IRQ producer call and observation overhead, not report worker." if mode!="all" else "All valid IRQ callback window and observation overhead."}
 return result

def log_frames(path,version,marker):
 frames=[];nonces=set()
 for line in opened(path).splitlines():
  if not re.match(r"^\d{4}-\d\d-\d\dT",line):continue
  stamp,h=line.split(",")
  a,w=raw(h,version,0x79,marker)
  assert a[9:13] not in nonces
  nonces.add(a[9:13])
  assert (a[6],a[13]) in ((0x96,0x47),(0x16,0x48))
  frames.append((stamp,a[6],w))
 assert monotonic(frames)
 return frames
def bounded():
 results={}
 for name,dirname,version,marker in (
 ("W99","W99-PASSIVE-REARM-LAB",0x0299,0x79),
 ("W102","W102-ZERO-STACK-PREP-LAB",0x0102,0x7c)):
  root=R/dirname; n=name[1:]
  source=opened(root/("bounded_observer.py" if name=="W99" else "prep102.py"))
  if name=="W99":
   additional_source=opened(root/"start_observer.py")
   assert "cbz r0,plain" in source and "subs r0,#1','str r0,[r4,#36]" in source
   assert "AFTER native START" in additional_source
  else: assert "Handler mode" in source and "ands r6,r6,#63" in source
  records=log_frames(root/("live"+n+".log"),version,marker)
  final=log_frames(root/("final"+n+".log"),version,marker)
  assert len(records)==11 and len(final)==1
  assert records[0][1]==0x96 and records[0][2][9]==0
  assert records[1][1]==0x16 and records[1][2][9]==16384
  assert all(x[1]==0x96 for x in records[2:])
  assert records[-1][2]==final[0][2] and records[-1][2][9]==0
  assert all(x[2][9]>=y[2][9] for x,y in zip(records[1:],records[2:]))
  out=dict(arm_reply_utc=records[1][0],last_reply_utc=records[-1][0],
           independent_final_read_checked=True,host_status_interval_s=round(host_seconds(records[1][0],records[-1][0]),6),
           fixed_opportunity_budget=16384)
  w=records[-1][2]
  if name=="W99":
   valid=[(a,x)for a,_,x in records if x[4]>0]
   for _,x in valid:
    assert x[7]==x[0] and x[8]==0 and x[1]==x[4]==x[0]//64
    assert x[3]>>16==0 and x[2]>>16<=x[2]&65535<=x[3]&65535
   deficit=[16384-x[0]-x[9] for _,x in valid[:-1]]
   assert all(v in (0,1)for v in deficit)
   assert w[0]==16383 and w[4]==255 and w[9]==0
   intervals=[]
   for (a,x),(b,y) in zip(valid,valid[1:]):
    dt=clock(y)-clock(x);dist=(y[4]-x[4])*64
    intervals.append(dict(end_host_utc=b,delta_device_clock_us=dt,eligible_ordinal_distance=dist,
                          mean_us_per_ordinal=avg(dt,dist)))
   dt=clock(valid[-1][1])-clock(valid[0][1]);dist=(valid[-1][1][4]-valid[0][1][4])*64
   assert sum(i["delta_device_clock_us"]for i in intervals)==dt
   assert sum(i["eligible_ordinal_distance"]for i in intervals)==dist
   out.update(ordinary_motion6_callbacks=w[7],motion8_callbacks=w[8],
    sparse_valid=w[4],sparse_reject=w[3]>>16,software_post_start_to_callback_entry_us=[w[2]>>16,w[2]&65535,w[3]&65535],
    first_sample_ordinal=valid[0][1][4]*64,last_sample_ordinal=valid[-1][1][4]*64,
    sampled_ordinal_distance=dist,device_clock_interval_us=dt,mean_us_per_sampled_ordinal=avg(dt,dist),
    descriptive_eligible_rate_hz=round(1e6*dist/dt,3),
    mean_of_each_saved_interval_bounds_us=[min(i["mean_us_per_ordinal"]for i in intervals),max(i["mean_us_per_ordinal"]for i in intervals)],
    interval_averages=intervals,only_sparse_endpoint_means=True,
    misleading_host_budget_division_example_hz=round(16384/host_seconds(records[1][0],records[-1][0]),3),
    host_budget_division_is_not_acquisition_rate=True,
    live_start_minus_callback_snapshot_hist=dict(Counter(deficit)),
    no_final_callback_counter_after_budget_gate=True)
  else:
   for stamp,_,x in records[2:]:
    v=x[6]>>16
    assert x[0]==v and x[10]==0
    assert x[0]==(16384-x[9]+63)//64
    assert x[5]>>16<=x[5]&65535<=x[6]&65535
   assert w[0]==(w[6]>>16)==256
   out.update(qualified_entries=w[0],valid=w[6]>>16,reject=w[10],unpaired=w[0]-(w[6]>>16)-w[10],
    software_same_invocation_preparation_us=[w[5]>>16,w[5]&65535,w[6]&65535],
    absolute_device_callback_timestamps_not_exported=True,
    not_combined_with_W99=True)
  results[name]=out
 return results

def w108():
 root=R/"W108-LAB"
 rows=list(csv.DictReader(opened(root/"live.csv").splitlines()))
 assert len(rows)==33 and rows[0]["page"]=="0" and all(x["page"]=="2" for x in rows[1:])
 miss=Counter();levels=Counter();valid=0;complete=0;nonces=set()
 for x in rows:
  a,w=raw(x["raw"],0x0108,0x7a,0x7f)
  assert a[6]==0x96 and a[13]==0x4a+int(x["page"])
  assert a[9:13] not in nonces;nonces.add(a[9:13])
  if x["page"]=="0":continue
  n=0
  for i,slot in enumerate(w):
   if slot in (30,62):miss[i]+=1
   else:
    assert (slot>>1)&15<=8
    n+=1;levels[slot&1]+=1
  valid+=n;complete+=int(n==12)
 old=json.loads(opened(R/"W109-LAB/evidence.json"))["W108"]
 assert INPUTS["research/W108-LAB/live.csv"]==old["csv_sha256"]
 assert valid==old["valid"]==354 and complete==6 and sum(miss.values())==30
 assert dict(levels)=={1:354}
 return dict(windows=32,complete=complete,valid_slots=valid,invalid_slots=sum(miss.values()),
             level_changes=old["level_changes"],misses_in_last_four_slots=sum(miss[i]for i in range(8,12)),
             invalid_slot_rate=round(30/384,6),scope="stationary software GPIO brackets only; no report worker ID, false attribution of aperture misses prohibited")

def r31():
 root=R/"W81-R31-FAST-DIAG-LAB"
 src=opened(root/"R31.cs")
 assert 'for(int i=0;i<count;i++)for(int mode=0;mode<3;mode++)' in src
 rows=list(csv.DictReader(opened(root/"wireless-batch.csv").splitlines()))
 assert len(rows)==18 and all(x["auto_stopped"]=="true" and x["samples"]=="63" for x in rows)
 result={}
 for mode in ("USB_SUBMIT_OK","USB_MOTION_COMPLETION","ORDINARY_ACK_BUILD"):
  vals=[int(x["last_us"]) for x in rows if x["mode"]==mode]
  assert len(vals)==6 and all(0<=x<=124 for x in vals)
  result[mode]=dict(sequential_trials=6,total_diagnostic_samples=6*63,exported_last_values_only=vals,last_value_range_us=[min(vals),max(vals)])
 return dict(modes=result,no_joint_transaction_timestamps=True,not_worker_timing=True,
             note="Same trial number identifies consecutively armed modes, never a shared transaction. Do not subtract phase values.")

def e5():
 rows=[json.loads(x)for x in opened(M/"e5-stability-20261226-091959.jsonl").splitlines()]
 prior=json.loads(opened(M/"e5-summary.json"))["e5-stability-20261226-091959.jsonl"]
 results={}
 for stage in ("status","mixed"):
  arr=[x for x in rows if x["stage"]==stage and "ns" in x]
  counts=[0,0];steps=Counter()
  for a,b in zip(arr,arr[1:]):
   assert 0<b["t"]-a["t"]<4
   ds=(b["ns"]-a["ns"])&65535;dr=(b["nr"]-a["nr"])&65535
   assert max(ds,dr)<=32767
   counts[0]+=ds;counts[1]+=dr;steps[ds-dr]+=1
  dt=arr[-1]["t"]-arr[0]["t"]
  assert counts[0]-counts[1]==prior[stage]["counter_delta"] and len(arr)==prior[stage]["n"]
  results[stage]=dict(reads=len(arr),host_interval_s=round(dt,3),software_sof_increment=counts[0],software_spi_start_increment=counts[1],
                      count_difference=counts[0]-counts[1],successive_window_delta_difference_hist=dict(steps))
 return dict(stage_results=results,stationary_old_E5_software_sync_only=True,worker_or_wheel_not_observed=True)

def earlier_phase_and_probe_scope():
 # W72 software SOF age measurements, still end at SPI IRQ callback.
 root=R/"W72-PLL-SPI-VERIFY-LAB"
 panel=opened(ROOT/"control-studio-w72-r27/Panel72.cs")
 assert "w[10]>>16" in panel and "w[11]>>16" in panel
 rows=list(csv.DictReader(opened(root/"trial-20261227-123321.csv").splitlines()))
 stats=[]
 for row in rows:
  if row["page"]!="stats":continue
  a,w=raw(row["report_hex"],0x0148,0x72,0x72)
  assert a[6]==0x96 and a[13]==0x48
  stats.append((row["host_utc"],w))
 assert monotonic(stats)
 w=stats[-1][1]
 assert (w[10]>>16,w[10]&65535,w[11]&65535,w[11]>>16)==(79,87,90,255)
 assert w[3]==0 and w[5]==w[6]==0 and w[4]==115 and w[7]==3 and w[9]==16384
 # W79 queue name refers to diagnostic correction proposals, not regular
 # motion notifications or wheel data.
 root=R/"W79-QUEUE-DIAGNOSTIC-LAB"
 src=opened(root/"Read79Diag.cs")
 assert "DYNAMIC_OR_CLAMPED" in src and "LAST_REJECT" in src
 before=opened(root/"wireless-pre-diag-20261227-144816.csv").strip()
 after=opened(root/"wireless-final-diag-20261227-144833.csv").strip()
 restored=opened(root/"wireless-final-mouse-20261227-144833.csv").strip()
 assert before==after=="VOTES=0 QUEUED=0 ATTEMPTED=0 DYNAMIC_OR_CLAMPED=0 LAST_REJECT=none"
 assert restored=="CORRECTIONS=0 RESTORES=0"
 # E6/E7 record software-bracketed GPIO and low SPI counter observations
 # only; scope check on the saved records, not a new measurement.
 probes={}
 for key,filename in (("E5","e5-moving-20261226-090751.jsonl"),
                      ("E6","e6-moving-20261226-093231.jsonl"),
                      ("E7","e7-moving-20261226-095641.jsonl")):
  data=[json.loads(x)for x in opened(M/filename).splitlines()]
  assert data and all(key in row["experiment"] and row["frame_clock_verified"] is False for row in data)
  obs=data[0]["observation"]
  assert ("ticks_before_gpio" in obs) if key!="E7" else ("events" in obs)
  assert all(row["host_request_time_is_not_motion_latency"] is True for row in data)
  probes[key]=dict(windows=len(data),software_gpio_only=True,has_low_spi_counter=(key!="E5"),
    no_absolute_common_report_worker_timestamps=True,first_observation_fields=sorted(obs))
 return dict(W72={"timer_phase_controller_reported_restored":True,"accepted_diagnostic_callbacks":255,
                   "software_sof_to_callback_entry_us":[79,87,90],
                   "different_firmware_and_lease_not_combinable":True},
             W79={"phase_votes":0,"phase_correction_proposals_queued":0,
                  "phase_correction_proposals_attempted":0,"not_motion_FIFO":True},
             E5_E6_E7=probes)
def legacy_host():
 prior=json.loads(opened(R/"W122-LAB/legacy-audit.json"))
 result=[]
 for x in prior["captures"]:
  root=M/x["folder"]; meta=dict(line.split("=",1)for line in opened(root/"meta.txt").splitlines()if "=" in line)
  assert meta["schema"]=="ORCUS-host-batch-v1" and meta["status"]==x["capture_status"]
  assert meta["timing"]==x["timing"]
  rows=list(csv.DictReader(opened(root/"host-batches.csv").splitlines()))
  assert len(rows)==x["rows"]==int(meta["batch_count"])
  n=sum(int(a["events"])for a in rows);nonzero=sum(int(a["nonzero_motion"])for a in rows)
  assert n==x["reported_events"] and nonzero==x["nonzero_motion_events"]
  assert sum(int(a["events"])>1 for a in rows)==x["multiple_event_batches"]
  assert (max((int(a["events"])for a in rows),default=0))==x["largest_batch"]
  result.append(dict(capture=x["folder"],status=meta["status"],mode=meta["mode"],batch_count=len(rows),
                     events=n,nonzero=nonzero,multi_batch=x["multiple_event_batches"],
                     largest_batch=x["largest_batch"],signed_wheel_or_per_report_device_time_absent=True))
 return result

def acceptance_scope():
 a={}
 for name in ("W112","W118","W127","W131","W134"):
  text=opened(R/(name+"-LAB")/"HARDWARE-RESULT.md")
  assert name in text
  a[name]={"saved_deployment_and_acceptance_summary":True,"worker_timing_not_measured":True,"raw_wheel_sequence_present":False}
 metadata=opened(R/"W134-LAB/installed.log")
 assert "W134 / 0x0134 profile 1 rate 8000 stage 1 X 3200 Y 3200 sensor 4" in metadata
 assert INPUTS["research/W134-LAB/installed.log"]=="8b9686419daff64ccfb1b957abdfbc20d76dc3b6ea1ca5841553834ff72ff5a7"
 # Current check is ordinary mode/keys/recovery, NOT a wheel test. Prior
 # raw host tools export only motion counts/batch times or nonzero stamps.
 check=opened(R/"W144-LAB/Check144.cs")
 assert "for(int i=0;i<5;i++)" in check and "public void Add(int x,int y,int flags)" in check
 assert "trial.Add(x,y,flags)" in check
 host=opened(ROOT/"PhaseHostTrace.cs")
 session=opened(ROOT/"report-lab/Session.cs")
 assert "never buttons" in host and 'w.WriteLine("timestamp_us")' in session
 assert "if(dx==0 && dy==0)" in session
 return dict(versions=a,current_saved_W134_schema=0x0134,configured_usb_rate=8000,
             current_snapshot_only=True,W144_five_keys_does_not_decode_signed_wheel_delta=True,
             report_lab_filters_zero_motion_and_exports_host_time_only=True)
def main():
 report=dict(read_only_existing_logs=True,physical_device_access=False,firmware_changed=False,
             version_separation=True,no_synthetic_input_or_new_measurements=True)
 report["legacy_device_runs"]=[
 read_legacy_pair("W66-SPI-END-LAB","live-20261227-114201.csv",0x0142,0x66,"all"),
 read_legacy_pair("W67-MOTION-BURST-LAB","live-20261227-115208.csv",0x0143,0x67,"motion"),
 read_legacy_pair("W68-MOTION-PERIOD-LAB","live-20261227-120004.csv",0x0144,0x68,"period"),
 read_legacy_pair("W70-TIMER-SPI-LAB","live-20261227-121109.csv",0x0146,0x70,"timer")]
 report["bounded_device_runs"]=bounded()
 report["W108_stationary_apertures"]=w108()
 report["R31_W81_sequential_modes"]=r31()
 report["E5_old_software_counter_run"]=e5()
 report["earlier_phase_and_probe_scope"]=earlier_phase_and_probe_scope()
 report["legacy_host_batches"]=legacy_host()
 report["acceptance_scope"]=acceptance_scope()
 assert json.loads(opened(R/"W122-LAB/example_metadata.json"))["source_kind"]=="synthetic"
 report["W122_scope"]="8 physical legacy host batch captures insufficient; W122 synthetic examples excluded from hardware evidence."
 report["W109_scope"]="Reanalysis of same W108 physical run; external HyperDrako board reference and synthetic stock traces excluded from ORCUS measurements."
 report["W145_late_wheel_discriminator"]={
  "existing_qualified_runs_with_correlated_motion_thread_acceptance_and_late_wheel":0,
  "existing_qualified_runs_with_signed_wheel_reference_and_matched_report_sequence":0,
  "note":"SPI IRQ callback markers measure producer/queue submission, not the lower-priority motion/report worker lifetime. No saved worker start/end/queue-depth or signed input ledger linked to the relevant later wheel event.",
  "practical_next_measurement":"Use a dedicated foreground ordinary input wheel test (signed vertical wheel values, separate from middle click), isolated detents vs concurrent continuous motion, independent known detent/turn count; separate runs per device/version and user-confirmed direction, no background capture. This can show host-visible deficits but cannot alone identify the W145 interleaving. To attribute mechanism, require synchronized supported producer enqueue/dequeue, report snapshot/accept/clear, later wheel event and queue depth evidence, not a new unknown register or capture experiment."}
 report["input_file_sha256"]=INPUTS
 print(json.dumps(report,indent=2))
if __name__=="__main__":
 if not __debug__:raise RuntimeError("Run without optimization; assertions validate saved schemas.")
 main()


