"""Compare complete runs and the original 5 s quality filter separately."""
import json
from pathlib import Path
lab=Path(__file__).resolve().parent

def ratios(row):
    n=row['reads']
    if not n:return None
    active=row['hit']+row['miss']
    return dict(reads=n,active_pct=100*active/n,hit_pct=100*row['hit']/active if active else None,
                busy_pct=100*row['busy']/n,ref_pct=100*row['accepted']/n,nonzero_pct=100*row['nonzero']/n,
                qualified=row['qualified'],long_gaps=row['long_gaps'],miss=row['miss'],
                correction_pct=100*row['qualified']/row['miss'] if row['miss'] else None)

def main():
    results={}
    for name,rows in json.loads((lab/'analysis236.json').read_text()).items():
        raw=json.loads((lab/'evidence'/name).read_text(encoding='utf8'))
        complete=[r for r in raw if 'end' in r]
        if not complete:continue
        assert len(complete)==len(rows)
        for index,(r,run) in enumerate(zip(rows,complete)):
            samples=[run['start']]+run['samples']
            assert len(samples)>1 and all(z['mode']==3 and z['schema']=='0x0231' for z in samples)
            assert all(len({z[k] for z in samples})==1 for k in ('phase_us','base','gain','run_min'))
            assert sum(w['reads'] for w in r['windows'])==r['full']['reads']
            results[name+'#'+str(index)]=dict(run_min=r['run_min'],all=ratios(r['full']),filtered=ratios(r['sums']),
                usable=r['usable'],windows=len(r['windows']),u=[w['u'] for w in r['windows']],
                strong_run=[z['strong_run'] for z in samples[1:]],bias=[round(w['bias'],5) for w in r['windows']],
                decoded=r['full']['decoded'],status={k:max(z[k] for z in samples) for k in ('errors','watchdog','overrun','wraps')})
    assert results
    (lab/'compare236.json').write_text(json.dumps(results,indent=2))
    for k,v in results.items(): print(k,v)
if __name__=='__main__':main()
