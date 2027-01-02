"""Offline logic test for configurator 1.62 auto-recovery.

No Windows csc/dotnet/mono on this machine, so the pure C# state machine
(AutoRecoveryEngine in AutoRecovery.cs) is mirrored here transition for
transition, with its constants parsed out of the C# source so the mirror
cannot silently drift. The same scenarios run against the real compiled
engine via test_autorecovery162.ps1 on Windows.
"""
import pathlib, re, sys

here = pathlib.Path(__file__).resolve().parent
src = (here / 'AutoRecovery.cs').read_text(encoding='utf-8')

def const(name):
    m = re.search(r'const int %s = (\d+);' % name, src)
    assert m, name
    return int(m.group(1))

MAX_ATTEMPTS = const('MaxAttempts')
DEBOUNCE = const('DebounceMs')
COOLDOWN = const('DriftCooldownMs')
MAX_ABORTS = const('MaxAbortsPerIncident')
MAX_POSTPONE = const('MaxPostponeMs')
BACKOFF = [int(x) for x in re.search(
    r'BackoffMs = new int\[\] \{ ([\d, ]+) \}', src).group(1).split(',')]
assert len(BACKOFF) == MAX_ATTEMPTS

# ---- source-level safety assertions -------------------------------------
checks = [
    ('no firmware flashing path', 'updater' not in src.lower().replace(
        'never invokes an updater', '')),
    ('schema equality gate', 'cfg.Schema != desired.Schema' in src),
    ('profile equality gate', 'st2.Profile != desired.Profile' in src),
    ('fault schema refusal', 'desired.FaultAdaptive' in src and
        'Schema >= 0x257 && Schema <= 0x25a' in src),
    ('0x234 excluded from snapshot', 'cfg.Schema == 0x234' in src),
    ('dirty suspends restore', 'if (dirty || loading || !tabs.Enabled)' in src),
    ('drift notify-only default', 'DriftAutoApply = false' in src),
    ('wake broadcast handled', 'PBT_APMRESUMEAUTOMATIC' in src),
    ('device notification registered', 'RegisterDeviceNotificationW' in src),
    ('VID filter on hot-plug', '"VID_37B0"' in src),
    ('log rotation cap', '262144' in src),
    ('capture only from apply', src.count('CaptureDesired(') == 1),
    ('factory reset clears desired', 'ClearDesired("factory reset")' in
        (here / 'OrcusDriver.cs').read_text(encoding='utf-8')),
    ('build includes AutoRecovery.cs', 'AutoRecovery.cs' in
        (here / 'build_driver.py').read_text(encoding='utf-8')),
]
for name, ok in checks:
    assert ok, name
print('source checks:', len(checks), 'ok')

# ---- engine mirror --------------------------------------------------------
class Engine:
    def __init__(self):
        self.enabled = True
        self.drift_auto = False
        self.incidents = self.coalesced = self.ok = self.verified = 0
        self.failed = self.drift_seen = self.drift_notified = 0
        self.giveups = self.refusals = self.aborts = 0
        self.active = self.executing = self.abort_req = False
        self.attempt = self.abort_count = 0
        self.due = self.start = 0
        self.last_apply = self.last_notify = -COOLDOWN
        self.source = ''
    def _start(self, src, now):
        self.active, self.executing, self.abort_req = True, False, False
        self.attempt = self.abort_count = 0
        self.source, self.start, self.due = src, now, now + DEBOUNCE
        self.incidents += 1
    def _close(self):
        self.active = self.executing = self.abort_req = False
        self.source = ''
    def event(self, e, now, has_desired=True):
        if not self.enabled or not has_desired:
            return 'None'
        if e in ('Wake', 'Arrived'):
            if self.executing:
                self.abort_req = True; self.coalesced += 1; return 'None'
            if self.active:
                self.due = now + DEBOUNCE; self.coalesced += 1; return 'None'
            self._start('wake' if e == 'Wake' else 'arrival', now)
            return 'None'
        if e == 'Removed':
            if self.executing:
                self.abort_req = True; return 'None'
            if self.active:
                self._close()
            return 'None'
        self.drift_seen += 1
        if self.active or self.executing:
            return 'None'
        if self.drift_auto and now - self.last_apply >= COOLDOWN:
            self.last_apply = now
            self._start('drift', now)
            return 'None'
        if now - self.last_notify >= COOLDOWN:
            self.last_notify = now; self.drift_notified += 1
            return 'NotifyDrift'
        return 'None'
    def tick(self, now):
        if not self.enabled or not self.active or self.executing or now < self.due:
            return 'None'
        self.executing, self.abort_req = True, False
        return 'StartRestore'
    def postpone(self, now):
        self.executing = False
        if not self.active:
            return False
        if now - self.start > MAX_POSTPONE:
            self._close(); self.giveups += 1; self.failed += 1
            return False
        self.due = now + 5000
        return True
    def outcome(self, o, now):
        self.executing = False
        if not self.active:
            return
        if o in ('Success', 'AlreadyMatches'):
            if o == 'Success': self.ok += 1
            else: self.verified += 1
            self._close(); return
        if o == 'Refused':
            self.refusals += 1; self.failed += 1; self._close(); return
        if o == 'AbortedByRemoval':
            self.aborts += 1; self.abort_count += 1
            if self.abort_count > MAX_ABORTS:
                self.giveups += 1; self.failed += 1; self._close(); return
            self.abort_req = False; self.due = now + DEBOUNCE; return
        self.attempt += 1
        if self.attempt >= MAX_ATTEMPTS:
            self.giveups += 1; self.failed += 1; self._close(); return
        self.due = now + BACKOFF[self.attempt - 1]

