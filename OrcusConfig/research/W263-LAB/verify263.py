"""Cross-check the offline evidence, current driver and mouse-only release."""
from pathlib import Path
from statistics import mean
import hashlib
import json
import tempfile

import build263 as B

LAB = B.LAB
ROOT = LAB.parent.parent
DRIVER = ROOT / "h20-driver"
PACKAGE = ROOT / "release/W263-MOUSE-1.10-CUSTOM-UPDATER"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def results(name):
    return json.loads((LAB / (name+".json")).read_text(encoding="utf8"))


def verify():
    firmware=sha(LAB/"W263.hex")
    driver=sha(DRIVER/"OrcusH20Config-W263.exe")
    assert driver==sha(DRIVER/"OrcusH20Config.exe")
    assert driver==sha(ROOT/"release/H20-DRIVER-ENDGAME-UI/OrcusH20Config.exe")
    assert sha(DRIVER/"OrcusH20Config-W262.exe")==sha(DRIVER/"OrcusH20Config-Previous-W262.exe")
    with tempfile.TemporaryDirectory() as tmp:
        for ver in [*range(253,261),262,263]:
            rebuilt=Path(tmp)/f"W{ver}.hex"
            B.firmware87.build(extended=ver)[0].write(rebuilt)
            assert sha(rebuilt)==sha(LAB.parent/f"W{ver}-LAB"/rebuilt.name),ver
    manifest=json.loads((PACKAGE/"manifest.json").read_text(encoding="utf8"))
    assert not manifest["automatic_flash"] and list(manifest["packages"])==["mouse"]
    mouse=manifest["packages"]["mouse"]
    assert mouse["factory_mode"]=="0" and not mouse["automatic_flash"]
    assert len(mouse["payloads"])==1 and mouse["payloads"][0]["plaintext_sha256"]==firmware
    assert manifest["sources"][0]["stock_layout_equal"]
    assert firmware==sha(PACKAGE/"Firmware/mouse-W263-EDGE-LAB.hex")
    assert sha(PACKAGE/mouse["file"])==mouse["sha256"]
    for line in (PACKAGE/"SHA256SUMS.txt").read_text(encoding="utf-8-sig").splitlines():
        digest,name=line.split("  ",1)
        assert sha(PACKAGE/name)==digest,name
    assert firmware==results("test263")["sha256"]==results("wireless263")["sha256"]
    timing=results("timing")
    assert {(r["radio"],r["profile"]) for r in timing}=={
        (rf,p) for rf in (0,1) for p in ("normal","late_motion","contention")}
    assert all(r["submitted"]==r["reads"]==512 and r["votes"] for r in timing)
    assert all(r["max_instructions_to_publish"]*3<r["nominal_cpu_cycles"] for r in results("budget263"))
    summary=dict(firmware=firmware,driver=driver,updater=mouse["sha256"],schema="0x024b",
                 hardware_validated=False,stub_submissions=sum(r["submitted"] for r in timing),model={})
    for name in "baseline independent stress24 stress40 nominal long abrupt transient mixed holdout fixed".split():
        rows=results(name)
        assert all(r["version"]==(262 if name=="baseline" else 263) for r in rows)
        summary["model"][name]={
            "cases":len(rows),
            "mean_of_median_age_us":round(mean(r["age_median"] for r in rows),4),
            "mean_of_sd_us":round(mean(r["age_sd"] for r in rows),4),
            **{k:sum(r[k] for r in rows) for k in
               ("warm_samples","warm_empty","warm_multi","samples","empty","multi")}}
    for old,new in zip(results("baseline"),results("independent"),strict=True):
        assert all(old[k]==new[k] for k in
                   ("radio","step","delay","seed","threshold","base","gain","drop","samples","references"))
    (LAB/"summary.json").write_text(json.dumps(summary,indent=2))
    print("PASS image, driver, updater, timing and model consistency")


if __name__=="__main__":
    verify()
