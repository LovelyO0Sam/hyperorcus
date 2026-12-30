"""Offline 36x36 gray payload reassembly. No HID access or inferred exposure times."""
import argparse, csv, hashlib, json
from pathlib import Path
SIZE=36*36
FIELDS=['timestamp_us','session','sequence','frame_start','data_hex']

def unpack(rows, emit, timeout=10000):
    if timeout<=0: raise ValueError('timeout')
    buf=bytearray()
    stats=dict(frames=0,breaks=0,discarded_bytes=0,received_bytes=0)
    previous=None
    synced=False
    for row in rows:
        t,seq=int(row['timestamp_us']),int(row['sequence'])
        sid,start=row['session'],row['frame_start']
        data=bytes.fromhex(row['data_hex'])
        if not sid or min(t,seq)<0 or start not in ('0','1') or not data or None in row:
            raise ValueError('invalid packet')
        stats['received_bytes']+=len(data)
        if previous:
            ps,pt,pq=previous
            if sid==ps and (seq<=pq or t<pt): raise ValueError('duplicate or reordered capture')
            if sid!=ps or seq!=pq+1 or t-pt>timeout:
                synced=False
                stats['breaks']+=1
        previous=sid,t,seq
        if not synced or start=='1':
            stats['discarded_bytes']+=len(buf)
            buf.clear()
            synced=start=='1'
        if not synced:
            stats['discarded_bytes']+=len(data)
            continue
        pos=0
        while pos<len(data):
            if not buf: first=t,seq
            take=min(SIZE-len(buf),len(data)-pos)
            buf.extend(data[pos:pos+take])
            pos+=take
            if len(buf)==SIZE:
                emit((stats['frames'],sid,*first,t,seq,hashlib.sha256(buf).hexdigest()),bytes(buf))
                stats['frames']+=1
                buf.clear()
    stats['discarded_bytes']+=len(buf)
    assert stats['received_bytes']==stats['frames']*SIZE+stats['discarded_bytes']
    return stats

def convert(source,out,timeout):
    import tempfile
    if out.exists(): raise FileExistsError(out)
    with source.open(encoding='utf-8-sig',newline='') as f,tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        base=Path(tmp)/'frames'
        base.mkdir()
        reader=csv.DictReader(f)
        if reader.fieldnames!=FIELDS: raise ValueError(FIELDS)
        with (base/'frames.gray').open('xb') as raw,(base/'index.csv').open('x',newline='',encoding='utf8') as idx:
            writer=csv.writer(idx)
            writer.writerow(['frame','session','first_us','first_seq','last_us','last_seq','sha256'])
            def emit(meta,data):
                raw.write(data)
                writer.writerow(meta)
            stats=unpack(reader,emit,timeout)
        (base/'stats.json').write_text(json.dumps(stats,indent=2))
        base.rename(out)
        return stats

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--timeout-us',type=int,default=10000)
    a=p.parse_args()
    print(convert(a.csv,a.out,a.timeout_us))
