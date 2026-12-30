"""Finite, read-only ordinary USB/HID map. No device IO, disassembly scan, or firmware modifications."""
from pathlib import Path
import hashlib, collections, json, sys
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'bin/source'))
from ORCUS.target import IMAGES
from superlamzu.hexfile import Image
COPIES=((0x0e08a570,0x23001c58,0x4d88),(0x0e08f2f8,0x230069e0,0x2b98))
CLASSES=[('mouse',0x23006ff4,0x0e08a09f,91),('auxiliary',0x23006fb8,0x0e089ffc,163),('configuration-envelope-only',0x23006f7c,0x0e089fe8,20)]
EXPECTED_W134='345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def flash(a):return next((s+a-d for s,d,n in COPIES if d<=a<d+n),a)
def rd(im,a,n):
    f=flash(a)
    assert all(f+i in im.mem for i in range(n)),(hex(a),n)
    return im.get(f,n)
def u32(im,a):return int.from_bytes(rd(im,a,4),'little')
def label(page,usage):
    if page>=0xff00:return 'opaque-vendor'
    return {(1,2):'mouse',(1,1):'pointer',(1,6):'keyboard',(1,0x80):'system controls',
            (1,0x30):'X',(1,0x31):'Y',(1,0x38):'vertical wheel',(0xc,1):'consumer controls',
            (0xc,0x238):'horizontal pan'}.get((page,usage),None)
def page_label(page):
    return {1:'generic desktop',7:'keyboard/keypad',8:'LED',9:'button',0xc:'consumer'}.get(page,'opaque-vendor' if page>=0xff00 else 'unresolved-standard-page')
