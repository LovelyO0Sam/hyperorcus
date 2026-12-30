"""Read-only original timing evidence audit. No device/MMIO, no firmware output.
Only published EGG changelog text; do not inspect any EGG binary or protected data.
Recompute the historical *same-run* software PLL observation summaries without
combining different clocks, runs, or versions as a paired physical measurement.
"""
from pathlib import Path
import csv,struct,hashlib,json,sys,itertools
HERE=Path(__file__).resolve().parent;R=HERE.parent;ROOT=R.parent
sys.path.insert(0,str(R/'W154-LAB'))
from audit154 import pinned
PINS={
 'research/W71-WIRED-PLL-LAB/trial-20261227-122707.csv':'18bf61cc1242706f266eeddf804340a66b35f8cfcff31fe07f5fd7bf21edd651',
 'research/W72-PLL-SPI-VERIFY-LAB/trial-20261227-123321.csv':'a0d2b5528bbd87ac712492d55ba76ad45c7fba90b4c43f48fc5ba1bc83d5e247',
 'research/W73-PHASE-TUNING-LAB/trial-20261227-123856.csv':'368405a439dc465303bf23d84f179780f25571df08e96734461bc278253ff9cf',
 'research/W74-LONG-LEASE-LAB/soak.csv':'570d6ba55550ca8a8c65dd2fe987942f88fa8398f2f8daa76c2c99001e9124a3',
 'research/W74-LONG-LEASE-LAB/soak.err':'c352e3da33873180b936a96ebf2bbf278c12e76dd7e8e0b6b4f20dacd922e4ba',
 'research/W73-PHASE-TUNING-LAB/trial-20261227-123856.err':'8d6b27bc592c957a4fc29246f1612e95732ccc8c33797efcda8f65b84a5d2715',
 'research/W74-LONG-LEASE-LAB/firmware.py':'ef984b87515fb0e1a063507778b2f58a0c7778fdd82b82ed788d7d372c296fce',
 'research/W147-LAB/evidence.json':'9e19bfbd2da7743ff7028bb49a643ec2f94029b68a804d236be4465d299a7296',
 'research/W149-LAB/evidence.json':'4f250b7cc23fea5785c41cb85c61f1f71aaad44ac729aa2d438822ec8a3e5066',
 'research/W112-LAB/spi-regression.json':'74e2b3205d8a028c270539415241e2170b881551f0061c7ca04757d54c1a2c16',
 'research/W112-LAB/usb-regression.json':'e2466ef5e9cd851f560d192e4425a0e21cdcae9b0b021dd5bc3ebcab55aa57d2',
 'research/W134-LAB/spi-regression.json':'b2c05de6dc7b2c09dbb255504082852757fc58010b707c5c28ae68a90edcad40',
 'release/WIRED-SOF-GUARD-W1/W1-manifest.json':'569ed2f1ec192a3393ce23b2e173407f7e34efc608d650eb200db0dbb2c88f61',
 'research/W107-LAB/live.json':'eaea96c3ba6e3e87a2c304ca4f0f98a1fc28f68f824c6716d198f398e084c3bc',
 'research/W134-LAB/audit.json':'0be5c146e45464094887f0b989e3452afc26913656a6e082d407d471bbb24e61',
 'control-studio-w71-r27/Panel71.cs':'2031151dee236445d07762789f2f81f79463ee9069473c939206f53678a61aa0',
 'control-studio-w72-r27/Panel72.cs':'8f71b6f64a974ae52d357444234773dc42015f8331f3988d763fd6ee2c767560',
 'control-studio-w73-r27/Panel73.cs':'5e8ffa649ace2f2ccd56fad11de98f8cdbe969a5607f62fdb1609d99cb308737',
 'control-studio-w74-r27/Panel74.cs':'54e917295135092a59627493356414f881a5fd9061e7730881613a7f1e825bd7'}
