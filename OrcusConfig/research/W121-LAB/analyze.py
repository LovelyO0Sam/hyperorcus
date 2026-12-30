"""W121: offline external optical/USB timing evidence, never device access.

Input optical events are emission observations, not asserted exposure ends.
No frame-to-report latency, inferred missing optical timestamps, clock stitching
or SensorLock claim. Requires explicit per-segment capture provenance.
"""
import argparse,bisect,csv,json,math,statistics,sys
from collections import Counter
from decimal import Decimal,InvalidOperation
from pathlib import Path

NOMINAL_NS=125_000
SOF_TOLERANCE_NS=2_500
MAX_RELATIVE_UNCERTAINTY_NS=500
PHASE_TOLERANCE_NS=2_000
EXCURSION_LIMIT_NS=4_000
MIN_SEGMENTS=3
MIN_ACTIVE_BINS=10_000
MIN_REFERENCE_BINS=200
RELOCK_RUN=8
MAX_ROWS=250_000
EVENTS={'optical_pulse','usb_sof','usb_in','usb_data','motion_start','pause_end'}
ROLES={'active','reference','idle','pause_mixed','unknown'}
KINDS={'synthetic','reference_board','orcus_external'}

class InputError(ValueError):pass
def nonempty(x):return isinstance(x,str)and bool(x.strip())
def num(x,strict_positive=False):
 if isinstance(x,bool)or not isinstance(x,(int,float)):return None
 try:
  if not math.isfinite(x)or x<0 or strict_positive and not x>0:return None
 except OverflowError:return None
 return float(x)
def tick(x,unit):
 if isinstance(x,bool):raise InputError('invalid timestamp')
 try:
  n=Decimal(str(x))*{'ns':1,'us':1000,'ms':1000000}[unit]
 except (InvalidOperation,KeyError,TypeError,ValueError,OverflowError) as e:raise InputError('invalid timestamp')from e
 if not n.is_finite()or n<0 or n>=Decimal('1e18')or n!=n.to_integral_value():
  raise InputError('timestamps must be finite nonnegative integer ns after unit conversion')
 return int(n)
def normalize(meta):
 if not isinstance(meta,dict)or meta.get('format')!='w121-capture-v1':raise InputError('metadata format')
 unit=meta.get('time_unit')
 if unit not in ('ns','us','ms'):raise InputError('explicit time_unit=ns/us/ms required')
 if meta.get('capture_kind')not in KINDS or not nonempty(meta.get('device')) or not nonempty(meta.get('capture_source')):
  raise InputError('capture provenance and device required')
 if meta.get('timestamp_order')!='monotonic_unwrapped_per_segment':
  raise InputError('timestamps must be instrument-unwrapped, monotonic within each segment; no inferred wraps')
 ss=meta.get('segments')
 if not isinstance(ss,list)or not ss or len(ss)>1000:raise InputError('metadata segments')
 segments={}
 for s in ss:
  if not isinstance(s,dict)or not nonempty(s.get('id'))or s['id']in segments or type(s.get('continuous'))is not bool or s.get('role')not in ROLES or not nonempty(s.get('condition')):
   raise InputError('invalid or duplicate capture segment')
  a,b=tick(s.get('start'),unit),tick(s.get('end'),unit)
  if a>=b:raise InputError('segment bounds')
  segments[s['id']]=dict(id=s['id'],start=a,end=b,continuous=s['continuous'],role=s['role'],condition=s['condition'],events={k:[]for k in EVENTS})
 return segments