def parse(blob):
    # USB-IF HID 1.11 short items. Only the declared field shape is interpreted.
    i=0;g={};stack=[];local={};coll=[];out=[];offsets=collections.defaultdict(int)
    while i<len(blob):
        prefix=blob[i];i+=1
        assert prefix!=0xfe, 'long item outside known scope'
        size=(0,1,2,4)[prefix&3]
        assert i+size<=len(blob)
        b=blob[i:i+size];i+=size
        typ=(prefix>>2)&3;tag=prefix>>4
        x=int.from_bytes(b,'little');signed=int.from_bytes(b,'little',signed=True)
        if typ==1: # globals
            if tag==0:g['page']=x
            elif tag==1:g['min']=signed
            elif tag==2:g['max']=signed if g.get('min',0)<0 else x
            elif tag==7:g['size']=x
            elif tag==8:g['id']=x
            elif tag==9:g['count']=x
            elif tag==10:stack.append(dict(g))
            elif tag==11:g=stack.pop()
        elif typ==2: # locals
            if tag==0:local.setdefault('usage',[]).append(x)
            elif tag in (1,2):local['umin' if tag==1 else 'umax']=x
        elif typ==0:
            if tag==10:coll.append((g.get('page',0),tuple(local.get('usage',[])),x))
            elif tag==12:assert coll;coll.pop()
            elif tag in (8,9,11):
                kind={8:'input',9:'output',11:'feature'}[tag]
                key=(kind,g.get('id',0));page=g['page'];n=g['size']*g['count'];assert n>0
                app=next((c for c in coll if c[2]==1),(0,(),1))
                row=dict(kind=kind,report_id=key[1],payload_bit_offset=offsets[key],
                         size_bits=g['size'],count=g['count'])
                if page>=0xff00 or app[0]>=0xff00:
                    # Public report envelope only: no vendor usages, payload content, or semantics.
                    row.update(page='opaque-vendor',interpretation='opaque')
                else:
                    uses=local.get('usage',[])
                    row.update(page=page_label(page),usage_labels=[label(page,u) or ('undefined' if u==0 else 'standard usage '+hex(u))for u in uses],
                               usage_range=([local['umin'],local['umax']] if 'umin'in local and'umax'in local else None),
                               application=(label(app[0],app[1][0]) if app[1] else None),
                               constant=bool(x&1),variable=bool(x&2),relative=bool(x&4),
                               logical_min=g.get('min'),logical_max=g.get('max'))
                out.append(row);offsets[key]+=n
            local={}
    assert not coll and not stack
    reports=[]
    for (kind,rid),n in sorted(offsets.items()):
        assert n%8==0
        reports.append(dict(kind=kind,report_id=rid,payload_bits=n,usb_report_bytes=n//8+(1 if rid else 0)))
    return dict(fields=out,reports=reports)
def class_row(im,name,c,rep,n):
    hid=u32(im,c+0x10);cfg=u32(im,hid+4)
    # Known class descriptor selector verified by bounded existing ordinary span.
    common=u32(im,c+8)
    assert u32(im,common+0x30)==0x0e0824b7
    tables=[]
    for speed in [0,1]:
        tbl=u32(im,cfg+0x14+4*speed)
        itf,hidd,ep,terminator,end=[u32(im,tbl+4*i)for i in range(5)]
        a,b,d=rd(im,itf,9),rd(im,hidd,9),rd(im,ep,7)
        assert a[:2]==bytes([9,4]) and a[4]==1 and a[5]==3
        assert b[:2]==bytes([9,0x21]) and b[6]==0x22
        assert d[:2]==bytes([7,5]) and d[2]&0x80 and d[3]&3==3
        assert rd(im,terminator,1)==b'\x00' and end==0
        tables.append(dict(speed_selector=speed,list_address=hex(tbl),interface_template=hex(itf),
                           template_interface=a[2],class_code=a[5],subclass=a[6],protocol=a[7],
                           hid_template_report_length=int.from_bytes(b[7:9],'little'),
                           endpoint_template_address=hex(ep),template_address_value=hex(d[2]),
                           max_packet=int.from_bytes(d[4:6],'little')&2047,interval=d[6]))
    assert tables[0]['endpoint_template_address']!=tables[1]['endpoint_template_address']
    return dict(name=name,class_object=hex(c),hid_config=hex(cfg),
                report_descriptor_address=hex(rep),known_registration_descriptor_length=n,
                report_descriptor_sha256=hashlib.sha256(rd(im,rep,n)).hexdigest(),
                static_tables=tables,report_layout=parse(rd(im,rep,n)))
def main():
    p=IMAGES['mouse'].path;w=ROOT/'research/W134-LAB/W134-OFFLINE.hex'
    assert sha(p)==IMAGES['mouse'].sha256 and sha(w)==EXPECTED_W134
    stock,new=Image(p),Image(w)
    assert [u32(stock,0x230094e8+i*0x18+4)for i in range(3)]==[r[1]for r in CLASSES]
    assert [u32(stock,0x23009530+i*0x18+4)for i in range(3)]==[r[1]for r in CLASSES]
    assert [u32(new,0x230094e8+i*0x18+4)for i in range(3)]==[r[1]for r in CLASSES]
    assert [u32(new,0x23009530+i*0x18+4)for i in range(3)]==[r[1]for r in CLASSES]
    a=[class_row(stock,*r)for r in CLASSES]
    b=[class_row(new,*r)for r in CLASSES]
    assert a==b
    m=a[0]['report_layout'];f=m['fields']
    assert m['reports']==[dict(kind='input',report_id=0,payload_bits=64,usb_report_bytes=8)]
    assert [(r['payload_bit_offset'],r['size_bits'],r['count'])for r in f]==[(0,1,5),(5,1,3),(8,8,1),(16,16,2),(48,8,1),(56,8,1)]
    assert (f[2]['logical_min'],f[2]['logical_max'])==(-127,127) and f[2]['usage_labels']==['vertical wheel']
    assert (f[3]['logical_min'],f[3]['logical_max'])==(-32768,32767) and f[3]['usage_labels']==['X','Y']
    assert f[4]['usage_labels']==['horizontal pan'] and f[5]['usage_labels']==['undefined']
    assert a[2]['report_layout']['reports']==[dict(kind='feature',report_id=0,payload_bits=512,usb_report_bytes=64)]
    rows=json.loads((HERE/'catalog.json').read_text('utf-8-sig'))
    spans=[];covered=set()
    for r in rows:
        addr=int(r['address'],16);n=r['verified_span_bytes']
        if n is not None:
            assert rd(stock,addr,n)==rd(new,addr,n),r
            covered.update(range(flash(addr),flash(addr)+n))
            spans.append(dict(address=r['address'],size=n,sha256=hashlib.sha256(rd(stock,addr,n)).hexdigest()))
    d=json.loads((ROOT/'research/W140-LAB/native-differential.json').read_text('utf-8-sig'))
    assert d['images_sha256']['stock']==IMAGES['mouse'].sha256 and d['images_sha256']['W134']==EXPECTED_W134
    assert len(d['unique_command_pairs'])==29 and d['each_image_cases']==192 and d['responses_and_profile_ram_and_save_count_equal']
    metrics=dict(catalogued_entry_points=len(rows),explicit_bounded_code_spans_equal=len(spans),
                 distinct_source_bytes_in_those_spans=len(covered),entry_points_without_bounded_bytes_verified=sum(r['verified_span_bytes']is None for r in rows),
                 scoped_descriptor_classes=len(a),scoped_speed_template_arrays=sum(len(x['static_tables'])for x in a),
                 public_descriptor_lengths=[x['known_registration_descriptor_length']for x in a],
                 prior_w140_supported_setting_families=14,prior_w140_saved_transaction_cases=d['each_image_cases'],
                 prior_w140_operation_variants=len(d['unique_command_pairs']),physical_device_access=False,
                 whole_firmware_function_denominator=None,whole_firmware_coverage_percentage=None)
    print(json.dumps(dict(stock_sha256=sha(p),W134_sha256=sha(w),class_maps=a,
          bounded_code_span_hashes=spans,metrics=metrics,
          vendor_contents='opaque/excluded; only standard HID descriptor envelopes',
          checks_new='fixed descriptor tables, public report item parsing, bounded code bytes; existing native replay counts are cited not rerun'),ensure_ascii=True,indent=2))
if __name__=='__main__':main()