FILES={71:'research/W71-WIRED-PLL-LAB/trial-20261227-122707.csv',72:'research/W72-PLL-SPI-VERIFY-LAB/trial-20261227-123321.csv',73:'research/W73-PHASE-TUNING-LAB/trial-20261227-123856.csv',74:'research/W74-LONG-LEASE-LAB/soak.csv'}
EGG=Path(r'D:\code\xa25\egg_web\updater_103\Changelog.txt');EGG_SHA='005309dec11eae74215b08e6870164fde2784e2eceef2205ddce8d78d8429c34'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads((ROOT/p).read_text('utf-8-sig'))
def text(p):return (ROOT/p).read_text('utf-8-sig')

def decode(v,row):
 # Decode previously recorded response only, never construct/send requests.
 a=bytes.fromhex(row['report_hex']);p=row['page'];magic={'stats':0x48,'arm':0x49,'arm75':0x49,'arm81':0x4b,'arm87':0x4c,'arm90':0x4d,'soak':0x4e}[p]
 assert len(a)==65 and a[0]==a[3]==a[7]==0 and a[1]in (0xa1,2) and a[5]==1
 assert a[4]==(58 if p=='stats'else 10) and a[6]==(0x96 if p=='stats'else 0x16)
 assert a[8]==a[14]==int(str(v),16) and a[13]==magic and struct.unpack_from('<H',a,15)[0]==0x100+v
 nonce=struct.unpack_from('<I',a,9)[0];assert nonce
 w=struct.unpack_from('<12I',a,17) if p=='stats'else None
 if w:
  assert w[7]<=7 and w[2]<=124 and w[4]in (0,115,*range(121,130)) and w[6]in (0,*range(121,130))
  assert w[5]<=(14400000 if v==74 else 16384)
  if w[11]>>16:assert w[10]>>16<=(w[10]&65535)<=(w[11]&65535)<=124
 return nonce,w

def observed(v):
 rows=list(csv.DictReader(open(ROOT/FILES[v],encoding='utf-8-sig')))
 dec=[decode(v,r)for r in rows];assert len({z[0]for z in dec})==len(rows)
 assert [r['host_utc']for r in rows]==sorted(r['host_utc']for r in rows)
 groups=itertools.groupby(zip(rows,dec),key=lambda z:int(z[0].get('target_us',87 if v==74 else 75)))
 out=[]
 for target,items in groups:
  seq=list(items);assert [r['page']for r,d in seq[:2]]==['stats',('soak'if v==74 else 'arm'+str(target)if v==73 else 'arm')]
  pre=seq[0][1][1];assert pre[5]==pre[6]==0
  assert all(r['page']=='stats'for r,d in seq[2:]);post=[d[1]for _,d in seq[2:]];active=[w for w in post if w[7]==2];end=post[-1]
  assert len(active)==len(post)-1 and end[5]==end[6]==0 and end[7]==3 and end[4]==115
  budget=240000 if v==74 else 16384;assert end[1]==end[9]==budget and all(w[1]+w[5]==budget and w[9]-w[1]in (0,1)for w in post)
  assert all(w[3]==0 for w in post)
  assert all(all(a[i]<=b[i]for i in (0,1,3,9))and a[11]>>16<=b[11]>>16 for a,b in zip(post,post[1:]))
  assert all(a[10]>>16>=b[10]>>16 and (a[11]&65535)<=(b[11]&65535)for a,b in zip(post,post[1:]))
  if v>=73:assert all(w[8]>>8==target for w in post)
  if v>=72:
   assert end[11]>>16==(3749 if v==74 else 255)
   spi=[end[10]>>16,end[10]&65535,end[11]&65535]
  else:assert end[10]==end[11]==0;spi=None
  out.append(dict(target_us=target,arm_ack_host_utc=seq[1][0]['host_utc'],last_stats_host_utc=seq[-1][0]['host_utc'],
   baseline_idle_excluded_from_trial=True,active_poll_snapshots=len(active),terminal_snapshots=1,
   accepted_timer_phase_count=end[1],timer_latest_values_observed_range_us=[min(w[2]for w in post),max(w[2]for w in post)],timer_last_us=end[2],
   active_compare_values_observed_range_us=[min(w[4]for w in active),max(w[4]for w in active)],compare_updates=end[0],
   compare_updates_per_accepted_timer_phase=round(end[0]/end[1],9),sparse_motion_SPI_callback_accepted_count=end[11]>>16,
   cumulative_sampled_callback_SOFTWARE_SOF_age_min_last_max_us=spi,device_diagnostic_reject_count=end[3],
   terminal_compare_us=end[4],terminal_lease_remaining=end[5],terminal_owner=end[6],terminal_state=end[7],
   software_sof_marker_minus_accepted_timer_phase_snapshot_histogram={str(k):sum(w[9]-w[1]==k for w in post)for k in (0,1)},
   equal_terminal_counts_do_not_prove_per_cycle_pairing=True,monotonic_counts_and_sampled_extrema=True,software_timestamp_only_not_physical_spi_start_end_or_USB_completion=True,
   nonce_uniqueness_checked_independent_request_bytes_unavailable=True))
 return dict(file=FILES[v],validated_distinct_response_headers=len(rows),separate_trials=out)

