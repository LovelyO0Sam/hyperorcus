import json,sys
from pathlib import Path
from probe235 import interval,LAB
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
        sums={k:sum(w[k] for w in ok) for k in ('reads','hit','miss','busy','accepted')}
        report.append(dict(target=a['phase_us'],full=interval(row['start'],a),windows=windows,usable=len(ok),sums=sums))
        print(a['phase_us'],len(ok),'active/hit/busy/end/u')
        for w in windows:
            print('  %5.1f %5.1f %5.1f %3d %3d'% (w['active']*100,100*(w['active_hit_ratio'] or 0),w['busy_ratio']*100,w['end_us'],w['u']))
    return report
if __name__=='__main__':
    output={f.name:analyze(f) for f in sorted((LAB/'evidence').glob('phase-*.json'))}
    (LAB/'analysis235.json').write_text(json.dumps(output,indent=2))
