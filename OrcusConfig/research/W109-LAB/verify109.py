"""W109 host-only evidence checker; no HID, firmware image, MMIO, or network."""
import argparse,bisect,csv,hashlib,json,math,statistics,struct,subprocess,unittest
from collections import Counter
from pathlib import Path
BASE=Path(__file__).resolve().parent; R=BASE.parent
COMMIT='54d2896430812595195869ed84557678c38374e3'
PERIOD=1<<27
def need(ok,msg):
 if not ok: raise ValueError(msg)
def decode(row,seen):
 page=int(row['page']);need(page in (0,1,2),'wrong page')
 if row['raw']=='A3':return page,None
 a=bytes.fromhex(row['raw'])
 need(len(a)==65 and a[0]==0 and a[1] in (2,161) and a[3:9]==bytes.fromhex('003a0196007a') and a[13:17]==bytes([74+page,127,8,1]),'bad header')
 n=a[9:13];need(n!=bytes(4) and n not in seen,'bad nonce');seen.add(n)
 return page,struct.unpack_from('<12I',a,17)
def brackets(words):
 prev=None;bad=[];pairs=[];levels=Counter();widths=Counter();runs=[];run=0
 for i,x in enumerate(words):
  if x in (30,62):
   bad.append((i,'wide' if x==30 else 'delta'));prev=None
   if run:runs.append(run)
   run=0;continue
  t=x>>5;w=(x>>1)&15;y=x&1;need(w<=8,'reserved slot')
  if prev is not None:
   last,oldw,oldy=prev;delta=(t-last)%PERIOD
   need(delta<PERIOD//2,'order/epoch unknown')
   need(delta+1>=oldw,'brackets out of chronological order')
   # Tick quantization: previous GPIO time >= old start; new GPIO time < new end+1.
   pairs.append((delta+w+1,oldy!=y))
  prev=(t,w,y);levels[y]+=1;widths[w]+=1;run+=1
 if run:runs.append(run)
 return bad,pairs,levels,widths,runs
def mouse(path):
 seen=set();miss=Counter();why=Counter();lev=Counter();wid=Counter();pairs=[];runs=Counter();cat=Counter();n=0;usable=0
 with path.open(encoding='utf-8-sig') as f:
  for row in csv.DictReader(f):
   p,w=decode(row,seen)
   if p!=2:continue
   n+=1
   if w is None:cat['A3']+=1;continue
   bad,pr,l,ww,rr=brackets(w)
   for i,k in bad:miss[i]+=1;why[k]+=1
   lev.update(l);wid.update(ww);pairs+=pr;runs.update(rr)
   cat['empty' if len(bad)==12 else 'partial' if bad else 'complete']+=1
   usable+=12-len(bad)
 hist=Counter(x for x,_ in pairs)
 return dict(csv_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),page2_attempts=n,windows=dict(cat),valid=usable,full_window_policy_valid_on_same_run=12*cat['complete'],recovered_on_same_run=usable-12*cat['complete'],reason=dict(why),miss_count_by_zero_based_slot=[miss[i] for i in range(12)],sampled_level=dict(lev),aperture_us=dict(wid),valid_run_lengths=dict(runs),adjacent_valid_pairs=len(pairs),worst_case_transition_bracket_us_hist=dict(sorted(hist.items())),level_changes=sum(b for _,b in pairs),pair_bounds_at_most_2us=sum(x<=2 for x,_ in pairs),hardware_edges_measured=False,optical_frames_measured=False)
def grid_score(p,F,changes):
 return sum(0<(p-t)%F<=width for t,width in changes)