def present_hooks_and_optimizations():
 image,stock=pinned();p=R/'W112-LAB/W112-RELEASE.hex';assert sha(p)=='59caff9a5fdefc7620b4578dcc307af2d3485a1ed7728bb0442dfdce431e8d2e';w112=type(image)(p)
 # The old source explicitly defines ordinary software timing taps at these
 # established locations, without executing or building it. Only inspect
 # current original/plain ORCUS images; no external protected firmware.
 src=text('research/W74-LONG-LEASE-LAB/firmware.py')
 assert 'POST=0xe06dd06' in src and 'b.branch(POST,period' in src and 'USB=0xe078374' in src and 'b.branch(USB,sof' in src
 assert 'SPI=0xe06d7dc' in src and 'b.branch(SPI,spi' in src and "*inc(72),'tst r0,#63'" in src
 ranges=[('old_software_timer_post_dispatch_tap',0xe06dd06,4),('old_software_usb_sof_stamp_tap',0xe078374,4),
  ('old_sparse_callback_observer_tap',0xe06d7dc,4),('old_lease_init_tap',0xe0805ea,4),
  ('ordinary_native_rate_select',0xe06de64,0x26),('ordinary_timer_irq',0xe06dce8,0x48),('ordinary_report_selector',0xe072a7c,0x1bc),
  ('ordinary_mouse_class_software_sof_callback',0xe080596,2)]
 for name,a,n in ranges:assert image.get(a,n)==stock.get(a,n),name
 assert image.get(0xe080596,2)==b'\x70\x47'
 opts=[('W112 acquire_load_A',0xe06dc3e,4),('W112 acquire_load_B',0xe06dc5c,4),('W112 ordinary type3 private stack record init',0xe08b40c,12)]
 for name,a,n in opts:assert w112.get(a,n)==image.get(a,n)!=stock.get(a,n),name
 old=load('research/W112-LAB/spi-regression.json')['ordinary_6B'];new=load('research/W134-LAB/spi-regression.json')['ordinary_6B']
 assert old['w111_total']==new['w134_total']==108 and old['w111_to_cs']==new['w134_to_cs']==36 and old['cs_to_start_both']==new['cs_to_start_both']==67
 usb=load('research/W112-LAB/usb-regression.json');assert usb['init_counts_before']==[70]and usb['init_counts_after']==[6]
 return dict(known_old_W74_phase_taps_not_inherited=True,stock_identical_W134_ordinary_timing_regions=[name for name,a,n in ranges],
  ordinary_software_class_sof_noop=True,confirmed_W112_ordinary_optimizations_retained_exact_bytes=[name for name,a,n in opts],
  prior_independent_offline_instruction_counts_W108_W112_W134=[old['w108_total'],old['w111_total'],new['w134_total']],
  native_cs_to_start_instruction_count_unchanged=67,prior_offline_type3_init_before_after=[70,6],
  W134_current_known_fifo_offline_only=load('research/W134-LAB/audit.json'),
  cannot_exclude_every_dynamic_or_uncovered_path=True,no_physical_latency_claim=True)