def parse_rows(meta,rows):
 seg=normalize(meta);order={v:i for i,v in enumerate(seg)};current=-1;prev=None
 for j,row in enumerate(rows,1):
  if j>MAX_ROWS:raise InputError('row limit exceeded; split into explicit captures, do not stitch')
  if set(row)!= {'segment_id','timestamp','event'} or any(row[k]is None for k in row):raise InputError('required CSV fields: segment_id,timestamp,event')
  sid,k=row['segment_id'],row['event']
  if sid not in seg or k not in EVENTS:raise InputError(f'line {j}: unknown segment/event')
  pos=order[sid]
  if pos<current:raise InputError('segment blocks must follow metadata order; no resumed/reordered capture')
  if pos!=current:current=pos;prev=None
  t=tick(row['timestamp'],meta['time_unit']);s=seg[sid]
  if not s['start']<=t<=s['end'] or (prev is not None and t<prev):
   raise InputError(f'line {j}: timestamp outside capture or unwrapped monotonic order')
  e=s['events'][k]
  if e and e[-1]==t:raise InputError(f'line {j}: duplicate identical {k} timestamp; unresolved event resolution')
  e.append(t);prev=t
 return seg

def gates(meta):
 reasons=[];clock=meta.get('clock')or {};cal=meta.get('calibration')or {}
 if not isinstance(clock,dict):clock={}
 if not isinstance(cal,dict):cal={}
 if not(clock.get('same_domain')is True and nonempty(clock.get('optical_clock_id')) and clock.get('optical_clock_id')==clock.get('usb_clock_id')and nonempty(clock.get('common_clock_evidence'))):
  reasons.append('no documented common optical/USB timebase')
 if clock.get('usb_sof_source')!='hardware_usb_sof':
  reasons.append('USB SOF source is not documented hardware bus capture')
 if not(cal.get('status')=='documented'and nonempty(cal.get('reference'))and nonempty(cal.get('calibration_date'))):
  reasons.append('independent calibration metadata missing')
 if cal.get('optical_event_definition')not in ('leading_edge','trailing_edge','pulse_centroid','calibrated_optical_marker')or not nonempty(cal.get('edge_extraction_evidence')):
  reasons.append('one explicit optical marker per pulse and extraction evidence required')
 for k in ('dark_control_passed','waveform_reviewed','no_clipping','threshold_calibrated','uncertainty_includes_offset_resolution_timewalk','uncertainty_includes_timebase_sync'):
  if cal.get(k)is not True:reasons.append('calibration gate: '+k)
 fs=num(cal.get('optical_sample_interval_ns'),True);w=num(cal.get('min_optical_pulse_width_ns'),True)
 bw=num(cal.get('detector_bandwidth_hz'),True);snr=num(cal.get('signal_snr'),True)
 usb=num(cal.get('usb_timestamp_resolution_ns'),True);u=num(cal.get('relative_uncertainty_ns'))
 offset=cal.get('optical_offset_ns')
 if type(offset)is not int or abs(offset)>10**9:reasons.append('signed integer calibrated optical_offset_ns missing/out of range')
 if fs is None or w is None or w/fs<10:reasons.append('fewer than ten actual optical samples per shortest pulse or unknown sample metadata')
 if fs is None or fs>50:reasons.append('actual optical sampling below conservative 20 MSa/s W120 phase target')
 if bw is None or bw<5_000_000:reasons.append('effective detector bandwidth unknown or below W120 5 MHz phase target')
 if snr is None or snr<10:reasons.append('pulse SNR unknown or below W120 target 10')
 if usb is None or u is None or u>MAX_RELATIVE_UNCERTAINTY_NS:reasons.append('relative uncertainty unknown or above 500 ns target')
 if None not in (fs,usb,u)and u<(fs+usb)/2:reasons.append('claimed uncertainty smaller than combined sample-resolution floor')
 return reasons,offset if type(offset)is int else None,math.ceil(u)if u is not None else None

