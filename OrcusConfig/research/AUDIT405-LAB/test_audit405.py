"""AUDIT405 sampling-parse/AutoRecovery consistency.

Static checks tying driver display math to firmware
counter layout (AUDIT365 delivery model):
- DeadlineSkips: u16 delta at word bits 16..31
- BarrierDelta: saturating-byte delta at bits 8..15
- EndError: phase error wrapped to [-62,62] mod 125
- DeliverySummary guards: mode3, config word stable,
  0<seconds<7, reads/decode/calls/wrap/reset bounds
- AutoRecovery constants: BackoffMs length ==
  MaxAttempts, strictly increasing; debounce <
  drift cooldown < max postpone
- DesiredConfig.Capture excludes schema 0x234 and
  validates profile 1..5 / adaptive-requires-gate
Driver exe not compiled locally (no csc).
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
page = (LAB / 'h20-driver/SensorLockPage.cs').read_text(
    encoding='utf-8-sig')
auto = (LAB / 'h20-driver/AutoRecovery.cs').read_text(
    encoding='utf-8-sig')


def need(needle, text=page):
    assert needle in text, needle


need('return ((last>>16)-(first>>16))&65535;')
need('return ((last>>8)-(first>>8))&255;')
need('return (measured-target+187)%125-62;')
print('PASS sampling delta math matches counter layout')

need('(first[0]&255)!=3 || (last[0]&255)!=3')
need('(first[10]>>8)!=(last[10]>>8)')
need('seconds>0 && seconds<7')
need('reads==0 || reads>60000 || decode>reads+2 || '
     'calls>decode+9')
need('wrap>reads+1 || reset>60000')
print('PASS DeliverySummary guards present')

consts = dict(re.findall(
    r'public const int (\w+) = (\d+);', auto))
consts = {k: int(v) for k, v in consts.items()}
backoff = [int(x) for x in re.search(
    r'BackoffMs = new int\[\] \{ ([0-9, ]+) \}', auto
).group(1).split(',')]
assert len(backoff) == consts['MaxAttempts']
assert backoff == sorted(backoff) and len(set(backoff)) == \
    len(backoff)
assert consts['DebounceMs'] < consts['DriftCooldownMs'] < \
    consts['MaxPostponeMs']
print(f"PASS AutoRecovery constants consistent "
      f"(attempts {consts['MaxAttempts']}, backoff {backoff})")

need('cfg.Schema == 0x234) return null;', auto)
need('Profile < 1 || Profile > 5', auto)
need('Adaptive && !Gate', auto)
print('PASS DesiredConfig capture/validate guards')