def crossvalidate(run):
 F=run['frame'];ph=run['pred'][0];series=run['series'];mid=len(series)//2
 need(F>0 and all(b[0]>a[0] for a,b in zip(series,series[1:])), 'time order')
 def dif(s):return [(a[0]-ph,b[0]-a[0]) for a,b in zip(s,s[1:]) if a[1]!=b[1] and 0<b[0]-a[0]<F]
 train,test=dif(series[:mid]),dif(series[mid:])
 if not train or not test:return None
 grid=[i/10 for i in range(math.ceil(F*10))];scores=[grid_score(x,F,train) for x in grid];best=max(scores)
 # An actual maximizer, not an average across wrap; deterministic tie break.
 candidates=[x for x,v in zip(grid,scores) if v==best];chosen=candidates[(len(candidates)-1)//2]
 return dict(train_hits=best,train_changes=len(train),test_hits=grid_score(chosen,F,test),test_changes=len(test),phase_from_reference_grid_us=chosen,period_us=round(F,3),reference_clock_fit_fraction=run.get('frac'))
def git(repo,obj):
 return subprocess.check_output(['git','-C',str(repo),'show',COMMIT+':'+obj])
def references(repo):
 res={}
 for stem in ('reg_0153_p60','reg_0153_vs_light_c','reg_0153_p75','reg_0007_vs_light'):
  path='out/rig/'+stem+'.json';raw=git(repo,path);data=json.loads(raw);runs=[crossvalidate(v) for v in data];runs=[v for v in runs if v]
  res[stem]=dict(path=path,sha256=hashlib.sha256(raw).hexdigest(),runs=len(runs),train_changes=sum(x['train_changes'] for x in runs),test_changes=sum(x['test_changes'] for x in runs),test_hits=sum(x['test_hits'] for x in runs),per_run=runs)
 return res
def sources():
 a=json.loads((R/'DEEPSEEK-FRAME-LAB/evidence/sensor_stock_audit.json').read_text(encoding='utf-8-sig'))
 cases=a['cases'];s=a['summary'];need(len(cases)==s['cases_total'],'stock artifact')
 d=(R/'FLASH-MOTION-LAB/sdk/nrf54h20_cpurad.dtsi').read_text()
 need('nonsecure-channels = <8 9 10 11 12>;' in d and 'source-channels = <3>;' in d,'SDK mismatch')
 return dict(stock_image_sha256=s['stock_sha256'],synthetic_stock_cases=len(cases),synthetic_0153_read_events=sum(c['frame_reg_0153_reads'] for c in cases),stock_scope='Only existing startup/recipe/dispatch traces with stub reads; not proof of absence on other paths.',reference_only_grtc_nonsecure_CC=[8,9,10,11,12],W107_free_CC=[7,13,14],intersection=[],ORCUS_runtime_authorization_verified=False)
class Test(unittest.TestCase):
 def test_sentinels(self):
  for ix in range(12):
   for value in (30,62):
    w=[i*64+2+(i>ix) for i in range(12)];w[ix]=value
    bad,pairs,levels,ws,rs=brackets(w);self.assertEqual(len(bad),1);self.assertEqual(sum(c for _,c in pairs),0);self.assertEqual(sum(rs),11)
 def test_wrap(self):
  p=brackets([((PERIOD-1)<<5)|2,3])[1];self.assertEqual(p,[(3,True)])
 def test_bad(self):
  for w in ([18],[32*100,32*1],[8*2,32]):
   with self.assertRaises(ValueError): brackets(w)
 def test_reserved_page(self):
  with self.assertRaises(ValueError):decode(dict(page='3',raw='A3'),set())
 def test_model(self):
  F=80;phi=40;r={'frame':F,'pred':[0],'series':[[t,int((t-phi)//F)%256] for t in range(0,2000,7)]}
  out=crossvalidate(r);self.assertEqual(out['test_hits'],out['test_changes']);self.assertLessEqual(abs(out['phase_from_reference_grid_us']-phi),1.1)
 def test_constant(self):
  self.assertIsNone(crossvalidate(dict(frame=80,pred=[0],series=[[t,4] for t in range(20)])))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--ref',type=Path,default=Path('D:/code/hyperdrako'));ap.add_argument('--csv',type=Path,default=R/'W108-LAB/live.csv');ap.add_argument('--json',action='store_true');opt=ap.parse_args()
 if not unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Test)).wasSuccessful():raise SystemExit(1)
 out=dict(W108=mouse(opt.csv),references=references(opt.ref),stock_and_sdk=sources(),source_commit=COMMIT,device_access=False)
 if opt.json:(BASE/'evidence.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
 print(json.dumps(out['W108']));print(out['stock_and_sdk'])
 for k,v in out['references'].items():print(k,v['runs'],str(v['test_hits'])+'/'+str(v['test_changes']))
if __name__=='__main__':main()
