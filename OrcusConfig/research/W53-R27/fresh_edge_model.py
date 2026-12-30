"""Offline-only per-edge voting contract. No real device access or MMIO.
Each edge is identified with a lease generation and independent edge sequence.
"""
from dataclasses import dataclass
from itertools import product

@dataclass
class FreshEdge:
    lease: int
    last_seq: int|None=None
    last_stamp: int|None=None
    streak: int=0
    correction_debt: bool=False
    def observe(self, lease, seq, stamp, now, frozen, count, grant):
        # Separate recovery from feedback: a revoked or duplicate sample never
        # clears the debt to restore the previous nominal sensor setting.
        if not grant or lease!=self.lease or not frozen or count!=1:
            self.streak=0
            return False
        if not (0<=stamp<2**52 and 0<=now<2**52 and 0<=seq<2**32):
            self.streak=0
            return False
        age=(now-stamp)%(2**52)
        if age>=125:
            self.streak=0
            return False
        if self.last_seq is not None:
            ds=(seq-self.last_seq)%(2**32)
            dt=(stamp-self.last_stamp)%(2**52)
            if not 0<ds<2**31 or not 0<dt<2**51:
                self.streak=0
                return False
        self.last_seq,self.last_stamp=seq,stamp
        self.streak=min(8,self.streak+1)
        return True

def check():
    valid=invalid=0
    for now, start_seq, debt in product((18,2**32+3,2**52-1),(0,2**32-1),(False,True)):
        prior=(now-18)%(2**52)
        for kind in ('next','duplicate','rewind','oldstamp','future','old','replaced','lost','double','unfrozen','revoked'):
            g=FreshEdge(1,correction_debt=debt)
            assert g.observe(1,start_seq,prior,now,True,1,True)
            nxt=(now+125)%(2**52)
            seq=(start_seq+(-1 if kind=='rewind' else 0 if kind=='duplicate' else 1))%(2**32)
            stamp=prior if kind in ('duplicate','oldstamp') else (nxt+1 if kind=='future' else nxt-125 if kind=='old' else nxt-18)%(2**52)
            a=g.observe(2 if kind=='replaced' else 1,seq,stamp,nxt,kind!='unfrozen',0 if kind=='lost' else 2 if kind=='double' else 1,kind!='revoked')
            assert a==(kind=='next') and g.correction_debt==debt,(kind,now,seq,a)
            assert g.streak==(2 if a else 0)
            valid+=int(a);invalid+=int(not a)
    return dict(valid=valid,rejected=invalid,hardware_tested=False)

if __name__=='__main__':print(check())
