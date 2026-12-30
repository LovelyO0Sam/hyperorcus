"""Reprocess the E5 live evidence set. No device calls."""
import json
from pathlib import Path
from phase_e5_series import summarize
from phase_e5_stability import summarize as stability
from phase_usb_continuity import audit_presence,trace_audit
from phase_host_batches import read

DATA=Path(__file__).parent/'measurements'


def rows(name):
    return [json.loads(s) for s in (DATA/name).read_text(encoding='utf-8-sig').splitlines()]


def evidence():
    telemetry=rows('e5-stability-20261226-091959.jsonl')
    checks=rows('usb-presence-20261226-091856.jsonl')+rows('usb-presence-20261226-092552.jsonl')
    checks.sort(key=lambda r:r['at'])
    events=json.loads((DATA/'usb-removals-initial.json').read_text(encoding='utf-8-sig'))
    traces=[trace_audit(folder,events) for folder in sorted(DATA.glob('trace-20261226T01*-8000'))
            if folder.is_dir() and folder.name.split('-')[1] <= '20261226T012406155Z']
    return dict(moving=summarize(rows('e5-moving-20261226-090751.jsonl')),
                idle=summarize(rows('e5-idle-20261226-090908.jsonl')),
                excluded='e5-idle-20261226-090842.jsonl',
                telemetry=stability(telemetry),
                monitoring=dict(start=checks[0]['at'],end=checks[-1]['at'],**audit_presence(checks)),
                trace_checks=traces,
                host=[read(DATA/r['trace']) for r in traces if r['eligible']],
                physical_latency_measured=False,sensorlock=False)


if __name__=='__main__':
    print(json.dumps(evidence(),indent=2))

