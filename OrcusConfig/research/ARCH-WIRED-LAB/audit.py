"""Offline stock/W134 ordinary HID descriptor audit. No I/O to USB, no firmware outputs."""
from pathlib import Path
import argparse, hashlib, json, sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'bin/source'))
from ORCUS.target import IMAGES
from superlamzu.hexfile import Image
COPIES = ((0x0e08a570,0x23001c58,0x4d88),(0x0e08f2f8,0x230069e0,0x2b98))
RAW = bytes.fromhex('07058103080001')
SELECTOR = bytes.fromhex('03695b68d3e90503012908bf18467047')
def src(a):
    return next((s+a-d for s,d,n in COPIES if d<=a<d+n),a)
def audit(p, expected):
    digest=hashlib.sha256(p.read_bytes()).hexdigest()
    assert digest==expected
    im=Image(p)
    def get(a,n):
        b=im.get(src(a),n); assert len(b)==n; return b
    def u32(a): return int.from_bytes(get(a,4),'little')
    c=0x23006ff4
    assert u32(0x230094e8+4)==u32(0x23009530+4)==c
    assert u32(c+8)==0x23007030 and u32(0x23007030+0x30)==0x0e0824b7
    assert get(0x0e0824b6,16)==SELECTOR
    hid=u32(c+0x10); cfg=u32(hid+4)
    assert (hid,cfg)==(0x0e088e98,0x0e08993c)
    rows=[]
    for speed in (0,1):
        tbl=u32(cfg+0x14+4*speed)
        itf,hidd,ep,_,end=(u32(tbl+4*i) for i in range(5))
        assert get(itf,9)==bytes.fromhex('090400000103010200')
        assert get(hidd,2)==b'\x09\x21' and end==0 and get(ep,7)==RAW
        rows.append(dict(speed_selector=speed,descriptor_table=hex(tbl),endpoint_object=hex(ep),endpoint_descriptor=get(ep,7).hex()))
    assert rows[0]['endpoint_object']!=rows[1]['endpoint_object']
    return dict(sha256=digest,rows=rows)
def eligibility(r):
    # A static artifact/fixture cannot attest to an active host connection.
    if r.get('vidpid')!='37B0:0042': return 'not-wired-mouse'
    epoch=r.get('capture_epoch')
    if not isinstance(epoch,str) or not epoch.strip() or r.get('connection_epoch')!=epoch: return 'unpaired-connection'
    if r.get('speed_source')!='negotiated-active-link': return 'speed-unverified'
    if r.get('speed')!='high': return 'not-high-speed'
    if r.get('descriptor_source')!='active-mouse-interrupt-in': return 'pipe-unverified'
    if r.get('endpoint_descriptor')!=RAW.hex(): return 'pipe-does-not-match'
    return 'eligible-to-compare-only'
def tests():
    good=dict(vidpid='37B0:0042',capture_epoch='A',connection_epoch='A',speed_source='negotiated-active-link',speed='high',descriptor_source='active-mouse-interrupt-in',endpoint_descriptor=RAW.hex())
    cases=[({},'eligible-to-compare-only'),({'vidpid':'37B0:0036'},'not-wired-mouse'),({'connection_epoch':'B'},'unpaired-connection'),({'capture_epoch':None,'connection_epoch':None},'unpaired-connection'),({'capture_epoch':' ','connection_epoch':' '},'unpaired-connection'),({'speed_source':'port-capability'},'speed-unverified'),({'speed_source':'8000-profile'},'speed-unverified'),({'speed':'full'},'not-high-speed'),({'speed':'unknown'},'not-high-speed'),({'descriptor_source':'stock-binary'},'pipe-unverified'),({'endpoint_descriptor':'07058103400001'},'pipe-does-not-match')]
    for diff, why in cases: assert eligibility(dict(good,**diff))==why
    return len(cases)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--classify-json',type=Path,help='Optional existing host evidence summary; no live query. Fields documented in REPORT.md.')
    args=ap.parse_args()
    out=dict(stock=audit(IMAGES['mouse'].path,IMAGES['mouse'].sha256),W134=audit(ROOT/'research/W134-LAB/W134-OFFLINE.hex','345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620'),classification_cases=tests(),bus_period_us_if_bInterval_1={'FS':1000,'HS':125},live_device=False)
    if args.classify_json: out['provided_summary']=eligibility(json.loads(args.classify_json.read_text('utf-8-sig')))
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