def exposure_gate(meta):
 e=meta.get('exposure_mapping')or {};cal=meta.get('calibration')or {}
 if not isinstance(e,dict):e={}
 if not isinstance(cal,dict):cal={}
 if not(e.get('status')=='independently_verified'and e.get('one_pulse_per_exposure')is True and e.get('device')==meta['device']and nonempty(e.get('evidence'))and e.get('optical_role')in ('exposure_start','exposure_end','exposure_centroid')and e.get('marker_definition')==cal.get('optical_event_definition')):
  return ['no documented independently established one-pulse/exposure mapping for this device and optical marker']
 if meta['capture_kind']!='orcus_external':
  return ['capture provenance is synthetic or another board, not ORCUS']
 return []

def percentile(x,p):
 return sorted(x)[max(0,min(len(x)-1,math.ceil(p*len(x))-1))]
def stats_ns(vals):
 if not vals:return None
 return dict(n=len(vals),min_us=min(vals)/1000,median_us=statistics.median(vals)/1000,p95_us=percentile(vals,.95)/1000,p99_us=percentile(vals,.99)/1000,max_us=max(vals)/1000)
def cdiff(a,b):
 return (a-b+0.5)%1.0-0.5
def phase_summary(fs):
 if not fs:return None
 x=sum(math.cos(2*math.pi*f)for f in fs);y=sum(math.sin(2*math.pi*f)for f in fs)
 concentration=min(1.0,math.hypot(x,y)/len(fs))
 # No meaningful circular center when opposing phase vectors cancel.
 if concentration<1e-12:return dict(n=len(fs),concentration=concentration,mean_cycle=None,absolute_residual_us=None)
 mean=(math.atan2(y,x)/(2*math.pi))%1
 if mean>=1:mean=0.0
 delta=[abs(cdiff(f,mean))*NOMINAL_NS for f in fs]
 return dict(n=len(fs),concentration=concentration,mean_cycle=mean,absolute_residual_us=stats_ns(delta))
def raw_period(ts):
 ranges=[b-a for a,b in zip(ts,ts[1:])]
 if not ranges:return dict(observed=len(ts),intervals=None,short_intervals=0,long_intervals=0)
 p=statistics.median(ranges)
 return dict(observed=len(ts),intervals=stats_ns(ranges),short_intervals=sum(t<.5*p for t in ranges),long_intervals=sum(t>1.5*p for t in ranges),interval_flags_relative_to_observed_median=True)
def within(ts,t,u):
 return bisect.bisect_right(ts,t+u)>bisect.bisect_left(ts,t-u)
def between(ts,a,b):
 return bisect.bisect_left(ts,b)-bisect.bisect_left(ts,a)

def drift(states):
 runs=[];current=[];phaseWrap=0;ambiguous=0
 def close():
  if len(current)<2:return
  ns=[s[0]-current[0][0]for s in current];ys=[s[1] for s in current]
  m=statistics.mean(ns);q=statistics.mean(ys)
  denominator=sum((x-m)**2 for x in ns)
  slope=sum((x-m)*(y-q)for x,y in zip(ns,ys))/denominator if denominator else 0.0
  # cycles/ns -> us/s at nominal 125-us USB microframe
  dur=ns[-1]/1e9;per_s=slope*NOMINAL_NS*1e6
  excursion=(max(ys)-min(ys))*NOMINAL_NS/1000
  runs.append(dict(bins=len(current),duration_s=dur,slope_us_per_s=per_s,total_fitted_drift_us=abs(per_s)*dur,excursion_us=excursion))
 prior=None
 for s in states:
  if s['kind']!='single':
   close();current=[];prior=None;continue
  f=s['phase']
  if prior is None or s['i']!=prior['i']+1:
   close();current=[(s['a'],f)];prior=s;continue
  raw=f-prior['phase']
  if abs(abs(raw)-.5)<1e-12:
   ambiguous+=1;close();current=[(s['a'],f)];prior=s;continue
  if abs(raw)>.5:phaseWrap+=1
  current.append((s['a'],current[-1][1]+cdiff(f,prior['phase'])));prior=s
 close()
 return dict(continuous_single_runs=len(runs),phase_wrap_steps=phaseWrap,ambiguous_half_cycle_steps=ambiguous,max_excursion_us=max((r['excursion_us']for r in runs),default=None),max_abs_fitted_drift_us=max((r['total_fitted_drift_us']for r in runs),default=None),max_abs_slope_us_per_s=max((abs(r['slope_us_per_s'])for r in runs),default=None),first_runs=runs[:12],additional_runs_not_listed=max(0,len(runs)-12))

