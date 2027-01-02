"""ZERO beta6 regressions: persisted recipe replay and signed-record bounds."""
import struct

from superlamzu.emulation import Arm
from superlamzu.verify import patched_image

from . import mouse as M, sensor

QUEUE_INIT_ORIGINAL = 0x0E0745BC
SENSOR_START_CALL = 0x0E087D66
MAGIC = b'SLZ2'


def _record(*, mode=0, fps=0, lock=0, lead=0, code=None, smooth=None,
            flags=0, custom=(0, 0, 0)):
    record = bytearray(16)
    record[:4] = MAGIC
    record[4] = 5
    if code is None:
        record[5] = mode
        record[7] = lock
    else:
        if smooth is None:
            smooth = 0
        record[5] = code | (smooth & 0x80)
        record[7] = lock | ((smooth & 0x7F) << 1)
    record[6] = fps
    record[8:11] = bytes(custom)
    record[11] = flags
    record[12:14] = struct.pack('<H', lead)
    record[14:16] = struct.pack('<H', (sum(record[:14]) + 0x5A5A) & 0xFFFF)
    return bytes(record)


def _cpu(builder, record):
    cpu = Arm(patched_image(builder), layout=sensor.LAYOUT)

    def nvm_read(arm):
        if arm.reg('r0') == M.PERSIST_OFFSET:
            arm.uc.mem_write(arm.reg('r1'), record)
            return 0
        return 1

    cpu.stub(M.NVM_READ, effect=nvm_read)
    cpu.stub(M.NVM_WRITE, value=0)
    cpu.stub(M.SET_SENSOR_MODE)
    cpu.stub(QUEUE_INIT_ORIGINAL, value=0)
    cpu.stub(SENSOR_START_CALL, value=0)
    cpu.uc.mem_write(M.SENSOR_READY, b'\0')
    cpu.uc.mem_write(M.SENSOR_MODE, b'\x02')
    return cpu


def verify_boot_resume(builder):
    record = _record(mode=6, fps=6, lock=1, lead=80)
    calls = 0
    with _cpu(builder, record) as cpu:
        cpu.calls.clear()
        cpu.run(builder.symbols['orcus_queue_init'], 2)
        assert not any(call[0] == M.SET_SENSOR_MODE for call in cpu.calls)
        assert (cpu.byte(M.STATE + 3), cpu.byte(M.STATE + 2),
                cpu.byte(M.STATE + 9), cpu.byte(M.STATE + 18)) == (6, 1, 1, 6 | 8)
        assert struct.unpack('<H', cpu.uc.mem_read(M.STATE + 4, 2))[0] == 80
        calls += 1

        cpu.uc.mem_write(M.SENSOR_READY, b'\x01')
        cpu.calls.clear()
        cpu.run(builder.symbols['orcus_resume_saved'], 0)
        assert sum(call[0] == SENSOR_START_CALL for call in cpu.calls) == 1
        native = [call for call in cpu.calls if call[0] == M.SET_SENSOR_MODE]
        assert len(native) == 1 and native[0][1] == 2
        assert (cpu.byte(M.STATE + 9), cpu.byte(M.STATE + 18)) == (1, 6 | 8)
        calls += 1

        # Every sensor-worker startup replays the current requested recipe,
        # including after a temporary (not yet persisted) session setting.
        cpu.uc.mem_write(M.STATE + 9, b'\0')
        cpu.calls.clear()
        cpu.run(builder.symbols['orcus_resume_saved'], 0)
        assert sum(call[0] == SENSOR_START_CALL for call in cpu.calls) == 1
        native = [call for call in cpu.calls if call[0] == M.SET_SENSOR_MODE]
        assert len(native) == 1 and native[0][1] == 2
        calls += 1

        # Execute the real worker after the startup replay: both FPS and the
        # paired deadzone/smoothing recipe must commit from the restored state.
        registers, page = {}, 0

        def original(arm):
            nonlocal page
            page = 0
            registers.clear()
            # Preset 6 preserves the stock deadzone and reads it back after
            # its native recipe; the native recipe must seed this value.
            registers[(6, 107)] = 32
            return 0x1234

        def write(arm):
            nonlocal page
            register, value = arm.reg('r0') & 255, arm.reg('r1') & 255
            if register == 127:
                page = value
            else:
                registers[page, register] = value
            return 1

        def read(arm):
            value = registers.get((page, arm.reg('r0')), 0)
            arm.uc.mem_write(arm.reg('r1'), bytes([value]))
            return 1

        cpu.stub(sensor.DISPATCH, effect=original)
        cpu.stub(sensor.WRITE, effect=write)
        cpu.stub(sensor.READ, effect=read)
        assert cpu.run(cpu.u32(M.RECIPE_PTR) & ~1, 2, 1) == 0x1234
        committed = (cpu.byte(M.STATE + 3), cpu.byte(M.STATE + 8),
                     cpu.byte(M.STATE + 9), cpu.byte(M.STATE + 18))
        assert committed == (6, 6, 0, 6 | 16), committed
        assert registers == {(7, 66): 27, (6, 83): 2, (6, 98): 2,
                             (6, 107): 32, (12, 77): 2, (24, 84): 2}
        assert page == 0
        calls += 1
    return calls


def verify_fine_record_bounds(builder):
    cases = 0
    for code, smooth, accepted in ((8, 144, True), (40, 0, True), (104, 128, True),
                                  (8, 145, False), (40, 255, False), (7, 0, False),
                                  (41, 0, False)):
        record = _record(fps=6, code=code, smooth=smooth)
        with _cpu(builder, record) as cpu:
            cpu.run(builder.symbols['orcus_queue_init'], 2)
            if accepted:
                assert (cpu.byte(M.STATE + 3), cpu.byte(M.STATE + 18),
                        cpu.byte(M.STATE + 172), cpu.byte(M.STATE + 173)) == (6, 7 | 8, code, smooth)
            else:
                assert (cpu.byte(M.STATE + 3), cpu.byte(M.STATE + 18),
                        cpu.byte(M.STATE + 172), cpu.byte(M.STATE + 173)) == (0, 0, 0, 0)
            cases += 1
    return cases
