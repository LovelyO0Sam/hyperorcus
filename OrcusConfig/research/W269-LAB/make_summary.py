import hashlib, json
from pathlib import Path
lab = Path('.')
hexsha = hashlib.sha256((lab / 'W269.hex').read_bytes()).hexdigest()
exe = Path('../../h20-driver/OrcusH20Config-W269.exe')
exesha = hashlib.sha256(exe.read_bytes()).hexdigest()
upd = Path('../../release/W269-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W269-EDGE-LAB-MOUSE-ONLY.exe')
updsha = hashlib.sha256(upd.read_bytes()).hexdigest()
summary = {
    'schema': '0x0251', 'version': 269,
    'firmware_sha256': hexsha,
    'configurator_sha256': exesha,
    'updater_sha256': updsha,
    'fixes': [
        'deadline guard never aborts (field: reads 8242 = wraps 8241 = skips 8243, current U 0 -> abort+realignment cascade every cycle = 4 kHz)',
        'ref208 accepts the first wired SOF while the cadence anchor is zero (refs were 0 forever)',
        'diagnostic skip counter kept for telemetry without phase/U resets',
    ],
    'verification': 'test269 full suite PASS (test253 120 motion/192 factory_equal, events 24 rows all 128/128 holes 0 incl. wrap/timeout, kick 15, budget all phases within 20x, model steady-state clean, delivery 256/256 both links, deferred-stall 64/64, spare retained, wireless 524 E1 frames, driver EXE + PowerShell roundtrips)',
    'not_field_verified': 'host-side 8 kHz rate on real hardware, marker validity pct, END/service stability',
}
Path('summary.json').write_text(json.dumps(summary, indent=2))
print(hexsha)
print(exesha)
print(updsha)