def run_to_restore(e, now):
    """Advance clock until StartRestore fires; return fire time."""
    t = now
    while e.tick(t) != 'StartRestore':
        t += 100
        assert t < now + 10_000_000, 'restore never fired'
    return t

# 1. duplicate wake coalesces into one incident / one restore
e = Engine()
for i in range(5):
    e.event('Wake', i * 100)
assert e.incidents == 1 and e.coalesced == 4
t = run_to_restore(e, 400)
assert t >= 400 + DEBOUNCE
e.outcome('Success', t)
assert e.ok == 1 and not e.active

# 2. plug bounce: arrival/removal/arrival -> single restore after quiet
e = Engine()
e.event('Arrived', 0); e.event('Removed', 100)
assert not e.active  # cancelled, no NotFound storm
e.event('Arrived', 200); e.event('Arrived', 300)
assert e.incidents == 2 and e.coalesced == 1
t = run_to_restore(e, 300)
e.outcome('AlreadyMatches', t)
assert e.verified == 1 and e.failed == 0

# 3. device absent: bounded backoff 1/2/4/8/16s then give up, no loop
e = Engine(); e.event('Wake', 0)
now, fires = 0, []
for _ in range(MAX_ATTEMPTS):
    now = run_to_restore(e, now); fires.append(now)
    e.outcome('NotFound', now)
assert not e.active and e.giveups == 1 and e.failed == 1
gaps = [fires[i + 1] - fires[i] for i in range(len(fires) - 1)]
assert all(g >= BACKOFF[i] for i, g in enumerate(gaps)), gaps
assert e.tick(now + 10**7) == 'None'

# 4. schema mismatch: refused once, terminal, no retry
e = Engine(); e.event('Arrived', 0)
t = run_to_restore(e, 0); e.outcome('Refused', t)
assert e.refusals == 1 and not e.active and e.tick(t + 10**6) == 'None'

# 5. disconnect mid-restore: abort, re-arrival completes; bounce cap
e = Engine(); e.event('Arrived', 0)
t = run_to_restore(e, 0)
e.event('Removed', t + 10)
assert e.abort_req
e.outcome('AbortedByRemoval', t + 20)
assert e.active and e.attempt == 0  # abort does not burn attempts
t = run_to_restore(e, t + 20); e.outcome('Success', t)
assert e.ok == 1 and e.aborts == 1
e = Engine(); e.event('Arrived', 0); now = 0
for _ in range(MAX_ABORTS + 1):
    now = run_to_restore(e, now); e.outcome('AbortedByRemoval', now)
assert not e.active and e.giveups == 1  # bounce storm capped

# 6. drift notify-only default: notify once per cooldown, never restore
e = Engine()
assert e.event('DriftDetected', 0) == 'NotifyDrift'
assert e.event('DriftDetected', 1000) == 'None'
assert e.event('DriftDetected', COOLDOWN) == 'NotifyDrift'
assert e.drift_seen == 3 and e.incidents == 0

# 7. drift auto-apply opt-in: incident + cooldown between applies
e = Engine(); e.drift_auto = True
e.event('DriftDetected', 0)
assert e.active and e.source == 'drift'
t = run_to_restore(e, 0); e.outcome('Success', t)
e.event('DriftDetected', t + 1000)  # inside cooldown -> notify path
assert not e.active
e.event('DriftDetected', COOLDOWN + DEBOUNCE + 1000)
assert e.active and e.source == 'drift'

# 8. disabled / no desired: fully inert
e = Engine(); e.enabled = False
e.event('Wake', 0); assert not e.active
e = Engine(); e.event('Arrived', 0, has_desired=False); assert not e.active

# 9. dirty UI postpone: bounded, then dropped with counter
e = Engine(); e.event('Wake', 0)
t = run_to_restore(e, 0)
assert e.postpone(t) and e.active
t2 = run_to_restore(e, t)
assert t2 >= t + 5000
assert not e.postpone(MAX_POSTPONE + 1) and not e.active and e.giveups == 1

# 10. transient failure then success within attempts
e = Engine(); e.event('Wake', 0); now = 0
for _ in range(2):
    now = run_to_restore(e, now); e.outcome('TransientFailure', now)
now = run_to_restore(e, now); e.outcome('Success', now)
assert e.ok == 1 and e.failed == 0 and not e.active

print('engine scenarios: 10 ok (constants from C# source:',
      'attempts', MAX_ATTEMPTS, 'debounce', DEBOUNCE, 'backoff', BACKOFF, ')')
print('PASS')
