import unittest
from phase_observe import analyze


def row(time, event, id='', target='', slot='', epoch='run1', clock='scope'):
    return dict(time_us=str(time), event=event, sample_id=id,
                target_slot=str(target), slot=str(slot), epoch=epoch, clock_id=clock)


def run(rows, mode='wired'):
    return analyze(sorted(rows, key=lambda r: float(r['time_us'])), mode, common_clock=True)


def wired(id, start, target=''):
    return [row(start, 'spi_start', id, target),
            row(start+8, 'spi_end', id),
            row(start+14, 'usb_submit', id),
            row(start+20, 'usb_report', id)]


class ObservationTests(unittest.TestCase):
    def test_exact_wired_report_with_target_slot(self):
        rows = wired('a', 110, 1) + [row(t,'sof',slot=i) for i,t in enumerate((0,125,250))]
        a = run(rows)
        self.assertEqual(a['outcomes'], {'complete':1})
        self.assertEqual(a['durations_us']['spi_start_to_usb_report']['median_us'], 20)
        self.assertEqual(a['durations_us']['usb_submit_before_target_sof']['median_us'], 1)
        self.assertEqual(a['target_slot_outcomes'], {'matched_target':1})
        self.assertNotIn('frame_to_usb_report',a['durations_us'])

    def test_wireless_identity_matched_not_neighbouring_time(self):
        data = [
            row(10,'spi_start','a',1),row(15,'spi_end','a'),row(16,'decode','a'),
            row(20,'rf_tx','a'),row(31,'rf_rx','a'),
            row(32,'spi_start','b',1),row(37,'spi_end','b'),
            row(40,'rf_tx','b'),row(45,'rf_rx','b'),
            row(80,'usb_submit','b'),row(132,'usb_report','b'),
            row(210,'usb_submit','a'),row(259,'usb_report','a'),
            row(0,'sof',slot=0),row(125,'sof',slot=1),
            row(250,'sof',slot=2),row(375,'sof',slot=3)]
        a=run(data,'wireless')
        self.assertEqual(a['outcomes'],{'complete':2})
        self.assertEqual(a['durations_us']['spi_start_to_usb_report']['max_us'],249)
        self.assertEqual(a['durations_us']['rf_tx_to_rf_rx']['n'],2)
        self.assertEqual(a['slot_delta_histogram'],{'0':1,'1':1})
        self.assertEqual(a['target_slot_outcomes'],{'after_target':1,'matched_target':1})

    def test_duplicate_retries_and_missing_stages_are_not_matched(self):
        a=run(wired('a',0)+[row(9,'spi_end','a')]+wired('b',25)[:-1]+wired('c',55))
        self.assertEqual(a['complete_fraction'],1/3)
        self.assertEqual(a['outcomes'],{'ambiguous':1,'incomplete':1,'complete':1})
        self.assertEqual(a['missing_required_stages'],{'usb_report':1})
        self.assertEqual(a['repeated_stages'],{'spi_end':1})
        self.assertEqual(a['durations_us']['spi_start_to_usb_report']['n'],1)

    def test_gap_target_observed_but_actual_slot_unobservable(self):
        a=run(wired('a',110,1)+[row(125,'sof',slot=1),row(375,'sof',slot=3)])
        self.assertEqual(a['target_slot_outcomes'],{'actual_slot_unknown':1})
        self.assertEqual(a['slot_delta_histogram'],{})

    def test_reused_id_in_new_epoch_and_verified_frame(self):
        a=wired('a',50)+[row(20,'frame','a')]
        b=[dict(r,epoch='run2') for r in wired('a',110)]
        out=run(a+b)
        self.assertEqual(out['outcomes'],{'complete':2})
        self.assertEqual(out['durations_us']['frame_to_usb_report']['n'],1)
        self.assertEqual(out['durations_us']['frame_to_usb_report']['max_us'],50)
        self.assertEqual(out['target_slot_outcomes'],{'target_unknown':2})

    def test_bad_clock_wrong_order_missing_id_and_wrap(self):
        with self.assertRaises(ValueError):
            analyze(wired('a',0),'wired')
        with self.assertRaises(ValueError):
            run(wired('a',0)+[row(4,'frame','a',clock='other')])
        with self.assertRaises(ValueError):
            run([row(0,'spi_start')])
        with self.assertRaises(ValueError):
            run(wired('a',10)+[row(0,'sof',slot=16383),row(125,'sof',slot=0)])
        bad=run(wired('a',20)+[row(21,'decode','a')])
        self.assertEqual(bad['outcomes'],{'misordered':1})

if __name__=='__main__':
    unittest.main()
