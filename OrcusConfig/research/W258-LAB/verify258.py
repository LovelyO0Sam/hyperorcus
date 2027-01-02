"""Check release files and summarize the recorded A/B runs, without opening HID."""
import hashlib
import json
from pathlib import Path
from statistics import median, mean

LAB = Path(__file__).resolve().parent
ROOT = LAB.parent.parent
PACKAGE = ROOT / "release/W258-MOUSE-1.10-CUSTOM-UPDATER"
DRIVER = ROOT / "h20-driver"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_files():
    firmware = sha(LAB / "W258.hex")
    manifest = read(PACKAGE / "manifest.json")
    assert not manifest["automatic_flash"] and list(manifest["packages"]) == ["mouse"]
    mouse = manifest["packages"]["mouse"]
    assert mouse["factory_mode"] == "0" and not mouse["automatic_flash"]
    assert len(mouse["payloads"]) == 1 and mouse["payloads"][0]["plaintext_sha256"] == firmware
    assert manifest["sources"][0]["stock_layout_equal"]
    assert sha(PACKAGE / "Firmware/mouse-W258-EDGE-LAB.hex") == firmware
    assert sha(PACKAGE / mouse["file"]) == mouse["sha256"]
    for line in (PACKAGE / "SHA256SUMS.txt").read_text(encoding="utf-8-sig").splitlines():
        digest,name = line.split("  ",1)
        assert sha(PACKAGE / name) == digest, name
    for test in ("test258", "wireless258"):
        assert read(LAB / (test+".json"))["sha256"] == firmware
    driver = sha(DRIVER / "OrcusH20Config-W258.exe")
    assert driver == sha(DRIVER / "OrcusH20Config.exe")
    return dict(firmware=firmware, driver=driver, updater=mouse["sha256"])


def summarize(rows):
    def totals(group):
        return {k:sum(r[k] for r in group) for k in
                ("warm_samples","warm_empty","warm_multi","samples","empty","multi")}
    return dict(first_two=sum(k<=2 for r in rows for k,x in r["slips"]),
                during_freeze=sum(500<=k<500+r["stale"] for r in rows
                                  if r["step_after"] is not None for k,x in r["slips"]),
                all=totals(rows), wired=totals([r for r in rows if not r["radio"]]),
                wireless=totals([r for r in rows if r["radio"]]),
                last_slip=max(r["last_slip"] or 0 for r in rows),
                mean_sd=round(mean(r["age_sd"] for r in rows),2),
                worst_sd=max(r["age_sd"] for r in rows),
                median_age=round(median(r["age_median"] for r in rows),2))


def main():
    results={}
    for suite in ("stress24","stress40","nominal","fixed","independent","transient","abrupt","mixed","long","holdout_no_step","holdout_step","fresh_no_step","fresh_step"):
        name=suite.split('_')[0]+".json"
        rows=read(LAB/name)
        if not suite.startswith("fresh"):
            rows+=read(LAB.parent/"W255-LAB"/name)
        if '_' in suite:
            rows=[r for r in rows if (r["step_after"] is not None)==(not suite.endswith("_no_step"))]
        old,new=([r for r in rows if r["version"]==v] for v in (255,258))
        assert old and new
        if suite=="fixed":
            assert all(a['slips']==b['slips'] for a,b in zip(old,new,strict=True))
        if suite in ("abrupt","transient","mixed","holdout_step","fresh_step"):
            assert all((x["last_slip"] or 0)<800 for x in new)
        if suite in ("stress24","stress40","abrupt","transient","mixed"):
            assert summarize(new)["mean_sd"]<summarize(old)["mean_sd"]
            assert summarize(new)["median_age"]<summarize(old)["median_age"]
        for a,b in zip(old,new,strict=True):
            for field in ("radio","step","step_after","seed","gain","base","delay","drop","threshold","extra","latch","references","samples"):
                assert a[field]==b[field],(suite,field)
            assert a.get("stale",16)==b["stale"]
            for prefix,condition in (("warm_",True),("",False)):
                slips=[x for k,x in b["slips"] if (k<400)==condition]
                assert slips.count(0)==b[prefix+"empty"]
                assert sum(x>1 for x in slips)==b[prefix+"multi"]
        results[suite]={"W255":summarize(old),"W258":summarize(new)}
        if suite in ("stress24","stress40","nominal","independent","long","holdout_no_step","fresh_no_step"):
            assert all(r["empty"]==r["multi"]==0 for r in new)
        print(suite,results[suite]["W258"]["all"])
    rates=read(LAB/"rate258.json")
    assert len(rates)==12
    for rf in (0,1):
        for profile in ("normal","slow_address","contention"):
            for v in (255,258):
                row,=[r for r in rates if (r["radio"],r["version"],r["profile"])==(rf,v,profile)]
                assert row["submitted"]==row["reads"]==256
                if v==258:
                    assert row["periods"]==256
                    assert bool(row["skips"])==(profile=="contention")
                elif profile=="slow_address":
                    assert row["periods"]==1024
    (LAB/"summary.json").write_text(json.dumps(dict(sha256=verify_files(),results=results,rates=rates),indent=2))


if __name__=="__main__":
    main()