def anomaly_runs(states,kind):
 runs=[];start=None;last=None;count=0
 def finish():
  if start is not None:runs.append((count,last['b']-start['a']))
 for v in states:
  if v['kind']==kind:
   if start is None or v['i']!=last['i']+1:
    finish();start=v;count=0
   last=v;count+=1
  else:
   finish();start=None;last=None;count=0
 finish()
 return dict(runs=len(runs),longest_bins=max((n for n,t in runs),default=0),longest_duration_us=max((t/1000 for n,t in runs),default=0))
def segment_analysis(s,phase_allowed,offset,u,usb_target):
 ev=s['events'];o=ev['optical_pulse'];usb=ev['usb_sof']
 r=dict(id=s['id'],role=s['role'],condition=s['condition'],continuous=s['continuous'],recorded_duration_us=(s['end']-s['start'])/1000,raw_counts={k:len(ev[k])for k in sorted(EVENTS)},optical_period=raw_period(o),USB_SOF_period=raw_period(usb))
 if not s['continuous']:
  r['optical_period']=dict(observed=len(o),intervals=None,reason='capture continuity not guaranteed')
  r['USB_SOF_period']=dict(observed=len(usb),intervals=None,reason='capture continuity not guaranteed')
 if not phase_allowed or not s['continuous']:
  r.update(phase=None,bin_counts=None,drift=None,phase_analysis_blocked=True,reason='timebase/calibration gate'if not phase_allowed else'capture continuity not guaranteed')
  return r,[],[]
 corrected=[t-offset for t in o]
 # Require both complete hardware SOF boundaries inside the recorded optical
 # interval after deterministic detector correction and cross-clock uncertainty.
 opt_start=s['start']-offset+u;opt_end=s['end']-offset-u
 states=[];hist=Counter();phase=[];packet=Counter();packet_hist={k:Counter()for k in ("usb_in","usb_data")};usb_gap=boundary=ambiguous=0
 for i,(a,b)in enumerate(zip(usb,usb[1:])):
  st=dict(i=i,a=a,b=b,kind='none')
  if abs((b-a)-NOMINAL_NS)>SOF_TOLERANCE_NS:
   st['kind']='usb_gap';usb_gap+=1
  elif a<opt_start or b>opt_end:
   st['kind']='boundary';boundary+=1
  elif within(corrected,a,u)or within(corrected,b,u):
   st['kind']='ambiguous';ambiguous+=1
  else:
   j=bisect.bisect_left(corrected,a);k=bisect.bisect_left(corrected,b);n=k-j
   hist[n]+=1
   if n==1:
    t=corrected[j];f=(t-a)/(b-a);phase.append(f)
    st.update(kind='single',phase=f,optical=t)
   else:st['kind']='empty'if n==0 else'multiple'
   if usb_target:
    for name in ('usb_in','usb_data'):
     count=between(ev[name],a,b);packet[name]+=count;packet_hist[name][count]+=1
  states.append(st)
 scored=sum(hist.values());count=sum(n*v for n,v in hist.items())
 r.update(phase=phase_summary(phase),drift=drift(states),phase_analysis_blocked=False, empty_optical_runs=anomaly_runs(states,'empty'), multiple_optical_runs=anomaly_runs(states,'multiple'), first_20_non_single_intervals=[dict(index=v['i'],start_us=v['a']/1000,end_us=v['b']/1000,classification=v['kind'])for v in states if v['kind']!='single'][:20],
          bin_counts=dict(scored=scored,optical_pulses_in_scored_bins=count,ratio=count/scored if scored else None,empty=hist[0],single=hist[1],multiple=sum(v for n,v in hist.items()if n>1),histogram={str(k):v for k,v in sorted(hist.items())},excluded_USB_intervals=usb_gap,excluded_record_boundaries=boundary,ambiguous_boundary_bins=ambiguous),
          target_USB_packet_counts_in_scored_bins=dict(packet)if usb_target else None, target_USB_packet_bin_histogram={k:{str(n):v for n,v in sorted(h.items())}for k,h in packet_hist.items()}if usb_target else None,
          USB_packet_payload_association='not attempted; packet counts are independent observations')
 return r,states,phase

