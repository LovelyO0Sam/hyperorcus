"""Read existing E5 wired telemetry on a bounded idle run. No setting changes."""
import json
import struct
import time
import sys
import subprocess
import secrets
from pathlib import Path
from collections import Counter
from datetime import datetime


def unpack(raw):
    if len(raw)!=30 or raw[:2]!=b'\x00\x32' or raw[27]&254!=254:
        raise ValueError('unexpected telemetry')
    sof,spi,lead,ns,nr,cs,cr,stock=struct.unpack_from('<8H',raw,4)
    return dict(target=raw[2],state=raw[3],sof=sof,spi=spi,lead=lead,ns=ns,nr=nr,
                consumed_sof=cs,consumed_spi=cr,stock=stock,ticks=raw[21],
                timer=int.from_bytes(raw[22:24],'little'))


def summarize(rows):
    out = {}
    for stage in ('status','mixed'):
        block=[r for r in rows if r['stage']==stage and 'ns' in r]
        if len(block)<2:
            continue
        sof=spi=0
        diffs=[]
        for a,b in zip(block,block[1:]):
            if not 0<b['t']-a['t']<4:
                raise ValueError('ambiguous counter interval')
            ds=(b['ns']-a['ns'])&65535
            dr=(b['nr']-a['nr'])&65535
            if max(ds,dr)>32767:
                raise ValueError('possible reset')
            sof+=ds
            spi+=dr
            diffs.append(ds-dr)
        dt=block[-1]['t']-block[0]['t']
        out[stage]=dict(n=len(block),span_s=round(dt,3),sof_hz=round(sof/dt,2),
                        spi_hz=round(spi/dt,2),counter_delta=sof-spi,
                        delta_hist=dict(Counter(diffs)),states=dict(Counter(x['state'] for x in block)),
                        lead_ticks=dict(Counter(x['lead'] for x in block)),
                        timer_ticks=dict(Counter(x['timer'] for x in block)))
    out['bursts']=sum('observation' in r for r in rows)
    out['failures']=sum('observation' in r and not r['observation']['valid'] for r in rows)
    return out


def worker():
    from obs_e5_reader import C, Device, REPORT, wire_packet, decode_reply
    path=Path(__file__).parent/'measurements'/time.strftime('e5-stability-%Y%m%d-%H%M%S.jsonl')
    print(path.name,flush=True)
    with Device() as d, path.open('x',encoding='utf8') as f:
        if not d.validate()['firmware_family'].startswith('ZERO beta10-compatible'):
            raise IOError('unexpected baseline')
        started=time.monotonic()
        for i in range(480):
            stage='status' if i<240 else 'mixed'
            now=time.monotonic()
            row=dict(stage=stage,t=now-started,at=datetime.now().isoformat())
            if stage=='mixed' and i%2:
                nonce=secrets.randbits(32) or 1
                q=C.create_string_buffer(wire_packet(nonce),REPORT)
                if not d.h.HidD_SetFeature(d.handle,q,REPORT):
                    raise IOError('E5 request failed')
                time.sleep(.03)
                raw=C.create_string_buffer(REPORT)
                if not d.h.HidD_GetFeature(d.handle,raw,REPORT):
                    raise IOError('E5 reply failed')
                obs=decode_reply(nonce,raw.raw)
                if obs is None:
                    raise IOError('stale packet')
                row['observation']=obs
            else:
                row.update(unpack(d.get('beta')))
                if row['target']==0 or row['ticks']!=8:
                    raise IOError('wired 8K SOF unavailable')
            row['host_ms']=round((time.monotonic()-now)*1000,3)
            print(json.dumps(row),file=f,flush=True)
            if 'observation' in row and not row['observation']['valid']:
                raise IOError('device rejected E5, stopping')
            time.sleep(max(0,.25-(time.monotonic()-now)))
    print(json.dumps(summarize([json.loads(line) for line in path.read_text().splitlines()])))


if __name__=='__main__':
    if sys.argv[1:]==['--worker']:
        worker()
    elif sys.argv[1:]==['--idle-e5']:
        subprocess.run([sys.executable,'-B',__file__,'--worker'],timeout=145,check=True)
    else:
        raise SystemExit('Explicit --idle-e5 required')
