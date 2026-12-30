import struct,unittest
from phase_obs_firmware import MAGIC,OP,REPLY_LENGTH,HIGH_MASK,parse_payload,packet
from obs_e1_reader import wire_packet,decode_reply

def reply(nonce,lo=3,hi=4,last=9,level=1,direction=0,cnf=0):
    payload=bytes((0,OP))+struct.pack('<IHHIIIII',nonce,MAGIC,1,lo,hi|(level<<20),last,direction,cnf)
    assert len(payload)==REPLY_LENGTH
    raw=bytearray(65);raw[1]=0xa1;raw[4:7]=bytes((REPLY_LENGTH,1,0x96))
    raw[7:7+len(payload)]=payload
    return bytes(raw)

class ObservationWireTests(unittest.TestCase):
    def test_exact_manual_read_format(self):
        q=wire_packet(0x12345678)
        self.assertEqual(q[:15],bytes.fromhex('00000000080196003378563412d700'))
        self.assertEqual(len(q),65)
    def test_wrap_and_direction(self):
        r=reply(7,0xffffffff,HIGH_MASK,1,0,1<<8,3)
        v=decode_reply(7,r)
        self.assertEqual(v['after'],1);self.assertEqual(v['width_ticks'],2)
        self.assertFalse(v['possible_input']);self.assertFalse(v['input_connected'])
    def test_nonce_width_reserved_bits_strict(self):
        with self.assertRaises(ValueError):decode_reply(8,reply(7))
        with self.assertRaises(ValueError):decode_reply(7,reply(7,last=12))
        with self.assertRaises(ValueError):decode_reply(7,reply(7,hi=0x200000))
        p=bytearray(reply(7));p[1]=0xa2
        with self.assertRaises(IOError):decode_reply(7,bytes(p))
        p=bytearray(reply(7));p[4]=12
        with self.assertRaises(IOError):decode_reply(7,bytes(p))
