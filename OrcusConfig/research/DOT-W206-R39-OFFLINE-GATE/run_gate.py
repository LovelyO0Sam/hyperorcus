"""One-command baseline-only offline verification. No device, updater or flash invocation."""
import hashlib, json, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
TASKS=(
 ('base_mouse','W206-LAB/test206.py','baseline'),
 ('base_receiver','W207-R39-LAB/test39.py','baseline'),
 ('host_diagnostic','DOT-W206-HOST-CHECK/test_host.py','baseline'),
 ('release_integrity','DOT-W206-R39-RELEASE-CHECK/verify_release.py','baseline'),
 ('release_tests','DOT-W206-R39-RELEASE-CHECK/test_release.py','baseline'),
 ('integration_link','DOT-W206-INTEGRATION-CHECK/check_integration.py','integration'),
 ('integration_tests','DOT-W206-INTEGRATION-CHECK/test_integration.py','baseline'),
 ('queue_native','DOT-W206-QUEUE-LOSS-CHECK/audit.py','queue'),
 ('queue_reference','DOT-W206-QUEUE-LOSS-CHECK/test_queue_reference.py','baseline'),
 ('capture_model','DOT-R39-CAPTURE-FRESHNESS/audit.py','capture'),
 ('capture_tests','DOT-R39-CAPTURE-FRESHNESS/test_audit.py','baseline'),
 ('profiles','DOT-W206-ACTIVE-PROFILE-CHECK/audit.py','profiles'),
)


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def classify(kind, stdout):
    if kind=='baseline': return 'PASS',None
    j=json.loads(stdout)
    if kind=='integration':
        if j['versions']['W206-LAB']['status']!='NO_DIRECT_OR_NESTED_CALL':
            return 'REVIEW_REQUIRED','Build linkage changed from baseline'
        return 'KNOWN_LIMIT','Old feedback hook absent; wireless closure unverified'
    if kind=='queue':
        if any(v['tested']!=96 or v['loss_cases']!=16 for v in j['versions'].values()):
            return 'REVIEW_REQUIRED','Queue behavior changed; inspect results'
        return 'KNOWN_LIMIT','48 forced-burst loss cases across 3 versions; no real frequency established'
    if kind=='capture':
        if (j['wrong_schedules'],j['missing_schedules'])!=(1,2):
            return 'REVIEW_REQUIRED','Abstract model behavior changed'
        return 'KNOWN_LIMIT','Conditional timestamp attribution model counters; real reachability unknown'
    if kind=='profiles':
        if len(j['results'])!=4 or any(v.get('transactions')!=284 or not v.get('matches_stock') for v in j['results'].values()):
            return 'FAIL','Ordinary config regression differs'
        return 'PASS','Physical application remains untested'
    return 'FAIL','Unknown classifier'


def main():
    pins=json.loads((HERE/'entrypoint-pins.json').read_text(encoding='utf-8-sig'))
    checks=[]; start=time.monotonic()
    with tempfile.TemporaryDirectory(prefix='orcus-offline-',dir=HERE) as scratch:
        cwd=Path(scratch)
        for name,rel,kind in TASKS:
            f=ROOT/rel; t=time.monotonic()
            row={'name':name,'entrypoint':rel}
            if not f.is_file() or sha(f)!=pins.get(rel):
                row.update(status='REVIEW_REQUIRED',comment='Entrypoint changed or missing; no execution')
            else:
                try:
                    result=subprocess.run([sys.executable,'-B',str(f)],cwd=cwd,capture_output=True,timeout=120)
                    row['exit_code']=result.returncode
                    row['output_sha256']=hashlib.sha256(result.stdout).hexdigest()
                    stdout=result.stdout.decode('utf-8',errors='replace')
                    if result.returncode:
                        row.update(status='FAIL',comment='Nonzero exit',error_excerpt=result.stderr.decode('utf-8',errors='replace')[-300:])
                    else:
                        row['status'],row['comment']=classify(kind,stdout)
                        if name=='base_mouse':
                            actual=cwd/'test206.json'
                            saved=ROOT/'W206-LAB'/'test206.json'
                            if not actual.exists() or sha(actual)!=sha(saved): row.update(status='FAIL',comment='Baseline replay JSON mismatch')
                        if name=='base_receiver' and 'PASS R39' not in stdout: row.update(status='FAIL',comment='Expected PASS marker missing')
                        if name=='release_integrity': row.update(comment='Integrity checker passed; recovery documentation known incomplete (see separate corrected inventory)')
                except (OSError,ValueError,KeyError,subprocess.TimeoutExpired) as exc:
                    row.update(status='FAIL',comment=type(exc).__name__)
            row['seconds']=round(time.monotonic()-t,3)
            checks.append(row)
    report={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'baseline_only':True,'hardware_verified_by_this_run':False,'elapsed_seconds':round(time.monotonic()-start,3),'checks':checks,'eligible_for_hardware_or_flash':False}
    print(json.dumps(report,indent=2))
    return 1 if any(r['status'] in ('FAIL','REVIEW_REQUIRED') for r in checks) else 0

if __name__=='__main__':sys.exit(main())
