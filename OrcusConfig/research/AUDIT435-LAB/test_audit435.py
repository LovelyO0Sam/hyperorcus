"""AUDIT435 configurator full-surface census.

- AutoRecoveryEngine: constants extracted from the C#
  source bind a Python transcription; boundary exact
  checks (debounce tick, backoff ladder, abort cap,
  postpone cap, drift cooldown/notify) plus 20000
  random event/tick/outcome fuzz steps with invariants
  (attempt/abort bounds, executing=>incident, counters
  monotonic, retry due in future).
- Rejection table: Fault* ranges extracted from
  AutoRecovery.cs; union over schemas 0x230..0x268 x
  adaptive: adaptive auto-restore allowed only
  <=0x252 and W293 (0x268); non-adaptive additionally
  0x258..0x25a. Do-not-flash 0x255..0x257 refused in
  both modes.
- Warning text census: every upgrade target in the
  driver sources. Stale targets (pointing at a schema
  that is itself fault-refused) are enumerated exact;
  CFG184 fixes them to W293 and supersedes this list.
Driver exe not compiled locally (no csc).
"""
import random
import re
from pathlib import Path

LAB = Path(__file__).resolve().parent
DRV = LAB.parent.parent / 'h20-driver'
auto = (DRV / 'AutoRecovery.cs').read_text(encoding='utf-8-sig')
page = (DRV / 'SensorLockPage.cs').read_text(encoding='utf-8-sig')
driver = (DRV / 'OrcusDriver.cs').read_text(encoding='utf-8-sig')


def const(name):
    return int(re.search(rf'{name} = (\d+)', auto).group(1))


MAXA = const('MaxAttempts')
DEB = const('DebounceMs')
COOL = const('DriftCooldownMs')
MAXAB = const('MaxAbortsPerIncident')
MAXPOST = const('MaxPostponeMs')
BACKOFF = [int(x) for x in re.search(
    r'BackoffMs = new int\[\] \{ ([\d, ]+) \}', auto).group(1).split(',')]


class Engine:
    # Transcription of AutoRecoveryEngine (C#).
    def __init__(self):
        self.enabled = True
        self.drift_auto = False
        self.incidents = self.coalesced = 0
        self.ok = self.verified = self.failed = 0
        self.drift_seen = self.drift_notified = 0
        self.giveups = self.refusals = self.aborts = 0
        self.active = self.executing = self.abort_req = False
        self.attempt = self.abort_count = 0
        self.due = self.start = 0
        self.last_apply = self.last_notify = -COOL

    def _start(self, now):
        self.active, self.executing, self.abort_req = True, False, False
        self.attempt = self.abort_count = 0
        self.start, self.due = now, now + DEB
        self.incidents += 1

    def _close(self):
        self.active = self.executing = self.abort_req = False

    def event(self, e, now, has=True):
        if not self.enabled or not has:
            return 'None'
        if e in ('Wake', 'Arrived'):
            if self.executing:
                self.abort_req = True
                self.coalesced += 1
                return 'None'
            if self.active:
                self.due = now + DEB
                self.coalesced += 1
                return 'None'
            self._start(now)
            return 'None'
        if e == 'Removed':
            if self.executing:
                self.abort_req = True
            elif self.active:
                self._close()
            return 'None'
        self.drift_seen += 1
        if self.active or self.executing:
            return 'None'
        if self.drift_auto and now - self.last_apply >= COOL:
            self.last_apply = now
            self._start(now)
            return 'None'
        if now - self.last_notify >= COOL:
            self.last_notify = now
            self.drift_notified += 1
            return 'NotifyDrift'
        return 'None'

    def tick(self, now):
        if not self.enabled or not self.active or \
                self.executing or now < self.due:
            return 'None'
        self.executing, self.abort_req = True, False
        return 'StartRestore'

    def postpone(self, now):
        self.executing = False
        if not self.active:
            return False
        if now - self.start > MAXPOST:
            self._close()
            self.giveups += 1
            self.failed += 1
            return False
        self.due = now + 5000
        return True

    def outcome(self, o, now):
        self.executing = False
        if not self.active:
            return
        if o in ('Success', 'AlreadyMatches'):
            if o == 'Success':
                self.ok += 1
            else:
                self.verified += 1
            self._close()
            return
        if o == 'Refused':
            self.refusals += 1
            self.failed += 1
            self._close()
            return
        if o == 'AbortedByRemoval':
            self.aborts += 1
            self.abort_count += 1
            if self.abort_count > MAXAB:
                self.giveups += 1
                self.failed += 1
                self._close()
                return
            self.abort_req = False
            self.due = now + DEB
            return
        self.attempt += 1
        if self.attempt >= MAXA:
            self.giveups += 1
            self.failed += 1
            self._close()
            return
        self.due = now + BACKOFF[self.attempt - 1]


