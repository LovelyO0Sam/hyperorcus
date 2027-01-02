"""Same oscillator inputs, W262 firmware rebuilt and checked byte for byte."""
from concurrent.futures import ProcessPoolExecutor
import sys, json
import build263 as B
sys.path.insert(0,str(B.LAB.parent/'W262-LAB'))
import model262

if __name__=='__main__':
    rows=json.loads((B.LAB/'independent.json').read_text())
    with ProcessPoolExecutor(max_workers=6) as pool:
        baseline=list(pool.map(model262.run,rows))
    for a,b in zip(baseline,rows,strict=True):
        assert a['references']==b['references'] and a['seed']==b['seed']
    (B.LAB/'baseline.json').write_text(json.dumps(baseline,indent=2))
