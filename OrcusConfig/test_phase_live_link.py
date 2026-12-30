import json
import struct
import tempfile
import unittest
from pathlib import Path
import phase_burst_e6 as e6
from phase_e6_joint import joint_observation
from phase_e5_stability import summarize
from phase_usb_continuity import trace_audit, audit_presence
from phase_host_batches import read


class BurstTest(unittest.TestCase):
    def packet(self,step=1):
        header=bytes((0,51))+struct.pack('<IHH',1,e6.MAGIC,6)
        return header+b''.join(bytes((6+(i>=10),255 if i<10 else (255+step)&255)) for i in range(24))

    def test_spi_wrap(self):
        obs=e6.parse_payload(self.packet(),1)
        self.assertEqual(sum(obs['spi_deltas']),1)
        r=joint_observation([{'observation':obs}]*2)
        self.assertEqual(sum(v['n'] for v in r['intervals']),46)
        self.assertEqual(sum(v['n'] for v in r['intervals'] if v['level_change']=='rise' and v['spi_increment']),2)
        self.assertFalse(r['frame_clock_verified'])

    def test_counter_jump(self):
        obs=e6.parse_payload(self.packet(2),1)
        r=joint_observation([{'observation':obs}])
        self.assertEqual(r['windows']['ambiguous'],1)
        self.assertFalse(r['intervals'])

    def test_invalid_envelope(self):
        for p in (self.packet()[:-1],self.packet()+b'0',self.packet()[:8]+bytes(50)):
            with self.assertRaises(ValueError):
                e6.parse_payload(p,1)
        with self.assertRaises(ValueError):
            e6.parse_payload(self.packet(),2)

    def test_fail_status(self):
        for stage in (0,1,16,30,64):
            r=e6.parse_payload(self.packet()[:8]+struct.pack('<H',stage),1)
            self.assertFalse(r['valid'])
        with self.assertRaises(ValueError):
            e6.parse_payload(self.packet()[:8]+b'\x11\0',1)

    def test_paired_counter_rollover(self):
        def sample(t,a,b):
            return dict(stage='status',t=t,ns=a,nr=b,state=6,lead=35,timer=125)
        r=summarize([sample(0,65535,65534),sample(.25,1999,1998)])
        self.assertEqual(r['status']['spi_hz'],8000)
        self.assertEqual(r['status']['counter_delta'],0)
        with self.assertRaises(ValueError):
            summarize([sample(0,1,1),sample(9,2,2)])


class LinkTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)/'trace-20261226T010000000Z-wired-8000'
        self.folder.mkdir()
        self.meta=self.folder/'meta.txt'
        self.meta.write_text('schema=ORCUS-host-batch-v1\nmode=wired\nstatus=complete\nforeground=True\nseconds=10\nqpc_frequency=1000000\ntarget_pid=0042\nbatch_count=2\n')
        (self.folder/'host-batches.csv').write_text('start_ticks,events,nonzero_motion\n1,1,1\n126,2,2\n')

    def test_removal_separation(self):
        event=dict(pid='0036',utc='2026-12-26T01:00:04+00:00')
        self.assertTrue(trace_audit(self.folder,[event])['eligible'])
        event['pid']='0042'
        self.assertFalse(trace_audit(self.folder,[event])['eligible'])
        event['utc']='2026-12-26T01:00:10+00:00'
        self.assertTrue(trace_audit(self.folder,[event])['eligible'])

    def test_interruption(self):
        self.assertEqual(read(self.folder)['dispatch_intervals']['median_us'],125)
        (self.folder/'connection.json').write_text(json.dumps(dict(continuous=False)))
        self.assertFalse(trace_audit(self.folder,[])['eligible'])
        with self.assertRaises(ValueError):
            read(self.folder)

    def test_empty_or_background(self):
        for key in ('batch_count=0','foreground=False','status=canceled'):
            initial=self.meta.read_text()
            self.meta.write_text(initial+key+'\n')
            self.assertFalse(trace_audit(self.folder,[])['eligible'])
            with self.assertRaises(ValueError):
                read(self.folder)
            self.meta.write_text(initial)

    def test_usb_return_between_checks(self):
        r=audit_presence([dict(at=f'2026-12-26T09:17:0{i}',mouse=dict(status='OK',arrival=str(i))) for i in range(2)])
        self.assertEqual(len(r['mouse']['arrival_changes']),1)
        self.assertEqual(r['mouse']['not_ready'],0)
        self.assertEqual(r['receiver']['not_ready'],2)
