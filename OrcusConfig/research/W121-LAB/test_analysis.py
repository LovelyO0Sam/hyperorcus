"""Synthetic-only verification of W121; no I/O except explicit example export."""
import copy,csv,io,json,unittest,random
from analyze import *

def metadata(specs,kind='synthetic'):
 return dict(format='w121-capture-v1',time_unit='ns',timestamp_order='monotonic_unwrapped_per_segment',capture_kind=kind,device='SYNTHETIC FIXTURE - NOT ORCUS',capture_source='generated synthetic event stream',
   clock=dict(same_domain=True,optical_clock_id='synthetic-common',usb_clock_id='synthetic-common',common_clock_evidence='synthetic common clock assumption',usb_sof_source='hardware_usb_sof'),
   calibration=dict(status='documented',optical_event_definition='pulse_centroid',edge_extraction_evidence='synthetic one marker per pulse',reference='synthetic calibration fixture, not measured',calibration_date='synthetic',dark_control_passed=True,waveform_reviewed=True,no_clipping=True,threshold_calibrated=True,uncertainty_includes_offset_resolution_timewalk=True,uncertainty_includes_timebase_sync=True,optical_sample_interval_ns=50,min_optical_pulse_width_ns=1000,detector_bandwidth_hz=5_000_000,signal_snr=20,usb_timestamp_resolution_ns=16.67,relative_uncertainty_ns=100,optical_offset_ns=250),
   exposure_mapping=dict(status='unverified'),USB_target=dict(verified_target_only=True,endpoint='synthetic ep',evidence='fixture target endpoint'),external_marker_evidence='fixture external marker, not actual motion',external_marker_clock_id='synthetic-common',external_marker_uncertainty_ns=100,
   reference_phase=dict(fraction_of_microframe=.16,source='synthetic predeclared baseline'),
   segments=[dict(id=sid,start=0,end=1000+n*125000+5000,continuous=cont,role=role,condition='synthetic '+role)for sid,n,role,cont in specs])
def segment(sid,n,phases=None,omit_sof=(),markers=(),packets=True):
 events=[]
 for i in range(n+1):
  if i not in omit_sof:events.append((1000+i*125000,'usb_sof'))
 for i in range(n):
  fs=phases(i)if phases is not None else [20_000+((i%7)-3)*50]
  for p in fs:events.append((1000+i*125000+p+250,'optical_pulse'))
  if packets:
   events.append((1000+i*125000+90_000,'usb_in'))
   events.append((1000+i*125000+91_000,'usb_data'))
 events.extend(markers)
 return [dict(segment_id=sid,timestamp=t,event=k)for t,k in sorted(events)]
def evaluate(meta,rows):
 return analyze(meta,parse_rows(meta,rows))
def one(n=40,**kw):
 m=metadata([('a',n,'active',True)])
 return m,segment('a',n,**kw)
def big():
 specs=[('a',3360,'active',True),('b',3360,'active',True),('c',3360,'active',True)]
 return metadata(specs),sum((segment(s,n)for s,n,_,_ in specs),[])

