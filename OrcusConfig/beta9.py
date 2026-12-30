"""ORCUS beta9. Keep the original RF timing and HID route for every rate."""
from pathlib import Path
import shutil


def install(edit, stage, orcus, checks):
    shutil.copy(Path(__file__).with_name('schedule_checks.py'), orcus)
    edit(orcus/'build.py',
         ('    receiver_abs.install(radio)', """    receiver_abs.install(radio)
    from . import schedule_checks
    schedule_checks.install(radio)"""),
         ("'mouse': sensor.verify(mouse_builder)", "'mouse': dict(sensor.verify(mouse_builder), phase_probe=schedule_checks.mouse_probe(mouse_builder))"),
         ("'receiver_cpurad': receiver.verify(radio)", """'receiver_cpurad': dict(receiver.verify(radio),
                                schedule=schedule_checks.verify(radio))"""),
         ("'SOF capture pair ordering fix'", "'SOF capture pair ordering fix', '8K USB route fast path'"),
         ("'wired SOF phase control'", "'wired SOF phase control with shorter timestamp guards'"))
    edit(orcus/'wired.py', ('orr r0,r0,#248', 'orr r0,r0,#252'))
    edit(orcus/'wired_checks.py',
         ('bytes([248,0,0])','bytes([252,0,0])'),
         ('bytes([2,248,0xa5,0xf9])','bytes([2,252,0xa5,0xf9])'))
    edit(checks, ("249,'8K opt-in'", "253,'8K opt-in'"),
         ("249,'8K restored'", "253,'8K restored'"))
