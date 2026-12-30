"""Offline guard regression: no HID access or device opens in these tests."""
import unittest
from phase_gpio_live import ALLOWED,packet,decode,VERSION,CAP,REPORT

def reply(group,opcode,payload,*,status=0xa1,target=0):
    p=bytearray(REPORT);p[1]=status;p[3]=target
    p[4:7]=bytes((len(payload),group,opcode));p[7:7+len(payload)]=payload
    return bytes(p)

class LiveGuardTests(unittest.TestCase):
    def test_fixed_read_only_reports(self):
        expected={
            'version':'00000000100081',
            'caps':'000000000201960000',
            'beta':'000000000201960032',
            'gpio':'0000000001019d01',
        }
        self.assertEqual(set(ALLOWED),set(expected))
        for key,prefix in expected.items():
            p=bytes.fromhex(prefix).ljust(REPORT,b'\0')
            self.assertEqual(packet(key),p)
            self.assertEqual(packet(key)[0],0)
        with self.assertRaises(KeyError):packet('write')

    def test_success_only_for_matching_complete_response(self):
        self.assertEqual(decode('version',reply(0,0x81,VERSION)),VERSION)
        self.assertEqual(decode('caps',reply(1,0x96,CAP)),CAP)
        raw=b'\x01\0'+bytes(45)
        self.assertEqual(decode('gpio',reply(1,0x9d,raw)),raw)
        self.assertIsNone(decode('gpio',reply(1,0x96,CAP)))
        self.assertIsNone(decode('gpio',reply(1,0x9d,raw,status=0xa0)))

    def test_incorrect_length_target_and_error_stop(self):
        with self.assertRaises(IOError):decode('gpio',reply(1,0x9d,b'\x01\0'))
        with self.assertRaises(IOError):decode('gpio',reply(1,0x9d,bytes(47),target=1))
        with self.assertRaises(IOError):decode('gpio',reply(1,0x9d,bytes(47),status=0xa3))
        with self.assertRaises(IOError):decode('gpio',bytes(64))
        self.assertEqual(decode('caps',reply(1,0x96,bytes(2),status=0xa3)),b'')
        with self.assertRaises(IOError):decode('caps',reply(1,0x96,bytes(12),status=0xa3))

if __name__=='__main__':unittest.main()
