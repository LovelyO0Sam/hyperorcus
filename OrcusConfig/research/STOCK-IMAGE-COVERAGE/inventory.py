"""Stock ordinary-readable input inventory. No instruction/data interpretation or container access.

Only Intel HEX record headers, lengths, aggregate intervals and checksums for
three already documented stock application HEX files are checked. No load,
dump, decode or analysis of their payloads, and no device IO.
"""
from pathlib import Path
from collections import Counter
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
STOCK=ROOT/'bin/source/firmware/ORCUS'
FILES=[
 dict(role='mouse_cpurad',device='ORCUS mouse',core='CPURAD',pid='37B0:0042',subdir='mouse',
      name='DM198_8K_Mouse_54H20_capurad_code_v0.0.1.9_20261018.hex',
      sha256='a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed',
      file_bytes=494603,start=0x0e067000,end=0x0e091ea4,defined=175770),
 dict(role='receiver_cpuapp',device='Crystal 8K receiver',core='CPUAPP',pid='37B0:0036',subdir='receiver',
      name='DM198_8K_Dongle_54H20_capuapp_code_v0.0.1.9_20261018.hex',
      sha256='d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1',
      file_bytes=121267,start=0x0e03a800,end=0x0e045044,defined=43056),
 dict(role='receiver_cpurad',device='Crystal 8K receiver',core='CPURAD',pid='37B0:0036',subdir='receiver',
      name='DM198_8K_Dongle_54H20_capurad_code_v0.0.1.9_20261018.hex',
      sha256='3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3',
      file_bytes=263337,start=0x0e0b1000,end=0x0e0c7d84,defined=93564),
]
COPY_LAYOUT=((0x0e08a570,0x23001c58,0x4d88),(0x0e08f2f8,0x230069e0,0x2b98))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read_json(p):return json.loads(p.read_text('utf-8-sig'))
def merge(intervals):
    out=[]
    for a,b in sorted(intervals):
        assert a<b
        if out and a<=out[-1][1]:
            out[-1]=(out[-1][0],max(out[-1][1],b))
        else:out.append((a,b))
    return out
def intervals_only(p):
    upper=0;eof=False;r=[];counts=Counter();size=0
    for i,line in enumerate(p.read_text('ascii').splitlines(),1):
        assert not eof and line.startswith(':'),(p.name,i)
        raw=bytes.fromhex(line[1:])
        assert len(raw)>=5 and len(raw)==raw[0]+5 and sum(raw)%256==0,(p.name,i)
        n,lo,typ=raw[0],int.from_bytes(raw[1:3],'big'),raw[3]
        counts[typ]+=1
        if typ==0:
            assert n>0 and lo+n<=65536
            r.append((upper+lo,upper+lo+n));size+=n
        elif typ==1:
            assert n==0 and lo==0;eof=True
        elif typ in (2,4):
            assert n==2 and lo==0
            # Standard address extension, not payload analysis.
            upper=int.from_bytes(raw[4:6],'big')<<(4 if typ==2 else 16)
        elif typ in (3,5):
            # Count/check format only. Do not report or interpret entry contents.
            assert n==4 and lo==0
        else:raise AssertionError((p.name,i,'unexpected record kind'))
    assert eof and r
    m=merge(r);defined=sum(b-a for a,b in m)
    assert defined==size,'duplicate/overlapping data records'
    return m,defined,dict(sorted(counts.items()))
def file_row(f):
    p=STOCK/f['subdir']/f['name']
    if not p.is_file():raise FileNotFoundError(p.name)
    assert p.stat().st_size==f['file_bytes'] and sha(p)==f['sha256'],p.name
    m,d,c=intervals_only(p)
    a,b=m[0][0],m[-1][1]
    assert (a,b,d)==(f['start'],f['end'],f['defined'])
    return dict(role=f['role'],device=f['device'],core=f['core'],normal_app_pid=f['pid'],version='0.0.1.9',
      path=p.relative_to(ROOT).as_posix(),format='documented ASCII Intel HEX',file_bytes=f['file_bytes'],
      sha256=f['sha256'],address_begin=hex(a),address_end_exclusive=hex(b),
      address_span_bytes=b-a,defined_record_bytes=d,inter_record_gap_bytes=b-a-d,
      interval_count=len(m),contiguous_record_intervals=[dict(begin=hex(x),end_exclusive=hex(y),bytes=y-x)for x,y in m],
      record_type_counts=c,interpretation='layout only; data contents not interpreted')
def map_path_to_file(a,n):
    for s,d,m in COPY_LAYOUT:
        if d<=a<d+m:
            assert a+n<=d+m,'copied span crosses known mapping'
            return s+a-d
    return a
def entries_by_role(rows):
    return set(int(r['address'],16)&~1 for r in rows)