class OfflineTests(unittest.TestCase):
 def test_stable_full_coverage_never_physical(self):
  m,rows=big();report=evaluate(m,rows)
  self.assertTrue(report['phase_metrics_allowed'])
  self.assertTrue(report['optical_phase_criteria_met'])
  self.assertEqual(report['active_summary']['scored_microframes'],10080)
  self.assertEqual(report['active_summary']['pooled_optical_count_ratio'],1)
  self.assertEqual(report['active_summary']['pooled_optical_count_histogram'],{'1':10080})
  self.assertGreater(report['active_summary']['circular_phase']['concentration'],.999)
  self.assertFalse(report['exposure_phase_candidate_only'])
  self.assertTrue(report['exposure_mapping_gate_reasons'])
  self.assertFalse(report['SensorLock_verified']);self.assertFalse(report['ORCUS_hardware_verified'])
  self.assertFalse(report['physical_latency_measured'])
  self.assertEqual(report['segments'][0]['target_USB_packet_bin_histogram']['usb_data'],{'1':3360})
 def test_other_board_mapping_cannot_confirm_ORCUS(self):
  m,rows=one();m['capture_kind']='reference_board'
  m['exposure_mapping']=dict(status='independently_verified',one_pulse_per_exposure=True,device=m['device'],evidence='synthetic other board metadata',optical_role='exposure_end',marker_definition='pulse_centroid')
  r=evaluate(m,rows)
  self.assertFalse(r['exposure_phase_candidate_only'])
  self.assertIn('another board',r['exposure_mapping_gate_reasons'][0])
 def test_short_capture(self):
  m,r=one();a=evaluate(m,r)
  self.assertTrue(a['phase_metrics_allowed']);self.assertFalse(a['optical_phase_criteria_met'])
  self.assertEqual(a['segments'][0]['bin_counts']['single'],40)
  self.assertEqual(a['active_summary']['status'],'BLOCKED')
 def test_separate_clocks(self):
  m,r=one();m['clock']['same_domain']=False;m['clock']['usb_clock_id']='another'
  a=evaluate(m,r);self.assertFalse(a['phase_metrics_allowed'])
  self.assertIsNone(a['segments'][0]['phase']);self.assertIsNone(a['segments'][0]['bin_counts'])
  self.assertIsNotNone(a['segments'][0]['optical_period']['intervals'])
 def test_os_timestamp_not_hardware(self):
  m,r=one();m['clock']['usb_sof_source']='host_WM_INPUT'
  self.assertFalse(evaluate(m,r)['phase_metrics_allowed'])
 def test_unknown_calibration(self):
  m,r=one();m['calibration']={}
  a=evaluate(m,r);self.assertFalse(a['phase_metrics_allowed']);self.assertFalse(a['exposure_phase_candidate_only'])
 def test_gate_sampling_width_bandwidth_uncertainty(self):
  changes={'optical_sample_interval_ns':100,'min_optical_pulse_width_ns':400,'detector_bandwidth_hz':1_000_000,'signal_snr':4,'relative_uncertainty_ns':501,'dark_control_passed':False,'waveform_reviewed':False,'no_clipping':False,'threshold_calibrated':False,'uncertainty_includes_timebase_sync':False,'relative_uncertainty_ns':501}
  for k,v in changes.items():
   with self.subTest(field=k):
    m,r=one();m['calibration'][k]=v
    self.assertFalse(evaluate(m,r)['phase_metrics_allowed'])
  m,r=one();m['calibration']['relative_uncertainty_ns']=1
  self.assertFalse(evaluate(m,r)['phase_metrics_allowed'])
 def test_drop_duplicate_can_have_unit_average_ratio(self):
  m,r=one(phases=lambda i:[]if i==7 else [20_000,40_000]if i==10 else[20_000])
  a=evaluate(m,r);b=a['segments'][0]['bin_counts']
  self.assertEqual((b['empty'],b['multiple'],b['ratio']),(1,1,1))
  self.assertEqual(a['active_summary']['status'],'CRITERIA_NOT_MET')
  self.assertFalse(a['optical_phase_criteria_met'])
 def test_missing_run_does_not_bridge_missing_USB_interval(self):
  m,r=one(20,phases=lambda i:[]if 4<=i<=10 else[20_000],omit_sof=(7,))
  a=evaluate(m,r)['segments'][0]
  self.assertEqual(a['bin_counts']['excluded_USB_intervals'],1)
  self.assertEqual(a['empty_optical_runs']['runs'],2)
  self.assertEqual(a['empty_optical_runs']['longest_bins'],3)
  self.assertEqual(a['empty_optical_runs']['longest_duration_us'],375)
 def test_FPS_16k(self):
  m,r=one(phases=lambda i:[20_000,82_500]);a=evaluate(m,r);b=a['segments'][0]['bin_counts']
  self.assertEqual(b['ratio'],2);self.assertEqual(b['multiple'],40)
  self.assertAlmostEqual(a['segments'][0]['optical_period']['intervals']['median_us'],62.5)
 def test_FPS_20k(self):
  n=40;m,r=one(n,phases=lambda i:[t-i*125_000 for t in range(10_000,n*125_000,50_000)if i*125_000<=t<(i+1)*125_000])
  a=evaluate(m,r);self.assertEqual(a['segments'][0]['bin_counts']['ratio'],2.5)
  self.assertEqual(a['segments'][0]['optical_period']['intervals']['median_us'],50)
  self.assertFalse(a['optical_phase_criteria_met'])
 def test_variable_FPS_and_USBgap(self):
  m,r=one(phases=lambda i:[20_000]if i<20 else [20_000,82_500],omit_sof=(10,))
  a=evaluate(m,r);b=a['segments'][0]['bin_counts']
  self.assertEqual(b['excluded_USB_intervals'],1);self.assertEqual(b['scored'],38);self.assertEqual(b['multiple'],20)
  self.assertLess(a['segments'][0]['drift']['max_excursion_us'],1)
 def test_circular_wrap_near_zero_does_not_look_halfcycle(self):
  m,r=one(phases=lambda i:[124_000]if i%2 else [1000])
  a=evaluate(m,r);s=a['segments'][0]
  self.assertGreater(s['phase']['concentration'],.99)
  self.assertLessEqual(s['phase']['absolute_residual_us']['p99_us'],1.01)
  self.assertGreater(s['drift']['phase_wrap_steps'],0)
  self.assertFalse(a['optical_phase_criteria_met']) # pulse periods jump, not a proof
 def test_fractional_cycle_drift(self):
  m,r=one(400,phases=lambda i:[20_000+100*i]);a=evaluate(m,r)
  d=a['segments'][0]['drift'];self.assertGreater(d['max_abs_slope_us_per_s'],799)
  self.assertAlmostEqual(d['max_excursion_us'],39.9,places=4)
  self.assertFalse(a['optical_phase_criteria_met'])
 def test_phase_boundary_ambiguity(self):
  m,r=one(phases=lambda i:[50])
  a=evaluate(m,r);b=a['segments'][0]['bin_counts']
  self.assertEqual(b['scored'],0);self.assertEqual(b['ambiguous_boundary_bins'],40)
  self.assertFalse(a['optical_phase_criteria_met'])
 def test_exact_halfcycle_unwrap_unresolved(self):
  m,r=one(phases=lambda i:[20_000]if i%2 else[82_500]);a=evaluate(m,r)
  self.assertGreater(a['segments'][0]['drift']['ambiguous_half_cycle_steps'],0)
  self.assertFalse(a['optical_phase_criteria_met'])
 def test_segment_boundaries_not_stitched(self):
  specs=[('early',20,'active',True),('late',20,'active',True)]
  m=metadata(specs);r=segment('early',20,lambda i:[10_000])+segment('late',20,lambda i:[110_000])
  a=evaluate(m,r)
  self.assertEqual([s['drift']['max_excursion_us']for s in a['segments']],[0,0])
  self.assertEqual(a['active_summary']['used_continuous_segments'],2)
  self.assertFalse(a['optical_phase_criteria_met'])
 def test_noncontinuous_active_excluded(self):
  m,r=one();m['segments'][0]['continuous']=False
  a=evaluate(m,r);s=a['segments'][0]
  self.assertIsNone(s['bin_counts']);self.assertIsNone(s['optical_period']['intervals'])
  self.assertEqual(a['active_summary']['excluded_active_segments'],['a'])
 def test_relock_explicit_reference_and_uncertainty(self):
  n=50;m=metadata([('pause',n,'pause_mixed',True)])
  r=segment('pause',n,lambda i:[60_000]if i<20 else[20_000],markers=[(1000,'pause_end')])
  a=evaluate(m,r);rel=a['segments'][0]['relock'][0]
  self.assertEqual(rel['status'],'observed_phase_run')
  self.assertEqual(rel['first_qualifying_observation_us'],2520)
  self.assertEqual(rel['confirmation_through_last_microframe_us'],3500)
  self.assertEqual(rel['conservative_marker_optical_uncertainty_us'],.2)
  self.assertEqual(a['active_summary']['scored_microframes'],0)
 def test_relock_gap_not_bridged(self):
  n=50;m=metadata([('pause',n,'pause_mixed',True)])
  r=segment('pause',n,lambda i:[60_000]if i<20 else[20_000],omit_sof=(10,),markers=[(1000,'pause_end')])
  a=evaluate(m,r)
  self.assertEqual(a['segments'][0]['relock'][0]['status'],'unresolved_capture_or_USB_gap')
 def test_relock_no_future_or_self_reference(self):
  specs=[('first',40,'pause_mixed',True),('ref',250,'reference',True)]
  m=metadata(specs);del m['reference_phase'];m['reference_segment_id']='ref'
  r=segment('first',40,markers=[(1000,'pause_end')])+segment('ref',250)
  a=evaluate(m,r);self.assertIsNotNone(a['reference_phase_fraction'])
  self.assertEqual(a['segments'][0]['relock'][0]['status'],'not_evaluable')
 def test_relock_requires_marker_calibration(self):
  m=metadata([('pause',40,'pause_mixed',True)]);del m['external_marker_uncertainty_ns']
  a=evaluate(m,segment('pause',40,markers=[(1000,'motion_start')]))
  self.assertEqual(a['segments'][0]['relock'][0]['status'],'not_evaluable')
 def test_relock_missing_reference(self):
  m=metadata([('pause',40,'pause_mixed',True)]);del m['reference_phase']
  a=evaluate(m,segment('pause',40,markers=[(1000,'motion_start')]))
  self.assertEqual(a['segments'][0]['relock'][0]['status'],'not_evaluable')
 def test_unverified_usb_target_packet_counts(self):
  m,r=one();m['USB_target']={}
  a=evaluate(m,r);self.assertIsNone(a['segments'][0]['target_USB_packet_counts_in_scored_bins'])
  self.assertTrue(a['phase_metrics_allowed'])
 def test_no_pulses_only_observed_empty_not_exposure_loss(self):
  m,r=one(phases=lambda i:[]);a=evaluate(m,r)
  self.assertEqual(a['segments'][0]['bin_counts']['empty'],40)
  self.assertIsNone(a['segments'][0]['phase'])
  self.assertFalse(a['exposure_phase_candidate_only'])
 def test_offset_corrected_and_units(self):
  m,r=one(phases=lambda i:[20_000]);m['time_unit']='us'
  for s in m['segments']:
   for k in ('start','end'):s[k]=str(Decimal(s[k])/1000)
  for x in r:x['timestamp']=str(Decimal(x['timestamp'])/1000)
  a=evaluate(m,r)
  self.assertAlmostEqual(a['segments'][0]['phase']['mean_cycle'],.16)
 def test_raw_timestamp_wrap_rejected(self):
  m,r=one();r[4]['timestamp']=1
  with self.assertRaises(InputError):parse_rows(m,r)
 def test_duplicate_exact_timestamp_rejected_without_guess(self):
  m,r=one();r.insert(1,copy.copy(r[0]))
  with self.assertRaises(InputError):parse_rows(m,r)
 def test_bad_timestamps_and_field_types(self):
  for x in ('nan','inf','-1','1.25','1e30',None):
   m,r=one();r[0]['timestamp']=x
   with self.assertRaises(InputError):parse_rows(m,r)
  m,r=one();r[0]['event']='exposure_end'
  with self.assertRaises(InputError):parse_rows(m,r)
 def test_bad_metadata(self):
  for k,v in [('time_unit','ticks'),('format','unknown'),('capture_kind','unknown'),('timestamp_order','wrapped')]:
   m,r=one();m[k]=v
   with self.assertRaises(InputError):parse_rows(m,r)
 def test_outside_segment_and_duplicate_segment(self):
  m,r=one();r[-1]['timestamp']=m['segments'][0]['end']+1
  with self.assertRaises(InputError):parse_rows(m,r)
  m,r=one();m['segments'].append(copy.copy(m['segments'][0]))
  with self.assertRaises(InputError):parse_rows(m,r)
 def test_segment_resume_rejected(self):
  specs=[('a',10,'active',True),('b',10,'active',True)];m=metadata(specs)
  r=segment('a',10)+segment('b',10)+segment('a',10)
  with self.assertRaises(InputError):parse_rows(m,r)
 def test_actual_hardware_SOF_intervals_not_assumed_grid(self):
  n=80;m=metadata([('a',n,'active',True)])
  ts=[1000]
  for i in range(n):ts.append(ts[-1]+(124900 if i%2 else 125100))
  e=[(t,'usb_sof')for t in ts]
  e.extend((a+round((b-a)*.16)+250,'optical_pulse')for a,b in zip(ts,ts[1:]))
  r=[dict(segment_id='a',timestamp=t,event=k)for t,k in sorted(e)]
  z=evaluate(m,r)['segments'][0]
  self.assertEqual(z['bin_counts']['single'],n)
  self.assertAlmostEqual(z['phase']['mean_cycle'],.16,places=5)
  self.assertLess(z['phase']['absolute_residual_us']['max_us'],.001)
 def test_signed_optical_offset_and_large_epoch(self):
  m,r=one(phases=lambda i:[20_000]);m['calibration']['optical_offset_ns']=-250
  shift=10**17
  for seg in m['segments']:
   seg['start']+=shift;seg['end']+=shift
  for x in r:x['timestamp']+=shift-(500 if x['event']=='optical_pulse'else 0)
  z=evaluate(m,r)['segments'][0]
  self.assertAlmostEqual(z['phase']['mean_cycle'],.16)
  self.assertEqual(z['bin_counts']['single'],40)
 def test_explicit_optical_event_definition_required(self):
  m,r=one();del m['calibration']['optical_event_definition']
  self.assertFalse(evaluate(m,r)['phase_metrics_allowed'])
 def test_malformed_calibration_has_no_positive_metrics(self):
  m,r=one();m['calibration']=['bad']
  x=evaluate(m,r)
  self.assertFalse(x['phase_metrics_allowed'])
  self.assertFalse(x['exposure_phase_candidate_only'])
 def test_prior_reference_segment_can_qualify_relock_observation(self):
  specs=[('ref',250,'reference',True),('pause',40,'pause_mixed',True)]
  m=metadata(specs);del m['reference_phase'];m['reference_segment_id']='ref'
  a=evaluate(m,segment('ref',250)+segment('pause',40,markers=[(1000,'pause_end')]))
  self.assertIsNotNone(a['reference_phase_fraction'])
  self.assertEqual(a['segments'][1]['relock'][0]['status'],'observed_phase_run')
  self.assertFalse(a['SensorLock_verified'])
 def test_csv_roundtrip(self):
  m,r=one();f=io.StringIO();w=csv.DictWriter(f,fieldnames=['segment_id','timestamp','event']);w.writeheader();w.writerows(r);f.seek(0)
  self.assertEqual(evaluate(m,csv.DictReader(f))['segments'][0]['bin_counts']['single'],40)
if __name__=='__main__':
 unittest.main(verbosity=2)
