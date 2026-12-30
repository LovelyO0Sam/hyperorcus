"""Run both firmware generations without overwriting W225.hex with W236."""
import build236
import regression,subprocess,sys,json
from pathlib import Path
lab=build236.LAB
if __name__=='__main__':
    regression.run()
    old=lab.parent/'W235-LAB'
    for script in ('test235.py','test_host235.py'):
        subprocess.run([sys.executable,'-B',script],cwd=old,check=True)
    results={'W225':[x for _,names in regression.suites for x in names.split()]}
    results['W235']=['test235','test_host235']
    results['W236']=[]
    for name in ['build236','test236','test_host236','model236']:
        output=subprocess.check_output([sys.executable,'-B',name+'.py'],cwd=lab)
        (lab/'evidence'/(name+'.log')).write_bytes(output)
        results['W236'].append(name)
    results['sha256']=json.loads((lab/'test236.json').read_text())['sha256']
    (lab/'regression236.json').write_text(json.dumps(results,indent=2))