def main():
 for p,h in PINS.items():assert sha(ROOT/p)==h,p
 assert sha(EGG)==EGG_SHA;egg=EGG.read_text('utf-8-sig');assert all(x in egg for x in ('Version 1.02:','Version 1.03:','synchronizing sensor SPI reads with USB Start-of-Frame (SOF) tokens','Small increase in click latency while the mouse was in motion','Scroll wheel becoming unresponsive after disabling Max Sensor FPS Mode'))
 runs={f'W{v}':observed(v)for v in FILES}
 w74=runs['W74']['separate_trials'][0];assert w74['cumulative_sampled_callback_SOFTWARE_SOF_age_min_last_max_us']==[90,96,105] and w74['compare_updates']==31930
 assert 'TARGET=87 TIMER_N=240000 TIMER_LAST=88 SPI_MIN=90 SPI_LAST=96 SPI_MAX=105 SPI_N=3749 REJECT=0 WRITES=31930 RESTORED=115' in text('research/W74-LONG-LEASE-LAB/soak.err')
 # W73 host poll rejection is separate from zero rejected device markers.
 assert (ROOT/'research/W73-PHASE-TUNING-LAB/trial-20261227-123856.err').read_bytes().count(b'Read-only sample rejected:')==1
 runs['W73']['host_read_errors_not_device_rejects']=1
 prior=load('research/W149-LAB/evidence.json')['existing_device_logs'];w1=load('release/WIRED-SOF-GUARD-W1/W1-manifest.json')
 assert w1['experimental'] and not w1['hardware_flash_tested'] and w1['original_default_wired_sync_off'] and not w1['native_sensorlock']
 out=dict(history_only=True,no_device_or_physical_MMIO=True,no_firmware_build_or_output=True,EGG_published_changelog_text_only=True,
  EGG_concepts=['align SPI read scheduling with USB SOF','check click path during motion','check wheel lifecycle after mode transition'],
  old_phase_trials_separate=runs,prior_W69_unchanged_passive_observations=[{k:r[k]for k in ('file','callback_ordinal_mean_us','baseline_and_final_min_us','baseline_and_final_max_us','motion_per_sof_marker')}for r in prior['w69_actual_pairs']],
  prior_W99_separate_passive_observation={k:prior['w99_existing_evidence'][k]for k in ('mean_us_per_sampled_ordinal','sparse_valid','sparse_reject','software_post_start_to_callback_entry_us')},
  W1= dict(manifest_experimental=True,default_disabled=True,hardware_not_tested=True,ambiguous_guard_rejections=w1['guard_verification']['ambiguous_cases_rejected']),
  code_lineage=present_hooks_and_optimizations(),evidence_limits=['No paired same-image phase OFF and ON optical/USB/SPI/worker latency trial.',
  'W74 fixed 30 s finite lease and automatic restoration actually logged; no indefinite 30min run shown, no physical fault/cancel acceptance.',
  'Sparse eligible callback entrance samples every64, no denominator proof for every acquisition, no physical exposure or SPI clock timing.',
  'Latest timer phase values from host polls are not a per-cycle phase distribution or paired with each SPI event.',
  'W71/W72/W73/W74 are distinct trials. W69/W99 passive nominal timing not the same-image controls; no cross-version subtraction as measured improvement.',
  'W134 ordinary software SOF callback is no-op and known old active timing taps absent; W112 ordinary latency optimizations retained. No safe active transplant or direct 115us change justified.',
  'W149 and W154/155 ordinary report correctness blockers remain independent of phase timing; EGG mode-specific wheel bug is not proved in ORCUS.'])
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()


