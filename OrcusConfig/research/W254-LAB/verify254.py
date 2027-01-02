"""Check release files and summarize the recorded A/B runs, without opening HID."""
import hashlib
import json
from pathlib import Path
from statistics import median

LAB = Path(__file__).resolve().parent
ROOT = LAB.parent.parent
PACKAGE = ROOT / "release/W254-MOUSE-1.10-CUSTOM-UPDATER"
DRIVER = ROOT / "h20-driver"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_files():
    firmware = sha(LAB / "W254.hex")
    manifest = read(PACKAGE / "manifest.json")
    assert not manifest["automatic_flash"] and list(manifest["packages"]) == ["mouse"]
    mouse = manifest["packages"]["mouse"]
    assert mouse["factory_mode"] == "0" and not mouse["automatic_flash"]
    assert len(mouse["payloads"]) == 1 and mouse["payloads"][0]["plaintext_sha256"] == firmware
    assert manifest["sources"][0]["stock_layout_equal"]
    assert sha(PACKAGE / "Firmware/mouse-W254-EDGE-LAB.hex") == firmware
    assert sha(PACKAGE / mouse["file"]) == mouse["sha256"]
    for line in (PACKAGE / "SHA256SUMS.txt").read_text(encoding="utf-8-sig").splitlines():
        digest,name = line.split("  ",1)
        assert sha(PACKAGE / name) == digest, name
    for test in ("test254", "wireless254"):
        assert read(LAB / (test+".json"))["sha256"] == firmware
    driver = sha(DRIVER / "OrcusH20Config-W254.exe")
    assert driver == sha(DRIVER / "OrcusH20Config.exe")
    return dict(firmware=firmware, driver=driver, updater=mouse["sha256"])


def summarize(rows):
    def totals(group):
        return {k:sum(r[k] for r in group) for k in
                ("warm_samples","warm_empty","warm_multi","samples","empty","multi")}
    return dict(all=totals(rows), wired=totals([r for r in rows if not r["radio"]]),
                wireless=totals([r for r in rows if r["radio"]]),
                last_slip=max(r["last_slip"] or 0 for r in rows),
                worst_sd=max(r["age_sd"] for r in rows),
                median_age=round(median(r["age_median"] for r in rows),2))


def main():
    results={}
    for suite in ("stress24","stress40","nominal","fixed","independent","transient","abrupt","mixed","long"):
        rows=read(LAB/(suite+".json"))
        if suite!="long":
            baseline=LAB/("baseline_"+suite+".json") if suite in ("abrupt","mixed") else LAB.parent/"W253-LAB"/(suite+".json")
            rows+=read(baseline)
        old,new=([r for r in rows if r["version"]==v] for v in (253,254))
        assert old and new
        for a,b in zip(old,new,strict=True):
            for field in ("radio","step","step_after","seed","gain","base","delay","drop","threshold","extra","latch","references","samples"):
                assert a[field]==b[field],(suite,field)
            assert a.get("stale",16)==b["stale"]
            for prefix,condition in (("warm_",True),("",False)):
                slips=[x for k,x in b["slips"] if (k<400)==condition]
                assert slips.count(0)==b[prefix+"empty"]
                assert sum(x>1 for x in slips)==b[prefix+"multi"]
        results[suite]={"W253":summarize(old),"W254":summarize(new)}
        if suite in ("stress24","stress40","nominal","independent","long"):
            assert all(r["empty"]==r["multi"]==0 for r in new)
        print(suite,results[suite]["W254"]["all"])
    (LAB/"summary.json").write_text(json.dumps(dict(sha256=verify_files(),results=results),indent=2))


if __name__=="__main__":
    main()
