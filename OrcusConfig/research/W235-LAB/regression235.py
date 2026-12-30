"""Run both firmware generations without overwriting W225.hex with W235."""
import build235
import regression,subprocess,sys,json
from pathlib import Path
lab=build235.LAB
if __name__=='__main__':
    regression.run()
    results={'W225':[x for _,names in regression.suites for x in names.split()]}
    results['W235']=[]
    for name in ['build235','test235','test_host235','model235']:
        output=subprocess.check_output([sys.executable,'-B',name+'.py'],cwd=lab)
        (lab/'evidence'/(name+'.log')).write_bytes(output)
        results['W235'].append(name)
    results['sha256']=json.loads((lab/'test235.json').read_text())['sha256']
    (lab/'regression235.json').write_text(json.dumps(results,indent=2))