def current_maps():
    base=ROOT/'research'
    mp=base/'STOCK-FUNCTION-MAP-MOUSE/functions.json'
    usbp=base/'STOCK-FUNCTION-MAP-USB/evidence.json'
    usbc=base/'STOCK-FUNCTION-MAP-USB/catalog.json'
    m,u,uc=read_json(mp),read_json(usbp),read_json(usbc)
    mm=m['functions'];uu=uc;ma=entries_by_role(mm);ua=entries_by_role(uu)
    assert len(ma)==m['count_catalogued_function_entries'] and len(ua)==u['metrics']['catalogued_entry_points']
    span_intervals=[]
    for rows,key in ((mm,'comparison_span_not_function_size'),(uu,'verified_span_bytes')):
        for r in rows:
            n=r.get(key)
            if n is not None and n>0:
                a=map_path_to_file(int(r['address'],16)&~1,n)
                # Only map spans declared by existing ordinary maps. Do not read their bytes.
                if not (FILES[0]['start']<=a<a+n<=FILES[0]['end']):
                    raise AssertionError('mapped span outside known input')
                span_intervals.append((a,a+n))
    merged=merge(span_intervals)
    mouse=dict(ordinary_mouse_map_entries=len(ma),ordinary_usb_map_entries=len(ua),
               duplicated_entry_labels_by_address=len(ma&ua),unique_catalogued_entry_addresses=len(ma|ua),
               distinct_bytes_in_existing_selected_span_unions=sum(b-a for a,b in merged),
               span_measurement_note='Union of already catalogued bounded spans mapped to source address. Not whole function bodies or decompiled bytes.',
               ordinary_config_families=u['metrics']['prior_w140_supported_setting_families'],
               public_hid_template_classes=u['metrics']['scoped_descriptor_classes'],
               speed_template_arrays=u['metrics']['scoped_speed_template_arrays'],
               sources=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p))for p in (mp,usbp,usbc)])
    # Third ordinary map is optional and discovered by directory name only.
    # Exact schema pinned in this inventory generation if supplied by peer.
    return mouse
def main():
    rows=[file_row(f) for f in FILES]
    folders={}
    for subdir in ('mouse','receiver'):
        folders[subdir]=sorted(p.name for p in (STOCK/subdir).iterdir()if p.is_file())
    containers=[]
    # Directory metadata only; do not open/hash/extract these EXE containers.
    for p in sorted((ROOT/'bin/stock').iterdir()):
        if p.is_file() and p.name in (
          'LAMZU Crystal 8K Receiver 00.00.01.09 Fac 37B0 0036 2 20261018_15_45_21.exe',
          'LAMZU ORCUS H20 8K Mouse 00.00.01.09 Fac 37B0 0042 1 20261018_15_45_21.exe'):
            containers.append(dict(name=p.name,file_bytes=p.stat().st_size,inspection='filename and size only; not opened'))
    assert len(containers)==2
    release=read_json(ROOT/'release/W134-FIFO-WIRED/manifest.json')
    release_ref=dict(path='release/W134-FIFO-WIRED/manifest.json',
                     manifest_sha256=sha(ROOT/'release/W134-FIFO-WIRED/manifest.json'),
                     artifact_role='mouse_cpurad',artifact_sha256=release['artifacts']['mouse']['sha256'],
                     receiver_changed=release['receiver_changed'],sensorlock_claim=release['sensorlock'])
    mouse=current_maps()
    dirs=sorted(p.name for p in (ROOT/'research').iterdir()if p.is_dir() and p.name.startswith('STOCK-FUNCTION-MAP-'))
    missing=[dict(role='mouse_cpuapp',status='not listed in local target.py image set and no separate file in documented stock mouse directory',
                  inference='no conclusion about board content, availability elsewhere, rights, or protections')]
    # Source availability only, not reconstructed-code claim.
    result=dict(scope='three documented ordinary-readable app HEX inputs; metadata only',
                source_manifest='bin/source/ORCUS/target.py',source_manifest_sha256=sha(ROOT/'bin/source/ORCUS/target.py'),
                images=rows,aggregate=dict(known_readable_hex_files=len(rows),file_bytes=sum(r['file_bytes']for r in rows),
                      defined_record_bytes=sum(r['defined_record_bytes']for r in rows),note='separate logical image roles; neither board flash size nor code coverage'),
                missing_roles=missing,directory_listing_names_only=folders,opaque_original_updater_containers=containers,
                documented_release=release_ref,ordinary_mouse_map=mouse,ordinary_map_directories_seen=dirs,
                receiver_map_status='pending or not integrated in this snapshot; do not assume any receiver coverage or absence from whole project',
                whole_firmware_function_count=None,complete_vendor_source_confirmed=False,whole_firmware_decompilation_percent=None,
                no_device_io=True,no_firmware_output=True,no_container_content_access=True)
    print(json.dumps(result,indent=2,ensure_ascii=True))
if __name__=='__main__':main()
