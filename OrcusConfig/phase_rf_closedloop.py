"""Native instruction-in-the-loop RF phase experiment, no firmware output.

Host Python models the missing receiver ACK-owner logic and phase observation.
Actual stock/beta10 Thumb builders, sequence branches and mouse compare writes
are executed in Unicorn. This is NOT a live firmware servo.
"""
import hashlib,json,random,statistics,sys
from pathlib import Path
from phase_servo import RFServo,wrap
from phase_stock_probe import mapped

ROOT=Path(__file__).resolve().parent
R_TIMER=0x53028000
RX_STATE=0x23004260
PACKET=0x23020000
RX_ACK=0x230043A9
QUEUE=0x23007AFC+640
PENDING=0x2300456B
CORRECTION=0x2300456A
R_SEQ=0x23004446
M_SEQ=0x23007BF2


class NativeHarness:
    def __init__(self,rx,mouse,receiver,sensor,Arm):
        self.d=Arm(rx,layout=receiver.LAYOUT)
        self.m=Arm(mouse,layout=sensor.LAYOUT)
        self.start=mapped(0x0E0C5460,receiver.LAYOUT.copies)
        self.d.ends.add(mapped(0x0E0C5498,receiver.LAYOUT.copies))
        self.pop=mapped(0x0E0C5BBC,receiver.LAYOUT.copies)
        self.apply=mapped(0x0E08C158,sensor.COPIES)
        self.restore=mapped(0x0E08C9FA,sensor.COPIES)
        self.m.ends.update([mapped(0x0E08C1C6,sensor.COPIES),
                            mapped(0x0E08C99A,sensor.COPIES)])
        self.m.uc.mem_map(R_TIMER,4096)
        self.m.put32(R_TIMER+0x54c,125)
        self.m.uc.mem_write(0x23007D08,(125).to_bytes(2,'little'))
        self.m.uc.mem_write(0x23007D00,b'\x01')
        self.m.uc.mem_write(M_SEQ,b'\0')
        self.d.uc.mem_write(R_SEQ,b'\0\0')
        self.d.uc.mem_write(QUEUE,b'\0\x01\0\0\x19')
        self.d.uc.mem_write(PENDING,b'\0')
        self.owner=None
        self.applies=0

    def close(self):
        self.d.close();self.m.close()

    def enqueue_ordinary(self):
        # One queued record in the stock ring. Data size/bytes are synthetic.
        self.d.uc.mem_write(QUEUE,bytes([0,0,1,0,25]))
        self.d.uc.mem_write(QUEUE+12,b'\x05\x12\x34\x56\x78')

    def exchange(self,*,proposal=None,deliver=True,owner_guard=True):
        d,m=self.d,self.m
        peer=m.byte(M_SEQ)
        old=d.byte(R_SEQ)
        acknowledged=None
        skip_pop=False
        if owner_guard and self.owner is not None and peer==self.owner[1]^1:
            # *** Model-only missing producer policy. *** Confirmed peer
            # sequence belongs to a known outstanding correction, not data.
            # Clear correction before next ACK and do not pop unrelated data.
            acknowledged=self.owner[0]
            self.owner=None
            d.uc.mem_write(PENDING,b'\0')
            skip_pop=True
        if proposal is not None:
            if not 1<=proposal.stretch_us<=RFServo.MAX_STRETCH:
                raise ValueError('Outside model-only correction limit')
            if self.owner is not None or not d.byte(QUEUE+1):
                raise ValueError('Do not preempt an outstanding correction/ordinary data')
            # If the peer has acknowledged the previous sequence, native
            # branch flips it before the new ACK. Otherwise keep this ID.
            self.owner=(proposal.id,peer)
            d.uc.mem_write(CORRECTION,bytes([proposal.stretch_us,1]))
        if skip_pop:
            d.stub(self.pop,value=0)
        try:
            d.setreg('r2',peer<<1);d.setreg('r4',RX_STATE)
            d.setreg('r5',0);d.setreg('r8',0x23004447)
            d.run(self.start)
        finally:
            if skip_pop:d.stubs.pop(self.pop,None)
        header=d.byte(RX_STATE+0x14a)
        payload=bytes(d.uc.mem_read(RX_ACK,4))
        applied=0
        if deliver:
            m.uc.mem_write(PACKET+0x147,bytes([header,payload[2],payload[3]]))
            m.setreg('r4',PACKET)
            m.run(self.apply)
            applied=m.u32(R_TIMER+0x54c)-125
            if applied:
                self.applies+=1
            m.run(self.restore)
            assert m.u32(R_TIMER+0x54c)==125
        return dict(applied=applied,acknowledged=acknowledged,kind=payload[2],
                    pending=d.byte(PENDING),queue_read=d.byte(QUEUE+3),
                    queue_empty=d.byte(QUEUE+1))