def reference(meta,records,u):
 q=meta.get('reference_phase')
 if isinstance(q,dict):
  f=q.get('fraction_of_microframe')
  if type(f)in (int,float)and math.isfinite(f)and 0<=f<1 and nonempty(q.get('source')):
   return float(f),'predeclared independent baseline: '+q['source'],None
  return None,'invalid predeclared phase reference',None
 rid=meta.get('reference_segment_id')
 for r,_,ps in records:
  if r['id']!=rid or r['role']!='reference':continue
  b=r.get('bin_counts');p=r['phase']
  if not b or not p or b['single']<MIN_REFERENCE_BINS or b['empty']or b['multiple']or b['excluded_USB_intervals']or b['ambiguous_boundary_bins']or p['mean_cycle']is None:
   return None,'reference capture lacks 200 consecutive compatible observations',None
  d=r['drift']
  if p['absolute_residual_us']['p99_us']*1000+u>PHASE_TOLERANCE_NS or d['ambiguous_half_cycle_steps']or d['max_excursion_us']is None or d['max_excursion_us']*1000+2*u>EXCURSION_LIMIT_NS or d['max_abs_fitted_drift_us']*1000+2*u>PHASE_TOLERANCE_NS:
   return None,'reference capture is not stable',None
  return p['mean_cycle'],'separate reference segment '+r['id'],r['id']
 return None,'no predeclared phase reference or separate validated reference segment',None

def relock(meta,s,states,ref,u):
 marks=sorted((t,k)for k in ('motion_start','pause_end')for t in s['events'][k])
 ans=[]
 for j,(t,k)in enumerate(marks):
  res=dict(marker=k,time_ns=t)
  marker_u=num(meta.get('external_marker_uncertainty_ns'))
  if ref is None or not nonempty(meta.get('external_marker_evidence'))or not s['continuous'] or meta.get('external_marker_clock_id')!=meta['clock']['usb_clock_id'] or marker_u is None or marker_u>MAX_RELATIVE_UNCERTAINTY_NS:
   res.update(status='not_evaluable',reason='independent motion/phase reference or continuous recording not established');ans.append(res);continue
  stop=marks[j+1][0]if j+1<len(marks)else s['end'];run=[];gap=not states or t<states[0]['a']or t>=states[-1]['b'];uncertain_prior=0
  for a in states:
   if a['b']<=t:continue
   if a['a']<t or a['b']>stop:
    if a['a']<t and a['kind']=='usb_gap':gap=True
    continue
   if a['kind']in ('usb_gap','boundary'):gap=True
   if a['kind']=='ambiguous':uncertain_prior+=1
   if a['kind']=='single'and abs(cdiff(a['phase'],ref))*NOMINAL_NS+u<=PHASE_TOLERANCE_NS:
    run.append(a)
    if len(run)==RELOCK_RUN:
     if gap:res.update(status='unresolved_capture_or_USB_gap',reason='cannot report time across lost USB/capture coverage')
     else:res.update(status='observed_phase_run',first_qualifying_observation_us=(run[0]['optical']-t)/1000,confirmation_through_last_microframe_us=(run[-1]['b']-t)/1000,consecutive_bins=RELOCK_RUN,conservative_marker_optical_uncertainty_us=(marker_u+u)/1000,prior_ambiguous_bins=uncertain_prior,earliest_physical_relock_not_identified=True)
     break
   else:run=[]
  else:res.update(status='unresolved_capture_or_USB_gap'if gap else'no_qualifying_run_observed')
  ans.append(res)
 return ans

