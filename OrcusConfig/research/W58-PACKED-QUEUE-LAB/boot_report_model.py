"""Version-only offline parser for the exact public NCS 3.1 boot-report format.
No transport, address probing, or reading of context/random data.
"""
import struct
MAGIC=0x4d69546f
def parse_header(header):
    # Only the magic and the four version bytes are accepted.
    if type(header)!=bytes or len(header)!=8:return None
    magic,seq,patch,minor,major=struct.unpack('<IBBBB',header)
    if magic!=MAGIC or not 1<=seq<=126 or major==0:return None
    return (major,minor,patch,seq)
def known_read_service(header):
    v=parse_header(header)
    return bool(v and v[:3]>=(23,3,0)) # documented version prerequisite, NOT authorization
def check():
    def fixture(seq,patch,minor,major,magic=MAGIC):
        return struct.pack('<IBBBB',magic,seq,patch,minor,major)
    assert parse_header(fixture(14,0,2,22))==(22,2,0,14)
    assert not known_read_service(fixture(14,0,2,22))
    assert not known_read_service(fixture(25,1,2,23))
    assert known_read_service(fixture(26,0,3,23))
    for wrong in (b'',b'0'*8,b'0'*9,fixture(0,0,3,23),fixture(127,0,3,23),fixture(26,0,3,0),fixture(26,0,3,23,0)):
        assert parse_header(wrong) is None and not known_read_service(wrong)
    for seq in range(256):assert (parse_header(fixture(seq,0,3,23)) is not None)==(1<=seq<=126)
    return {'sequence_values':256,'invalid_headers':7,'physical_query':False,'permission_verified':False}
if __name__=='__main__':print(check())
