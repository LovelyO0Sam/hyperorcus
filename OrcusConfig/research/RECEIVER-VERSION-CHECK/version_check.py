"""Read-only ordinary build-record and local file integrity census."""
from pathlib import Path
import json
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[2]
def digest(p):
    with p.open("rb") as f:
        h=sha256()
        for data in iter(lambda:f.read(1024*1024),b""):
            h.update(data)
    return h.hexdigest()
def load(rel):
    return json.loads((ROOT/rel).read_text(encoding="utf-8-sig"))
def release(folder,receiver_filename):
    rel=ROOT/"release"/folder
    m=load(rel.relative_to(ROOT)/"manifest.json")
    p=rel/receiver_filename
    pkg=digest(p)
    assert pkg==m["files"][p.name]
    return dict(folder=folder,receiver_package_sha256=pkg,recorded_clear_cpurad_sha256=m["artifacts"]["receiver_cpurad"]["sha256"],package_matches_record=True)
def anchor(file, phrase, meaning):
    p=ROOT/file
    rows=p.read_text(encoding="utf-8-sig").splitlines()
    found=[i+1 for i,row in enumerate(rows) if phrase in row]
    assert found,(file,meaning)
    return dict(file=file,lines=found,meaning=meaning)
def main():
    versions=[
        release("W17-R15-RADIO-LAB","CRYSTAL-8K-R15-RECEIVER-ONLY.exe"),
        release("W34-R27-PHASE-LAB","CRYSTAL-8K-R27-RECEIVER-ONLY.exe"),
        release("W74-R27-DIAGNOSTIC","CRYSTAL-8K-R27-RECEIVER-ONLY.exe"),
        release("W75-R27-DIAGNOSTIC","CRYSTAL-8K-R27-RECEIVER-ONLY.exe"),
        release("W88-R38-DIAGNOSTIC","CRYSTAL-8K-R38-RECEIVER-ONLY.exe"),
    ]
    assert len({v["recorded_clear_cpurad_sha256"] for v in versions[1:4]})==1
    assert versions[2]["receiver_package_sha256"]==versions[3]["receiver_package_sha256"]
    m15=load("release/W17-R15-RADIO-LAB/manifest.json")
    m38=load("release/W88-R38-DIAGNOSTIC/manifest.json")
    v38=load("release/W88-R38-DIAGNOSTIC/verification.json")
    assert digest(ROOT/"release/W88-R38-DIAGNOSTIC/verification.json")==m38["files"]["verification.json"]
    lab38=load("research/W88-R38-LEASE-LAB/usb38.json")
    assert v38["usb38"]==lab38
    assert m38["hardware_tested"] is False
    g27=load("release/W34-R27-PHASE-LAB/offline.json")["usb_head_guard"]
    evidence=[
        anchor("phase_queue_w12.py","ldrb r3,[r5]","R11 full queue refuses input before copy"),
        anchor("phase_queue_w12.py","ok=0<n<25 and count<25","R11 ordinary full-case expectation"),
        anchor("phase_rapid_w17.py","start=0x23001bfe","R15 changes copy/publish after the full-queue test"),
        anchor("phase_rapid_w17.py","len(before)==len(after)==5400","R15 recorded queue equivalence check"),
        anchor("research/W34-R27/pair.py","e71f0c96b97bb56dec048f649628bf3a8cee3b5eb1a9ca984d653f1f607c96a7","R27 source pins R15 clear hash"),
        anchor("research/W34-R27/pair.py","'movs r2,#8','b.w #0x230018bc'","ordinary relative reports still forward an 8-byte report"),
        anchor("research/W34-R27/pair.py","USB_HEAD=0x23001a0c","ordinary busy/peek sequencing patch"),
        anchor("research/W75-R27-WIRELESS-AUDIT/audit.py","rel=ROOT/'release/W74-R27-DIAGNOSTIC'","R28/R29 baseline loader refers to W74 R27 release"),
        anchor("research/R28-LOCAL-PHASE-LAB/r28_v2.py","old=load()['receiver_cpurad']","R28 uses recorded R27 baseline"),
        anchor("research/W76-R29-WIRELESS-PLL-LAB/receiver29.py","r27,r,layout=r28.build_r28()","R29 uses that source build"),
        anchor("research/R30-USB-SERVICE-PHASE-LAB/receiver30.py","_,r,layout=build29()","R30 ordinary source lineage"),
        anchor("research/W88-R38-LEASE-LAB/receiver37.py","old,base,_=build30()","R38 uses R29 underlying source with explicit edits"),
        anchor("research/W88-R38-LEASE-LAB/release88.py","from receiver37 import build37 as build_receiver","R38 release source aliases its receiver builder"),
        anchor("research/W88-R38-LEASE-LAB/release88.py","parsed.mem==(im.mem if im is not None else stock.mem)","recorded packaging source reparses HEX and compares memory"),
        anchor("research/W88-R38-LEASE-LAB/release88.py","digest(packages[name])==report[role]['sha256']","recorded package hash binding check"),
        anchor("research/W83-R33-EPOCH-LAB/regression33.py","usb_setup(c,n,i,busy)","later known direct tests seed ring before normal worker"),
        anchor("research/W88-R38-LEASE-LAB/usb38.py","out=direct(baseline,new)","R38 invokes existing ordinary direct tests"),
    ]
    # Find only existing clear HEX files in the specifically relevant local
    # build and release folders; no package extraction or decryption.
    dirs=("research/W88-R38-LEASE-LAB","research/R38-SOF-LEASE-LAB",
          "release/W88-R38-DIAGNOSTIC","release/W88-R38-RECOVERY",
          "research/W87-R37-DOT-REVIEWED","bin/source/build/orcus/super")
    expected=versions[-1]["recorded_clear_cpurad_sha256"]
    examined=[]
    for folder in dirs:
        d=ROOT/folder
        for p in sorted(d.glob("*.hex")):
            if p.stat().st_size>12*1024*1024:
                continue
            examined.append(dict(path=str(p.relative_to(ROOT)),sha256=digest(p)))
        # One level of ordinary local build outputs, excluding any vendor/ref tree.
        if folder=="research/W88-R38-LEASE-LAB":
            for p in sorted(d.glob("*/*.hex")):
                if p.stat().st_size<=12*1024*1024:
                    examined.append(dict(path=str(p.relative_to(ROOT)),sha256=digest(p)))
    matches=[x["path"] for x in examined if x["sha256"]==expected]
    preview=next((x for x in examined if x["path"].endswith("CRYSTAL_8K_CPURAD_PREVIEW_0.0.1.9.hex")),None)
    out=dict(model_only=True,physical_tested=False,package_integrity_not_source_authenticity=True,
        releases=versions,r15_recorded_queue_cases=m15["queue_cases"],r15_recorded_pipeline_cases=m15["pipeline_cases"],
        r27_head_guard_record=g27,r38_ordinary_test_record_matches_release=lab38,
        source_anchors=evidence,clear_hex_search_count=len(examined),plain_preview=preview,matching_r38_plain_hex_paths=matches,
        r38_full_source_message_drop_directly_replayed=False,r38_ordinary_version_status="strong_recorded_source_lineage; exact plain artifact behavior not directly confirmed")
    print(json.dumps(out,indent=2))
if __name__=="__main__":main()