def analyze(meta,segments):
 why,offset,u=gates(meta);allowed=not why
 usb_meta=meta.get('USB_target')or {}
 target=isinstance(usb_meta,dict)and usb_meta.get('verified_target_only')is True and nonempty(usb_meta.get('endpoint'))and nonempty(usb_meta.get('evidence'))
 rec=[segment_analysis(s,allowed,offset,u,target)for s in segments.values()]
 # Never aggregate inactive/mixed/unqualified captures as active evidence.
 active=[(r,st,ps)for r,st,ps in rec if r['role']in ('active','reference')and r['continuous']]
 excluded_active=[r['id']for r,st,ps in rec if r['role']in ('active','reference')and not r['continuous']]
 pool=[f for r,st,ps in active for f in ps]
 ph=phase_summary(pool)
 scored=sum(r['bin_counts']['scored']for r,st,ps in active if r['bin_counts'])
 used=sum(bool(r['bin_counts']and r['bin_counts']['scored'])for r,st,ps in active)
 support_reasons=list(why);negative=[];pooled_hist=Counter()
 if allowed:
  if excluded_active:support_reasons.append('declared active captures without guaranteed continuity: '+', '.join(excluded_active))
  if used<MIN_SEGMENTS or scored<MIN_ACTIVE_BINS:
   support_reasons.append('insufficient active continuous capture: need 3 segments and 10000 scored microframes')
  for r,st,ps in active:
   b=r['bin_counts']
   if not b:continue
   pooled_hist.update({int(k):v for k,v in b['histogram'].items()})
   if b['empty']or b['multiple']:negative.append(r['id']+': optical per-microframe count not one-to-one')
   if not b['scored']:support_reasons.append(r['id']+': no complete unambiguous microframes')
   if b['excluded_USB_intervals']or b['ambiguous_boundary_bins']:support_reasons.append(r['id']+': missing/ambiguous hardware SOF coverage')
   d=r['drift']
   if d['ambiguous_half_cycle_steps']:support_reasons.append(r['id']+': unwrap ambiguity')
   if d['max_excursion_us']is not None and d['max_excursion_us']*1000+2*u>EXCURSION_LIMIT_NS:negative.append(r['id']+': continuous phase excursion exceeds target')
   if d['max_abs_fitted_drift_us']is not None and d['max_abs_fitted_drift_us']*1000+2*u>PHASE_TOLERANCE_NS:negative.append(r['id']+': fitted drift over observed run exceeds target')
   if r['optical_period']['short_intervals']or r['optical_period']['long_intervals']:negative.append(r['id']+': optical pulse interval short/long relative to observed median')
  if ph is None or ph['mean_cycle']is None:support_reasons.append('no defined circular mean from clean single-pulse bins')
  elif ph['absolute_residual_us']['p99_us']*1000+u>PHASE_TOLERANCE_NS:negative.append('pooled circular residual with uncertainty exceeds 2 us P99 target')
 ref,ref_note,ref_id=reference(meta,rec,u)if allowed else(None,'phase gate failed',None)
 order={k:i for i,k in enumerate(segments)}
 for r,st,ps in rec:
  applicable=ref if ref_id is None or order[r['id']]>order[ref_id] else None
  r['relock']=relock(meta,segments[r['id']],st,applicable,u)if allowed else[]
 eg=exposure_gate(meta)
 optical_met=allowed and not support_reasons and not negative
 status='OPTICAL_PHASE_CRITERIA_MET_IN_SUPPLIED_DATA'if optical_met else ('CRITERIA_NOT_MET'if allowed and negative else 'BLOCKED')
 return dict(input_valid=True,capture_kind=meta['capture_kind'],device=meta['device'],capture_source=meta['capture_source'],metadata_self_reported_not_authenticated=True,phase_metrics_allowed=allowed,phase_gate_reasons=why,
   method=dict(nominal_USB_microframe_ns=NOMINAL_NS,USB_interval_tolerance_ns=SOF_TOLERANCE_NS,phase_target_ns=PHASE_TOLERANCE_NS,phase_excursion_target_ns=EXCURSION_LIMIT_NS,minimum_active_continuous_segments=MIN_SEGMENTS,minimum_scored_microframes=MIN_ACTIVE_BINS,relative_uncertainty_ns=u,optical_delay_correction_ns=offset,correction_convention='true relative optical timestamp = raw optical timestamp - calibrated optical_offset_ns',relock_consecutive_bins=RELOCK_RUN,target_USB_packets_verified=target),
   segments=[r for r,st,ps in rec],active_summary=dict(scored_microframes=scored,used_continuous_segments=used,excluded_active_segments=excluded_active,pooled_optical_count_ratio=(sum(k*v for k,v in pooled_hist.items())/scored if scored else None),pooled_optical_count_histogram={str(k):v for k,v in sorted(pooled_hist.items())},circular_phase=ph,status=status,blocking_reasons=support_reasons,contradictory_observations=negative),
   reference_phase_fraction=ref,reference_note=ref_note,
   optical_phase_criteria_met=optical_met,exposure_mapping_gate_reasons=eg,exposure_phase_candidate_only=optical_met and not eg,
   SensorLock_verified=False,ORCUS_hardware_verified=False,physical_latency_measured=False,frame_to_USB_payload_latency_not_calculated=True,
   limitations=['Counts concern observed light pulses, not missing exposure frames; detector loss remains an alternative.', 'No bridging separate captures, unobserved gaps, or invalid/ambiguous SOF intervals.', 'Release or W119 host events are not optical reference.', 'Any optical-phase result is conditional on independently calibrated capture metadata; no assertion of underlying feedback loop or actual data association.'])

