import json
from pathlib import Path
from probe236 import interval,LAB
def analyze(path):
    report=[]
    for row in json.loads(path.read_text(encoding='utf8')):
        if 'samples' not in row or not row['samples']:continue
        a=row['start']
        windows=[]
        for z in row['samples']:
            d=interval(a,z)
            d['active']=(d['hit']+d['miss'])/max(1,d['reads'])
            d.update(end_us=z['end_us'],u=z['u'],bias=(int.from_bytes((z['page8'][7]&65535).to_bytes(2,'little'),'little',signed=True)/32768))
            windows.append(d)
            a=z
        ok=[w for w in windows if w['usable']]
        sums={k:sum(w[k] for w in ok) for k in ('reads','hit','miss','busy','accepted','nonzero','qualified','long_gaps')}
        report.append(dict(target=a['phase_us'],gain=a['gain'],base=a['base'],run_min=a['run_min'],full=interval(row['start'],a),windows=windows,usable=len(ok),sums=sums))
        print(a['phase_us'],len(ok),'active/hit/busy/end/u/nonzero/qualified/long_gaps')
        for w in windows:
            print('  %5.1f %5.1f %5.1f %3d %3d %6d %6d %6d'% (w['active']*100,100*(w['active_hit_ratio'] or 0),w['busy_ratio']*100,w['end_us'],w['u'],w['nonzero'],w['qualified'],w['long_gaps']))
    return report
if __name__=='__main__':
    paths=sorted(f for f in (LAB/'evidence').glob('*.json') if f.name.startswith('phase-') or f.name.endswith('-sweep.json'))
    output={f.name:analyze(f) for f in paths}
    if not any(output.values()):raise SystemExit('No sweep samples')
    (LAB/'analysis236.json').write_text(json.dumps(output,indent=2))
