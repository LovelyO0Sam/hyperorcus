import struct
import unittest
from phase_resource_audit_candidate import MAGIC,SCHEMA,decode
from phase_obs_firmware import OP,FLAGS

NONCE=0x12345678

def envelope(nonce=NONCE,magic=MAGIC,schema=SCHEMA):
    return bytes((0,OP))+struct.pack("<IHH",nonce,magic,schema)

class ResourceAuditWire(unittest.TestCase):
    def test_raw_resource_state_is_never_permission(self):
        p=envelope()+struct.pack("<IIIIIII",0xD,5,0xF7,0x6080,0xBC,0xC,0x1234)
        d=decode(p,NONCE)
        self.assertEqual(d["grtc_free_mask_raw"],0x6080)
        self.assertEqual(d["p0_08_native_metadata_raw"],0x1234)
        for flag in ("atomic_snapshot","actual_channel_available","mmio_permission_verified","frame_clock_verified"):
            self.assertFalse(d[flag])
    def test_length_magic_nonce_schema_must_match(self):
        body=bytes(28)
        for bad in (envelope(nonce=0)+body,envelope(magic=0)+body,
                    envelope(schema=0)+body,envelope()+body[:-1],envelope()+body+b"\\0"):
            with self.assertRaises(ValueError):decode(bad,NONCE)
    def test_metadata_halfword(self):
        p=envelope()+struct.pack("<IIIIIII",0,0,0,0,0,0,0x10000)
        with self.assertRaises(ValueError):decode(p,NONCE)
    def test_timed_is_context_not_edge(self):
        p=envelope()+bytes(28)+struct.pack("<II",0xffffffff,0xfffff)
        d=decode(p,NONCE,timed=True)
        self.assertEqual(d["grtc_after_read"],(1<<52)-1)
        self.assertTrue(d["grtc_after_is_not_edge_timestamp"])
        self.assertFalse(d["frame_clock_verified"])
        with self.assertRaises(ValueError):decode(p,NONCE)
        for flags in (1<<30,1<<31,FLAGS):
            q=envelope()+bytes(28)+struct.pack("<II",0,flags)
            with self.assertRaises(ValueError):decode(q,NONCE,timed=True)
    def test_dual_decoder_preserves_legacy_bracket(self):
        p=envelope()+struct.pack("<IIIII",1,1<<20,2,0xBC,0xC)+struct.pack("<IIIII",0xD,5,0xF7,0x6080,0x1234)
        d=decode(p,NONCE,dual=True)
        self.assertEqual(d["gpio_dir"],0xBC)
        self.assertEqual(d["pin_cnf"],0xC)
        self.assertFalse(d["frame_clock_verified"])

if __name__=="__main__":unittest.main()