def cli():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('metadata');p.add_argument('edges_csv');p.add_argument('-o','--output')
 args=p.parse_args()
 try:
  if Path(args.metadata).stat().st_size>1_000_000:raise InputError('metadata exceeds size cap')
  def invalid_constant(x):raise InputError('nonfinite JSON constant: '+x)
  def unique_keys(items):
   d={}
   for k,v in items:
    if k in d:raise InputError('duplicate metadata key: '+k)
    d[k]=v
   return d
  meta=json.loads(Path(args.metadata).read_text('utf-8-sig'),parse_constant=invalid_constant,object_pairs_hook=unique_keys)
  with open(args.edges_csv,encoding='utf-8-sig',newline='')as f:
   reader=csv.DictReader(f)
   if reader.fieldnames!=['segment_id','timestamp','event']:raise InputError('exact CSV header segment_id,timestamp,event required')
   r=analyze(meta,parse_rows(meta,reader))
  rc=0
 except (InputError,ValueError,TypeError,OSError,KeyError,OverflowError)as e:
  r=dict(input_valid=False,error=str(e),phase_metrics_allowed=False,optical_phase_criteria_met=False,exposure_phase_candidate_only=False,SensorLock_verified=False,ORCUS_hardware_verified=False)
  rc=2
 text=json.dumps(r,indent=2,ensure_ascii=False,allow_nan=False)+'\n'
 if args.output:
  try:
   with Path(args.output).open('x',encoding='utf-8')as f:f.write(text)
  except OSError as e:
   print('Cannot create a new report file: '+str(e),file=sys.stderr);return 2
 else:print(text,end='')
 return rc
if __name__=='__main__':sys.exit(cli())

