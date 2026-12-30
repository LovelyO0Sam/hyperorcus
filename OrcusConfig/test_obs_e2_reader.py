import struct
import unittest
from dataclasses import replace
from obs_e2_reader import MAGIC,OP,SCHEMA,REPLY_LENGTH,wire_packet,decode_reply,assess_raw
from phase_obs_firmware import packet
from phase_resource_audit_candidate import decode

NONCE=0x12345678
DEFAULT=(0xD,0xD,0xFF,0x6080,0xBC,0xC,0x1234,0xFFFFFFFF,0xFFFFF)

def reply(values=DEFAULT,nonce=NONCE,magic=MAGIC,schema=SCHEMA):
    p=bytes((0,OP))+struct.pack("<IHH",nonce,magic,schema)+struct.pack("<IIIIIIIII",*values)
    assert len(p)==REPLY_LENGTH
    q=bytearray(65)
    q[1]=0xA1
    q[4:7]=bytes((REPLY_LENGTH,1,0x96))
    q[7:7+REPLY_LENGTH]=p
    return q

class E2StrictTransport(unittest.TestCase):
    def test_wire_matches_verified_thumb_request(self):
        expected=bytearray(b"\0"+packet(nonce=NONCE,magic=MAGIC))
        expected[1]=0
        self.assertEqual(wire_packet(NONCE),bytes(expected))
        for invalid in (0,-1,1<<32,True):
            with self.assertRaises(ValueError):wire_packet(invalid)

    def test_exact_payload_matches_candidate(self):
        q=reply()
        d=decode_reply(NONCE,bytes(q))
        sim=decode(bytes(q[7:7+REPLY_LENGTH]),NONCE,timed=True)
        for k in ("dppic134_raw","dppic132_raw","dppic130_raw","grtc_free_mask_raw",
                  "gpio_dir","pin_cnf","p0_08_native_metadata_raw","grtc_after_read"):
            self.assertEqual(d[k],sim[k])
        self.assertEqual(d["grtc_after_read"],(1<<52)-1)
        self.assertEqual(d["raw_payload_hex"],q[7:7+REPLY_LENGTH].hex())
        self.assertFalse(d["assessment"]["live_channel_availability_verified"])
        self.assertFalse(d["assessment"]["frame_clock_verified"])

    def test_stale_and_reject(self):
        for kwargs in (dict(nonce=0),dict(magic=0xD7),dict(schema=1)):
            with self.assertRaises(IOError):decode_reply(NONCE,reply(**kwargs))
        for offset,value in ((0,1),(1,0xa2),(1,0xa3),(3,1),(4,30),(7,1),(8,0)):
            q=reply();q[offset]=value
            with self.assertRaises(IOError):decode_reply(NONCE,q)
        q=reply();q[6]=0x9d
        self.assertIsNone(decode_reply(NONCE,q))
        q=reply();q[1]=0
        self.assertIsNone(decode_reply(NONCE,q))
        with self.assertRaises(IOError):decode_reply(NONCE,reply()[:-1])

    def test_invalid_metadata_and_clock(self):
        for pos,value in ((6,0x10000),(8,0x40000000),(8,0x80000000)):
            vals=list(DEFAULT);vals[pos]=value
            with self.assertRaises(IOError):decode_reply(NONCE,reply(vals))

    def test_negative_resource_findings(self):
        for values,expected in (
            ((0xD,5,0xFF,0x6080,0xBC,0xC,0),"native_gpio_grtc_route_unavailable_in_observed_software_masks"),
            ((0xD,0xD,0xF7,0x6080,0xBC,0xC,0),"native_gpio_grtc_route_unavailable_in_observed_software_masks"),
            ((0xD,0xD,0xFF,0,0xBC,0xC,0),"no_native_grtc_free_mask_candidate"),
            ((0xD,0xD,0xFF,0xE080,0xBC,0xC,0),"initial_grtc_mask_unexpected_in_active_mode_review"),
            ((0xD,0xD,0xFF,0x6080,0x1BC,0xD,0),"pin_state_changed_stop_review"),
            ((0xD,0xD,0x100,0x6080,0xBC,0xC,0),"unexpected_mask_bits_stop_review"),
        ):
            out=assess_raw(*values)
            self.assertEqual(out["software_route_assessment"],expected)
            self.assertFalse(out["actual_permission_verified"])
        self.assertFalse(assess_raw(5,0xd,0xff,0x6080,0xbc,0xc,0)["dppic134_bit3_present"])

if __name__=="__main__":unittest.main()