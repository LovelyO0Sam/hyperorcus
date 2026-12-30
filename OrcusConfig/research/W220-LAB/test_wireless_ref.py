"""W213 wireless ref208: tolerate lost 4-SOF R41 ACK groups without seeding."""
from test_loop import *
from firmware import M

def ref_state(m):
    # page 7: w[3]=HW+20 (event), w[4]=HW+24 (reference), w[5]=HW+36 (seq/source/phase)
    w=struct.unpack_from('<12I',call(m,getpkt(7)),16)
    return dict(event=m.u32(HW+20),ref=m.u32(HW+24),seq=m.byte(HW+36),
                source=m.byte(HW+37),valid=m.byte(HW+38),page_ref=w[4],
                page_meta=w[5])

def feed(m,t,seq,phase=4):
    ack(m,t,bytes([5,0,168,225,phase,seq]))
    return ref_state(m)

# Seed from wired/wireless transport transition, then a clean 4-SOF stream.
with device(1) as m:
    s=feed(m,1000,4)
    assert (s['seq'],s['source'],s['valid'])==(4,2,0),s
    s=feed(m,1500,8)
    assert (s['seq'],s['source'],s['valid'])==(8,2,2) and s['ref']==1496,s
    assert frame(m,1537)==1991 and m.byte(HW+39)==41  # phase 4 shifts the age by 4 us
    # Missing 1, 2 and 3 consecutive 4-SOF ACK groups must keep the reference.
    for n,t,seq in [(1,2000,12),(2,3000,20),(3,4500,32)]:
        s=feed(m,t,seq)
        assert s['valid']==2 and s['seq']==seq and s['ref']==t-4,(n,s)
        assert frame(m,t+37)==1991,(n,m.byte(HW+39),m.u32(TIMER+0x548))
    assert m.u32(HW+40)>0 and m.u32(HW+42)==0

# W220: RADIO_STATE byte 0 has no proven link meaning (only +1/+2 are the
# link gates verified in previous receiver firmware). A live mouse may leave
# byte 0 zero; ACK references must still publish in that case.
with device(1) as m:
    m.uc.mem_write(M.RADIO_STATE, b'\x00')
    s=feed(m,1000,4)
    assert (s['seq'],s['source'],s['valid'])==(4,2,0),s
    s=feed(m,1500,8)
    assert s['valid']==2 and s['ref']==1496 and s['page_meta']==0x00020208,s

# Sequence rollover across 255->0 remains a valid 4*n step.
with device(1) as m:
    feed(m,1000,240)
    for t,seq in [(1500,244),(2000,248),(2500,252),(3000,0),(3500,4)]:
        s=feed(m,t,seq)
        assert s['valid']==2 and s['seq']==seq and s['ref']==t-4,(seq,s)

# Invalid cadence / sequence deltas must seed, never publish a stale reference.
with device(1) as m:
    feed(m,1000,4)
    for t,seq in [(1500,6),(1500,5),(1500,12),(2500,8),(1500,16),(1500,4)]:
        s=feed(m,t,seq)
        assert s['valid']==0,(t,seq,s)
    # Re-sync on a valid 4-SOF step.
    s=feed(m,2000,8)
    assert s['valid']==2 and s['ref']==1996,s

# Wired 125 us SOF cadence stays unchanged (no 4*n / 500*n rule applied).
with device(0) as m:
    sof(m,875);s=ref_state(m)
    assert s['source']==1 and s['valid']==0,s
    sof(m,1000);s=ref_state(m)
    assert s['source']==1 and s['valid']==1 and s['ref']==1000,s
    sof(m,1125);s=ref_state(m)
    assert s['source']==1 and s['valid']==1 and s['ref']==1125,s

print('PASS wireless 4*n ACK-loss tolerance, rollover, cadence rejection, wired SOF cadence')
# Short retransmission must neither consume nor recreate a sample.
for base in (1000,2**32-550):
 for dt in (0,1,124,249):
    with device(1) as m:
        feed(m,base,252)
        pending=feed(m,base+500,0)
        assert pending['valid']==2
        assert feed(m,base+500+dt,0,100)==pending
        assert feed(m,base+1000,4)['valid']==2
        assert frame(m,base+1037)==1991
        assert feed(m,base+1040,4)['valid']==0
        assert feed(m,base+1500,8)['valid']==2
        assert feed(m,base+1750,8)['valid']==0
print('PASS W220 pending and consumed duplicates, rollover, reseed boundary')
