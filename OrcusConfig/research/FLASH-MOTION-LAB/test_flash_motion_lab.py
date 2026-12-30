"""Reproducibility tests for FLASH-MOTION-LAB (offline only)."""
import unittest
from hexmap import Image, EXPECTED_SHA
from gppi_evidence import decode_records, derive_routes
from spi_grtc_evidence import replay_spim_init, replay_timer_init, replay_grtc_init
from capture_contract import check, Session, Lease, valid_readback


class TestFlashMotionLab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.im = Image()

    def test_stock_hash(self):
        self.assertEqual(self.im.sha256, EXPECTED_SHA)
        self.assertTrue(self.im.contains(0xE089DA4, 0xE0))

    def test_unique_dppi_channel3(self):
        rec = decode_records(self.im)
        self.assertEqual(rec['DPPIC130']['dppi_pub_channels_mask'], '0xff')
        self.assertEqual(rec['DPPIC132']['dppi_sub_channels_mask'], '0x8')
        self.assertEqual(rec['DPPIC134']['dppi_sub_channels_mask'], '0x8')
        routes = derive_routes(rec)
        self.assertEqual(routes['GPIOTE130_to_GRTC']['channels'], [3])
        self.assertEqual(routes['GPIOTE130_to_TIMER132']['channels'], [3])
        self.assertFalse(routes['SPIM130_END_to_GRTC_DPPI']['possible'])
        self.assertEqual(self.im.find_u32(0x5F9A1000), [])

    def test_stock_spim_grtc_init(self):
        spim = replay_spim_init(self.im)
        self.assertNotIn(('0x188', '0x80000003'), spim)
        self.assertIn(('0x304', '0x4'), spim)
        self.assertIn(('0x500', '0x7'), spim)
        timer = replay_timer_init(self.im)
        self.assertIn(('0x510', '0x4'), timer)
        grtc = replay_grtc_init(self.im)
        self.assertEqual(grtc['event_clear_ccs'], [7, 13, 14, 15])
        self.assertEqual(grtc['event_clear_mask'], '0xe080')

    def test_capture_contract(self):
        r = check()
        self.assertEqual(r['cases'], 544)
        self.assertFalse(r['spu_grant_proven'])
        self.assertFalse(r['exposure_semantics_proven'])
        self.assertEqual(r['mmio_accesses'], 0)

    def test_stop_frame_recovery_debt(self):
        s = Session()
        self.assertTrue(s.arm(Lease(1, 5, 3, 3, 13), True, valid_readback(),
                              {'p0_08_in_use': False}, True))
        self.assertTrue(s.on_edge(1000, 982, 1, 1, True))
        self.assertTrue(s.propose_u(26, True, True))
        res = s.stop_and_restore(True, False, 1000, 982)
        self.assertEqual(res['cancelled_pending_u'], 26)
        self.assertEqual(res['restore_debt'], 1)
        self.assertTrue(res['quarantine'])
        # Quarantined session cannot be re-armed without an explicit reset.
        self.assertFalse(s.arm(Lease(2, 5, 3, 3, 13), True, valid_readback(),
                               {'p0_08_in_use': False}, True))


if __name__ == '__main__':
    unittest.main(verbosity=2)
