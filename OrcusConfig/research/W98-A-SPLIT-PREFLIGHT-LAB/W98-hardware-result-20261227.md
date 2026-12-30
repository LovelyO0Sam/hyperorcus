# W98 physical run, 2026-12-27 ~20:34 UTC+8
Release EXE SHA256 b3f678dff8b63b0d599778e9021516e083086f69b88943dade0d6b5ac2a28a06
HEX SHA256 ad70b0f08f749d4d1bef6732ec345ad0ab6aa9767d304e6610d1d12f1d405127
24 files hashed; 124 root tests, 20 host tests, 36 dual-capture cases (4 accepted), 2 mismatch/CC0 fault cases, 7 arm boundaries, rollover, ABBA 32 modeled frames/96 reads and full recovery regression passed. Times injected in emulator, not physical calibration.
OEM updater displayed W98 A SPLIT PREFLIGHT WIRED BENCH, PASS, Update Finished, 100%. Wired 37B0:0042 and Crystal 37B0:0036 both enumerated OK. Independent schema98 status clean idle (active=request=queued=fault=snapshot=compare=timebase=status=0).
One authorized bounded ABBA arm. Exit 1, independent readback identical:
active=0 request=0 queued=0 fault=1 snapshot=0 compare=0 timebase=0 status=0
frames=0 mode=1 clean_idle=False
TERMINATED WITH LATCHED FAULT; firmware reports quiescence; no restart.
First recorded abort: stage=A owner=1 completed_previous_transfer=0 expected_transfer_bytes=1. Exact physical cause unverified.
G37/G35 all histogram bins 0. No observed physical sensor frame or optical exposure. First-stage trace is generic in W98, so do not infer the exact failed predicate or claim SPI launch. No new arm or STOP after quiescence. Receiver unchanged.
Next: favor a bounded passive timing observer, without C041/C040 exposure writes, to measure preflight/descriptor timing distribution across representative USB intervals. Do not widen the final launch window, add unverified MMIO, or treat P0.08 motion edges as exposure proof. Investigate expected-transfer snapshot and distinguish post-launch completion/compare/ownership from first guard; exact physical failure unknown.
## Additional native control-flow localization (not physical measurement)
In W98 stage A, expected transfer byte is set to 1 only after both time guards and pending CC0 check. A native start failure clears it, so the observed [1,1,0,1] is consistent with the code reaching accepted start then failing to publish stage B, rather than W97's earlier guard failure. This does not prove actual SPI signal, transfer completion or optical exposure.
localize98.py / localize98-results.json: seven modeled third-capture times, 48/50/52 successful publication; 53..56 rearm_late generates exact [1,1,0,1], with model restoration.
publish98.py / publish98-results.json: CC0 pending after second capture rejects before start with [1,1,0,0]; pending CC0 before publish produces [1,1,0,1] despite third capture 50. Three cases all restore offline. Therefore W98 physical snapshot alone cannot distinguish late rearm from a publication-time epoch fault. Do not grade actual time as >=53, and do not loosen gates or assert exact launch timing. A dedicated passive timing observer should disambiguate timestamp versus period rollover without repeating exposure-control writes.