def exercise(rx,mouse,receiver,sensor,Arm):
    from phase_servo import Proposal
    # Expose what would happen if someone simply enables the dormant field:
    # stock ACK builder repeats the command after sequence changes and pops
    # the ordinary queue even though AA overrode that payload.
    h=NativeHarness(rx,mouse,receiver,sensor,Arm)
    try:
        h.enqueue_ordinary()
        h.d.uc.mem_write(CORRECTION,b'\x05\x01')
        one=h.exchange(owner_guard=False)
        two=h.exchange(owner_guard=False)
        assert one['applied']==two['applied']==5
        assert one['queue_read']==0 and two['queue_read']==1 and two['queue_empty']==1
        assert two['pending']==1
    finally:h.close()

    # Host-modeled ownership: ordinary queue may fill while correction ACK is
    # outstanding. Confirmation must not pop it; correction is exactly once.
    h=NativeHarness(rx,mouse,receiver,sensor,Arm)
    try:
        p=Proposal('one',1,0,3)
        first=h.exchange(proposal=p,deliver=False)
        h.enqueue_ordinary()
        retry=h.exchange(deliver=True)
        ack=h.exchange(deliver=False)
        assert first['applied']==0 and retry['applied']==3
        assert ack['acknowledged']==p.id and ack['pending']==0
        assert ack['queue_read']==0 and ack['queue_empty']==0 and ack['kind']!=0xaa
        assert h.applies==1
    finally:h.close()

    results=[]
    for seed in range(3):
        h=NativeHarness(rx,mouse,receiver,sensor,Arm)
        try:
            servo=RFServo(40);servo.arm('run',verified_reference=True)
            rng=random.Random(seed);phase=34.0;p=None;errors=[]
            for i in range(4000):
                # Drop some outgoing ACKs, including some correction packets.
                # Peer sequence dedup handles a repeated outstanding packet;
                # producer must not replay it with a new sequence on confirm.
                native=h.exchange(proposal=p,deliver=(i%37!=0))
                p=None
                phase=(phase-.025+native['applied'])%125
                if native['acknowledged'] is not None:
                    assert servo.acknowledge('run',native['acknowledged'],i,applied=True)
                observed=(phase+rng.uniform(-.4,.4)+(12 if i%251==0 else 0))%125
                p=servo.observe('run',i,None if i%19==0 else observed)
                if i>=300:errors.append(abs(wrap(phase-40)))
            assert servo.enabled
            assert h.applies>=servo.stats['applied'] and h.applies-servo.stats['applied']<=1
            p99=sorted(errors)[int(.99*len(errors))]
            assert p99<=3.0
            results.append(dict(seed=seed,p99_phase_error_us=round(p99,3),
                                mean_absolute_phase_error_us=round(statistics.fmean(errors),3),
                                actual_emulated_stretches=h.applies,
                                confirmed_stretches=servo.stats['applied']))
        finally:h.close()
    return dict(stock_pending_reapplies_and_consumes_unsent_queue=True,
                model_owner_preserves_queue_and_exact_once_in_example=True,
                synthetic_drift_ppm=-200,synthetic_results=results)


def main():
    sys.path.insert(0,str(ROOT/'bin/source'))
    from ORCUS import build,target,receiver,sensor
    from superlamzu.hexfile import Image
    from superlamzu.emulation import Arm
    assert target.RELEASE=='ZERO-beta10'
    manifest=json.loads((ROOT/'release/beta10/installers.json').read_text(encoding='utf8'))
    im={}
    for role in ('mouse','receiver_cpurad'):
        p=build.OUTPUT/build.FILENAMES[role]
        assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest['firmware'][role]['sha256']
        im[role]=Image(p)
    print(json.dumps(exercise(im['receiver_cpurad'],im['mouse'],receiver,sensor,Arm),indent=2))
if __name__=='__main__':main()