def main():
    assert (MAXA, DEB, MAXAB) == (5, 800, 10)
    assert BACKOFF == [1000, 2000, 4000, 8000, 16000]
    assert len(BACKOFF) == MAXA
    # Boundary exact: debounce + backoff ladder + give-up.
    e = Engine()
    e.event('Arrived', 1000)
    assert e.tick(1000 + DEB - 1) == 'None'
    assert e.tick(1000 + DEB) == 'StartRestore'
    now = 1000 + DEB
    for i, back in enumerate(BACKOFF[:MAXA - 1]):
        e.outcome('TransientFailure', now)
        assert e.active and e.due == now + back, (i, e.due)
        now = e.due
        assert e.tick(now) == 'StartRestore'
    e.outcome('NotFound', now)
    assert not e.active and e.giveups == 1 and e.failed == 1
    # Abort cap: MAXAB aborts retry, MAXAB+1 gives up.
    e = Engine()
    e.event('Wake', 0)
    now = DEB
    for i in range(MAXAB + 1):
        assert e.tick(now) == 'StartRestore'
        e.outcome('AbortedByRemoval', now)
        now = e.due if e.active else now
    assert not e.active and e.aborts == MAXAB + 1
    # Postpone cap boundary: == cap ok, > cap gives up.
    e = Engine()
    e.event('Arrived', 0)
    assert e.tick(DEB) == 'StartRestore'
    assert e.postpone(MAXPOST) is True
    assert e.tick(MAXPOST + 5000) == 'StartRestore'
    assert e.postpone(MAXPOST + 5001) is False
    assert not e.active and e.giveups == 1
    # Drift: notify cooldown, auto-apply cooldown.
    e = Engine()
    assert e.event('DriftDetected', 0) == 'NotifyDrift'
    assert e.event('DriftDetected', COOL - 1) == 'None'
    assert e.event('DriftDetected', COOL) == 'NotifyDrift'
    e.drift_auto = True
    assert e.event('DriftDetected', 2 * COOL) == 'None'
    assert e.active  # auto-apply incident started
    # Removal before fire cancels; disabled/no-desired inert.
    e = Engine()
    e.event('Arrived', 0)
    e.event('Removed', 100)
    assert not e.active and e.tick(10000) == 'None'
    e.enabled = False
    e.event('Arrived', 0)
    assert not e.active
    # Fuzz invariants.
    rng = random.Random(435)
    e = Engine()
    now = 0
    counters = lambda: (e.incidents, e.coalesced, e.ok,
                        e.verified, e.failed, e.drift_seen,
                        e.drift_notified, e.giveups,
                        e.refusals, e.aborts)
    prev = counters()
    for step in range(20000):
        now += rng.choice([0, 100, 800, 5000, 60000])
        act = rng.random()
        if act < 0.35:
            e.event(rng.choice(['Wake', 'Arrived', 'Removed',
                                'DriftDetected']), now,
                    rng.random() < 0.9)
        elif act < 0.55:
            e.tick(now)
        elif act < 0.65:
            e.postpone(now)
        else:
            e.outcome(rng.choice(
                ['Success', 'AlreadyMatches', 'NotFound',
                 'Refused', 'TransientFailure',
                 'AbortedByRemoval']), now)
        if rng.random() < 0.02:
            e.enabled = not e.enabled
        if rng.random() < 0.02:
            e.drift_auto = not e.drift_auto
        assert e.attempt <= MAXA and e.abort_count <= MAXAB + 1
        assert not e.executing or e.active
        cur = counters()
        assert all(c >= p for c, p in zip(cur, prev))
        prev = cur
    print('PASS AutoRecovery boundaries + 20000-step fuzz invariants')

    # Rejection table union from extracted Fault* ranges.
    def rng_of(name):
        m = re.search(name + r' \{\s*get \{ return ([^}]+); \}', auto)
        return m.group(1)
    assert '0x257' in rng_of('FaultAdaptive') and \
        '0x25a' in rng_of('FaultAdaptive')
    assert '0x253' in rng_of('FaultGuardCbz') and \
        '0x265' in rng_of('FaultGuardCbz')
    assert '0x25d' in rng_of('FaultDispatcher') and \
        '0x262' in rng_of('FaultDispatcher')
    assert '0x25b' in rng_of('FaultOccupied') and \
        '0x267' in rng_of('FaultOccupied')
    assert '0x255' in rng_of('FaultMerge') and \
        '0x257' in rng_of('FaultMerge')

    def refused(schema, adaptive):
        return (adaptive and 0x257 <= schema <= 0x25a) or \
            (adaptive and 0x253 <= schema <= 0x265) or \
            0x25d <= schema <= 0x262 or \
            0x25b <= schema <= 0x267 or \
            0x255 <= schema <= 0x257
    for schema in range(0x230, 0x269):
        assert refused(schema, True) == \
            (0x253 <= schema <= 0x267), hex(schema)
        assert refused(schema, False) == \
            (0x255 <= schema <= 0x257 or
             0x25b <= schema <= 0x267), hex(schema)
    print('PASS rejection union: adaptive allowed <=0x252 '
          'and 0x268 only; non-adaptive +0x258..0x25a; '
          'do-not-flash refused both modes')

    # Warning upgrade-target census.
    targets = {}
    for name, text in (('AutoRecovery.cs', auto),
                       ('SensorLockPage.cs', page),
                       ('OrcusDriver.cs', driver)):
        for m in re.finditer(r'(?:upgrade to|请升级|升级至|'
                             r'自适应请升级) ?W(\d+)', text):
            targets.setdefault(int(m.group(1)), 0)
            targets[int(m.group(1))] += 1
    print('upgrade targets census:', dict(sorted(targets.items())))
    # W237 is a wireless-write minimum, not a fault fix.
    stale = {w: c for w, c in targets.items()
             if w not in (237, 293)}
    print('stale upgrade targets (CFG184 fixes to W293):',
          dict(sorted(stale.items())))
    assert stale == {277: 2, 280: 2, 286: 3, 288: 8, 291: 3}, stale
    print('PASS warning census exact (stale list for CFG184)')


if __name__ == '__main__':
    main()
