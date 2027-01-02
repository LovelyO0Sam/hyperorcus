"""W278: PureSync-style shutter gating as an opt-in mode (default off).

Principle source: PureSync Locked (MIT) -- run the sensor frame rate
slightly above the poll rate and gate the shutter every poll
(07:40 = 0x41 close, 0x40 release), releasing one lead interval
before the poll so the fresh frame completes pinned to the read.
Only the principle is adopted; the Orcus timing below is derived
from this project's own W234 measurements, not copied constants:
W234 measured the 07:40 stop/release restart latency L ~ 100-105 us
(96-156 us spread) on Orcus, so PureSync's 57 us lead cannot work
here -- the release must sit ~L before the next motion read, which
is exactly what W243/W268 lacked (release too late -> the fresh
frame landed after the next read -> 4 kHz).

Mode encoding (no wire-format change): gate bit set (HW+125 bit7)
with adaptive bit clear (HW+126 bit7) was a vestigial marker-write
mode since W268 removed the classic pause; W278 repurposes it as
the shutter-gate mode. Adaptive (both bits) is W277 behavior
verbatim; neither bit is the old continuous mode. The flag is only
written by the config path (cfg_set8, locked while armed) and only
read by the per-poll chain.

Per poll in gate mode (period 1997 ticks @ 16 MHz, CC0 read at 32):
  phase0  motion read (CC0=32), as always
  phase2  close write 07:40=0x41 at CC4=288 (18 us; the W243-proven
          pause point, 119 ticks after the modeled 7B END at ~169,
          leaving the guard its +48 publish lead -- a ~200 tick
          close would already be expired at publish time)
  phase3  release write 07:40=0x40 at CC3=400, i.e. 1997+32-400 =
          1629 ticks = 101.8 us before the next CC0 read, matching
          the W234 restart latency L so the restarted frame
          completes at the read
  then phase0 again. Marker reads are skipped (phases 2/3 carry the
  gate writes instead of the 0x07 marker pair), voting is frozen
  (edge276 is never entered; center/streak state is retained), U is
  the fixed seed 91 written once by sync_enter (06:53 unchanged),
  and no 07:42 writes happen per poll.

Late handling: if the guard finds a gate segment already expired
(now+48 past its compare), that write is skipped for this beat and
counted, never hard-sent late. Skipping the close also skips the
release (chain returns to phase0); skipping the release leaves the
sensor paused until the next beat's release, so recovery is the
existing chain/stale/watchdog path, no new recovery route.

Counters (all pre-existing HW+ readout slots, page 8):
  close   HW+116 (was adaptive late-vote total; frozen in gate mode)
          incremented when the gate schedule is issued each poll, so
          close - release - skip exposes beats whose close was
          scheduled but whose release never completed
  release HW+76  (ordinary NEXT already counted phase3 ENDs here)
  skip    HW+82  (guard late counter, driver DeadlineSkips slot)
In continuous mode phases 2/3 still write the marker pair and the
same counters count those writes; they are only displayed in gate
mode. Schema 0x0259 / configurator 1.59 per-generation naming.
"""
import recipe243, recipe267, recipe276, recipe277

share_tails = recipe277.share_tails
consumer = recipe276.consumer
delivery = recipe276.delivery
producer = recipe277.producer
AFTER_READ = []

CLOSE, RELEASE, PERIOD, READ = 288, 400, 1997, 32
assert PERIOD + READ - RELEASE == 1629  # 101.8 us lead ~= W234 L
assert CLOSE - 169 >= 48 + 57  # END model + guard lead + write span
assert RELEASE - CLOSE >= 57 + 48  # close END + guard lead < release

# TX descriptors (arm_b, r1 = 0x2fc0e800, r4 = HW): gate-only mode
# loads the close/release pair into the phase2/phase3 descriptors;
# every other mode keeps the W268 marker pair. Word HW+124 packs
# gate at bit15 and adaptive at bit23, so two shifts test both.
TX = recipe243.TX[:6] + [
    'ldr r0,[r4,#124]', 'lsls r0,#8', 'bmi marker278',
    'lsls r0,#8', 'bpl marker278',
    'movw r0,#0x41c0', 'subs r2,r0,#256', 'b tx278_store',
    'marker278:', 'movs r0,#7', 'movs r2,#0',
    'tx278_store:', 'str r0,[r1,#12]', 'str r2,[r1,#16]']

# NEXT is recipe267's verbatim: ordinary phase order 2 -> 3 -> 0 is
# exactly the gate chain (close -> release -> read), and its phase3
# END count at HW+76 is the release counter.
NEXT = recipe267.NEXT


