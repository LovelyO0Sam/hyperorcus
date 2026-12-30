"""Stage a private SuperLamzu checkout for the ZERO firmware builder."""
from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parent
src = Path(sys.argv[1] if len(sys.argv)>1 else 'D:/SuperLamzu')
stage = root/'bin/source'
for name in ('ORCUS','superlamzu','firmware/ORCUS'):
    shutil.copytree(src/name,stage/name,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
orcus = stage/'ORCUS'
shutil.copy(root/'zero.py',orcus)
shutil.copy(root/'README.md',orcus/'windows-flashing.md')


def edit(path, *changes):
    text = path.read_text(encoding='utf8')
    for before, after in changes:
        if text.count(before) != 1:
            raise ValueError(f'Unexpected SuperLamzu source in {path}: {before}')
        text = text.replace(before,after)
    path.write_text(text,encoding='utf8')


edit(orcus/'target.py', ("RELEASE = 'SUPER-RC1'", "RELEASE = 'ZERO-beta10'"))
edit(orcus/'build.py', ('stock/reduced smoothing','ZERO 6 presets: deadzone and dual smoothing'))
# Dedicated operation 48 keeps RC1 clients from interpreting the new status layout.
edit(orcus/'mouse.py',
    ('from . import motion,','from . import zero, motion,'),
    ('P.F_SMOOTHING | P.F_SENSOR_SNAPSHOT | ',''),
    ("'cmp r6,#6', 'beq.w snapshot_set'", "'cmp r6,#49', 'beq.w snapshot_set'"),
    ("'cmp r6,#6', 'beq.w snapshot_get'", "'cmp r6,#49', 'beq.w snapshot_get'"),
    ("'cmp r6,#7', 'beq.w smooth_set'", "'cmp r6,#48', 'beq.w smooth_set'"),
    ("'cmp r6,#7', 'beq smooth_get'", "'cmp r6,#48', 'beq smooth_get'"),
    ("'cmp r6,#7', 'bne.w reject'", "'cmp r6,#48', 'bne.w reject'"),
    ("'smooth_set:', 'cmp r0,#3', 'bne.w reject', 'ldrb r0,[r4,#8]', 'cmp r0,#1'",
     "'smooth_set:', 'cmp r0,#3', 'bne.w reject', 'ldrb r0,[r4,#8]', 'cmp r0,#6'"),
    ("'orr r0,r0,#2', f'strb r0,[r7,#{SMOOTHING}]'", "'orr r0,r0,#8', f'strb r0,[r7,#{SMOOTHING}]'"),
    ('settings._apply_lines(target=target)','zero.apply(target)'),
    ("'and r1,r0,#1', 'strb r1,[r4,#5]'", "'and r1,r0,#7', 'strb r1,[r4,#5]'"),
    ("'orr r1,r1,#2', f'strb r1,[r5,#{SMOOTHING}]'", "'orr r1,r1,#8', f'strb r1,[r5,#{SMOOTHING}]'"))
# Dedicated snapshot operation so beta1 and RC1 clients cannot mislabel the bytes.
edit(stage/'superlamzu/protocol.py',
     ('SENSOR_SNAPSHOT = 6','SENSOR_SNAPSHOT = 49'),
     ('(6, 0x6D),\n                    (6, 0x6E), (7, 0x40)', '(6, 0x6B),\n                    (12, 0x4D), (24, 0x54)'))
edit(orcus/'mouse.py',
     ("*call(save), 'cmp r0,#0', 'beq.w reject'",
      "f'ldrb r0,[r7,#{SMOOTHING}]', 'tst r0,#72', 'bne.w reject', *call(save), 'cmp r0,#0', 'beq.w reject'"))
edit(stage/'superlamzu/settings.py',
     ("'ldrb r1,[r4,#5]', 'cmp r1,#1', 'bhi bad'", "'ldrb r1,[r4,#5]', 'cmp r1,#6', 'bhi bad'"))
checks = orcus/'advanced_checks.py'
old = checks.read_text(encoding='utf8')
edit(checks, (old[old.index('def _smoothing_checks'):old.index('def _snapshot_checks')],(root/'checks.py').read_text(encoding='utf8')),
     ('xfer(P.SET, 0, P.SMOOTHING, 1)',"xfer(P.SET, 0, 48, 1)\n    cpu.uc.mem_write(M.STATE + M.SMOOTHING, bytes([128 | 16 | 1]))"),
     ('    nvm[14] ^= 0x80', '''    for preset in range(7):
        xfer(P.SET, 0, 48, preset)
        _expect(xfer(P.SET, 0, P.SAVE_ADVANCED, 1)[0], 0xA2, 'reject pending save')
        cpu.uc.mem_write(M.STATE + M.SMOOTHING, bytes([128 | 16 | preset]))
        _expect(xfer(P.SET, 0, P.SAVE_ADVANCED, 1)[1][2], 1, 'save ZERO')
        cpu.run(init, 2)
        _expect(cpu.byte(M.STATE + M.SMOOTHING), 128 | 8 | preset, 'restore ZERO')
    nvm[14] ^= 0x80'''))
edit(orcus/'package.py', ('Mouse SUPER RC1','Mouse ZERO beta10'))

shutil.copy(root/'wired.py',orcus)
edit(orcus/'mouse.py',
    ('from . import zero, motion,','from . import wired, zero, motion,'),
    ('STATE_BYTES = native_lock.BYTES','assert native_lock.BYTES == wired.OFFSET\nSTATE_BYTES = wired.OFFSET + wired.SIZE'),
    ("'ldrb r0,[r4,#3]', f'cmp r5,#{P.GET}', 'beq.w get'", "'ldrb r0,[r4,#3]', *wired.commands(), f'cmp r5,#{P.GET}', 'beq.w get'"),
    ("'ldrh r0,[r5,#4]', 'strh r0,[r4,#12]'",
     "'ldrh r0,[r5,#4]', 'ldrb.w r1,[r5,#128]', 'orr r0,r0,r1,lsl #9', 'strh r0,[r4,#12]'"),
    ("'ldrh r0,[r4,#12]', 'strh r0,[r5,#4]'",
     "'ldrh r0,[r4,#12]', 'lsrs r1,r0,#9', 'strb.w r1,[r5,#128]', 'ubfx r0,r0,#0,#9', 'strh r0,[r5,#4]'"),
    ('    install_abs(builder, target)','    install_abs(builder, target)\n    import sys\n    wired.install(builder,sys.modules[__name__])'))
edit(stage/'superlamzu/settings.py',
     ("'ldrh r1,[r4,#12]', 'movw r2,#499'",
      "'ldrh r1,[r4,#12]', 'lsrs r2,r1,#9', 'beq nousb', 'subs r2,#16', 'cmp r2,#94', 'bhi bad', 'nousb:', 'ubfx r1,r1,#0,#9', 'movw r2,#499'"))
edit(orcus/'build.py', ("'ZERO 6 presets: deadzone and dual smoothing'", "'wired SOF phase control', 'ZERO 6 presets: deadzone and dual smoothing'"))
shutil.copy(root/'wired_checks.py',orcus)
edit(orcus/'advanced_checks.py',
    ('    return dict(_mouse_checks(mouse),','    from . import wired_checks\n    return dict(_mouse_checks(mouse), wired_sof_cases=wired_checks.verify(mouse),'))
import radio8
radio8.install(edit,stage,orcus,checks)
edit(orcus/'build.py', ('native 1 MHz LOCK at 1/2/4 kHz with legacy fallback','native 1 MHz LOCK at 1/2/4 kHz and opt-in 8 kHz with fallback'))

import fine
fine.install(edit,stage,orcus,checks)
edit(orcus/'build.py', ('FPS presets/custom','FPS presets/custom and 1x/2x tick matching'),
     ('ZERO 6 presets: deadzone and dual smoothing', 'ZERO 6 presets and custom deadzone, paired smoothing and downshift B'))

import beta6
beta6.install(edit, stage, orcus, checks)
edit(orcus/'build.py',
     ('ZERO 6 presets and custom deadzone, paired smoothing and downshift B',
      'ZERO 6 presets, custom deadzone/smoothing and verifier-backed resume'))

import beta7
beta7.install(edit, stage, orcus, checks)

import beta8
beta8.install(edit, stage, orcus, checks)

import beta9
beta9.install(edit, stage, orcus, checks)

import beta10
beta10.install(edit, stage, orcus, checks)
