"""Read-only release identity and rollback-set audit. Never opens a device or an updater."""
import argparse, hashlib, json, re, stat, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
W4, W5, W6, R9 = "W204-R38-EXPERIMENTAL", "W205-R38-EXPERIMENTAL", "W206-R38-EXPERIMENTAL", "R39-CRCOK-RECEIVER-EXPERIMENTAL"
PINS = {W4:"d916e86c0777a13f67b6e7c005f234d12014f3af3571a8d4c53b83e53e776719", W5:"d21e11c43c772bc034dd3486bc593cfe03a9fe9eac06c4188a92da4dab36b775", W6:"b612b596fc8b6a7f49b3a50b986065153e536ad4724750e03450965b684014d6", R9:"67dff184dd9254c61b7851db232287a092f6e1b00757757d87bdbed4ec21ce56"}
OEM = {"LAMZU ORCUS H20 8K Mouse 00.00.01.09 Fac 37B0 0042 1 20261018_15_45_21.exe":"bb2116c25eef415b22a2e9c5104b26c71b52c637d8933ae74a3f81c4a525059c","LAMZU Crystal 8K Receiver 00.00.01.09 Fac 37B0 0036 2 20261018_15_45_21.exe":"7df3f49778a5bc0a0290b6686222636931570a3a5c85e0bfd246d40ff10f8a93"}
R38 = {"CRYSTAL-8K-R38-RECEIVER-ONLY.exe":"a1e228b7c298d9ac955e2cb9f228d54ed67cf10c02bbf6364ad9ee8db28ae2cc","R38-CPURAD.hex":"690af5fe7b4812fe3aa968928e4fabe2682634888c2d5b73ae7699927cbc5f01"}

def require(ok, msg):
    if not ok: raise ValueError(msg)

def safe_child(path):
    s = path.lstat()
    require(not path.is_symlink() and not (getattr(s,"st_file_attributes",0) & stat.FILE_ATTRIBUTE_REPARSE_POINT), f"indirect path: {path.name}")
    return s

def digest(p):
    require(stat.S_ISREG(safe_child(p).st_mode), f"not regular: {p.name}")
    with p.open("rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()

def parse(s):
    out = {}; names = set()
    for line in s.splitlines():
        m = re.fullmatch(r"([a-f0-9]{64})  ([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*)", line)
        require(m, "invalid checksum entry")
        h,k = m.groups()
        require(all(x not in (".","..") and not x.endswith(".") for x in k.split("/")), "relative/aliased name")
        require(k.casefold() not in names, "duplicate name"); names.add(k.casefold()); out[k] = h
    require(bool(out), "empty index")
    return out

def object_unique(pairs):
    result={}
    for k,v in pairs:
        require(k not in result,"duplicate JSON key"); result[k]=v
    return result

def inspect_folder(p, pin):
    safe_child(p)
    idx=p/"SHA256SUMS.txt"
    require(digest(idx)==pin,"checksum file changed: "+p.name)
    entries=parse(idx.read_text(encoding="utf-8"))
    actual={}
    def walk(d):
        for q in d.iterdir():
            s=safe_child(q)
            if stat.S_ISDIR(s.st_mode): walk(q)
            elif q!=idx: actual[q.relative_to(p).as_posix()] = digest(q)
    walk(p)
    require(set(actual)==set(entries),f"{p.name}: missing={sorted(entries.keys()-actual.keys())}, extra={sorted(actual.keys()-entries.keys())}")
    for k in sorted(entries): require(actual[k]==entries[k],f"{p.name}/{k}: hash mismatch")
    manifest=json.loads((p/"manifest.json").read_text(encoding="utf-8"),object_pairs_hook=object_unique)
    require(manifest["sha256"]=={k:v for k,v in entries.items() if k!="manifest.json"},p.name+": manifest/checksum mismatch")
    return len(entries)+1

def check(root):
    releases=root/"release"; safe_child(releases)
    total={k:inspect_folder(releases/k,h) for k,h in PINS.items()}
    for k,h in OEM.items():
        folder=root/"bin"/"stock";safe_child(root/"bin");safe_child(folder)
        require(digest(folder/k)==h,"original package mismatch: "+k)
    base=releases/"W166-R38-EXPERIMENTAL"; safe_child(base); safe_child(base/"Receiver")
    for k,h in R38.items():
        require(digest(base/"Receiver"/k)==digest(releases/R9/"Recovery"/k)==h,"R38 rollback source mismatch: "+k)
    for path in [releases/W5/"Recovery",releases/W6/"Recovery"]:
        for fn in ["ORCUS-H20-W204-MOUSE-ONLY.exe","W204-CPURAD.hex"]:
            require(digest(path/fn)==digest(releases/W4/"Mouse"/fn),"W204 rollback mismatch")
    refs=[(W5,"README.md","ORCUS-H20-W202-MOUSE-ONLY.exe"),(W6,"README.md","ORCUS-H20-W202-MOUSE-ONLY.exe"),(W6,"Recovery/README.md","ORCUS-H20-W205-MOUSE-ONLY.exe")]
    missing=[f"{d}/{doc}: Recovery/{fn} is absent" for d,doc,fn in refs if not (releases/d/"Recovery"/fn).is_file()]
    return {"byte_integrity":"PASS","files_including_checksum_lists":total,"documented_local_recovery":"INCOMPLETE" if missing else "PRESENT","missing_local_references":missing,"checked_external_locations":{"W202":W4+"/Recovery/ORCUS-H20-W202-MOUSE-ONLY.exe","W204":W6+"/Recovery/ORCUS-H20-W204-MOUSE-ONLY.exe","W205":W5+"/Mouse/ORCUS-H20-W205-MOUSE-ONLY.exe","R38":R9+"/Recovery/CRYSTAL-8K-R38-RECEIVER-ONLY.exe","original_mouse_and_receiver":"bin/stock (see README)"},"hardware_validated_by_this_verifier":False}

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--strict-local-recovery",action="store_true",help="exit 2 for a documented but missing local fallback (known for these historical packages)")
    args=parser.parse_args()
    try: result=check(ROOT)
    except (OSError,ValueError,KeyError) as exc: print("FAIL:",exc,file=sys.stderr); return 1
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 2 if args.strict_local_recovery and result["missing_local_references"] else 0
if __name__=="__main__": raise SystemExit(main())