def install(b):
    # Edge wrapper: adaptive polls tail-branch to the W276 vote
    # controller unchanged; gate-only polls freeze voting and just
    # schedule the close/release compares, returning phase2 so the
    # chain runs close (CC4) -> release (CC3) -> read (CC0).
    # Entry: r0 = sample kind, r2 = HW+126, r4 = HW (control242
    # route contract).
    edge = recipe276.install(b)
    return b.code('edge278', [
        'cmp r2,#128', 'blo gate278', f'b.w #{edge:#x}',
        'gate278:', 'ldr r0,[r4,#116]', 'adds r0,#1', 'str r0,[r4,#116]',
        'ldr r1,=0x5f9a354c',
        f'movw r0,#{RELEASE}', 'str r0,[r1]',
        f'subs r0,#{RELEASE - CLOSE}', 'str r0,[r1,#4]',
        'movs r3,#2', 'bx lr', '.ltorg'])


def guard(b, route):
    # recipe276.guard with two changes: the rescue tail is inlined
    # (saves its bx lr and one wide branch), and a late gate segment
    # is skipped + counted (HW+82 via inc82) instead of the ordinary
    # release-ASAP rewrite -- a late release must not be hard-sent.
    # Continuous mode (gate bit clear) keeps the old behavior.
    b.code('abort263', ['bx lr'])
    b.code('deadline256', ['bx lr'])
    return b.code('deadline278', [
        'cmp r3,#3', 'bhi ok274',
        'ldr r5,=0x5f9a3000', 'ldr r2,[r5,#0x554]', 'movs r0,#1',
        'str r0,[r5,#84]', 'dsb sy',
        'movs r0,#8', 'mov r12,r0',
        'poll:', 'ldr r0,[r5,#0x554]', 'cmp r0,r2', 'bne ready',
        'subs.w r12,r12,#1', 'bne poll',
        'ready:', 'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo classic',
        'cbnz r6,wrapped', 'ldr r2,[r5,#0x148]', 'cbnz r2,wrapped',
        'cmp r0,#1984', 'blo in_time', 'cbnz r3,wrapped',
        'b rescue278',
        'in_time:', 'cbz r3,ok274', 'cmp r0,#1616', 'beq count274',
        'ldrb r2,[r4,#1]', 'cbz r2,check274',
        'movw r2,#1616', 'str r2,[r5,#0x554]',
        'check274:', f'ldr r2,={route:#x}', 'ldrb r2,[r2,r3]',
        'add r5,r2',
        'ldr r6,[r5,#0x540]', 'adds r0,#48', 'cmp r0,r6', 'bls ok274',
        'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo ordinary',
        'b late274',
        'ordinary:', 'ldr r2,[r4,#124]', 'lsls r2,#16',
        'bpl ordinary_old',
        # Gate segment expired: skip this beat's gate write(s).
        'movs r3,#0', 'b count274',
        'ordinary_old:', 'cmp r3,#3', 'beq release', 'cmp r3,#1',
        'mov.w r3,#0',
        'it eq', 'strbeq r3,[r4,#80]', 'bx lr',
        'release:', 'cmp r0,#1856', 'it ls', 'strls r0,[r5,#0x540]',
        'bx lr',
        'late274:', 'subs r2,r0,r6',
        'cmp r2,#36', 'bls keep274',
        'movs r2,#0', 'strb r2,[r4,#40]', 'movs r2,#1', 'strb r2,[r4,#42]',
        'ldrh r2,[r4,#138]', 'adds r2,#1', 'strh r2,[r4,#138]',
        'keep274:', 'adr r12,keep_cont', 'b inc82',
        'keep_cont:', 'movw r2,#1956', 'cmp r0,r2', 'bhs early274',
        'adds r0,#16', 'cmp r0,#1984', 'it hi', 'movhi r0,#1920',
        'str r0,[r5,#0x540]', 'bx lr',
        'early274:', 'movs r0,#96', 'str r0,[r5,#0x540]', 'bx lr',
        'count274:', 'mov r12,lr', 'b inc82',
        'ok274:', 'bx lr',
        'wrapped:', 'adr r12,wrap_cont', 'b inc82',
        'wrap_cont:', 'cbz r3,rescue278', 'cmp r0,#1616', 'beq ok274',
        'b check274',
        'classic:', 'cmp r3,#0', 'beq ok274', 'b check274',
        'rescue278:', 'cmp r0,#512', 'bhi near_end278',
        'adds r0,#96', 'b set278',
        'near_end278:', 'cmp r0,#1984', 'blo ok274', 'movs r0,#96',
        'set278:', 'str r0,[r5,#0x540]', 'bx lr',
        'inc82:', 'ldrh r2,[r4,#82]', 'adds r2,#1', 'strh r2,[r4,#82]',
        'bx r12', '.ltorg'])
