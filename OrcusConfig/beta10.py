"""ZERO beta10: shorter Crystal 8K radio phase dispatch, mouse marker bit 1."""
import shutil
from pathlib import Path


def install(edit, stage, orcus, checks):
    shutil.copy(Path(__file__).with_name('beta10_checks.py'), orcus)
    edit(orcus/'build.py',
         ("    from . import schedule_checks\n    schedule_checks.install(radio)",
          "    from . import schedule_checks, beta10_checks\n"
          "    schedule_checks.install(radio)\n"
          "    beta10_checks.install(radio)"),
         ("'receiver_cpurad': dict(receiver.verify(radio),\n"
          "                                schedule=schedule_checks.verify(radio)),",
          "'receiver_cpurad': dict(receiver.verify(radio),\n"
          "                                schedule=schedule_checks.verify(radio),\n"
          "                                state6=beta10_checks.verify(radio),\n"
          "                                phase_chain=beta10_checks.evidence_probe(radio, mouse_builder)),"),
         ("'SOF capture pair ordering fix', '8K USB route fast path'",
          "'SOF capture pair ordering fix', '8K USB route fast path', "
          "'radio state-6 phase dispatch fast path'"))
    edit(orcus/'wired.py', ('orr r0,r0,#252', 'orr r0,r0,#254'))
    edit(orcus/'wired_checks.py',
         ('bytes([252,0,0])', 'bytes([254,0,0])'),
         ('bytes([2,252,0xa5,0xf9])', 'bytes([2,254,0xa5,0xf9])'))
    edit(checks, ("253,'8K opt-in'", "255,'8K opt-in'"),
         ("253,'8K restored'", "255,'8K restored'"))
