"""Pure model of a receiver autonomous SOF-slot lease using existing 16-bit DIAG state.
No firmware build, no device I/O. Slot count replaces valid sample count; no cross-version compatibility.
"""
from dataclasses import dataclass
import itertools,json
MAX=255
@dataclass
class Lease:
    active:bool=False
    slots:int=0
    last:int=127
    reference:bool=False
    last_sof:object=None
    index:object=None
    emitted:int=0
    def arm(self):
        if self.active: return False
        self.active=True;self.slots=0;self.last=127;self.reference=False
        self.emitted=0;return True
    def stop(self):
        self.active=False;self.reference=False
    def sof(self,t,index):
        valid=(self.last_sof is not None and 120<=t-self.last_sof<=130 and ((index-self.index)&255)==1)
        self.reference=False
        self.last_sof=t;self.index=index
        if not self.active:return
        if not valid:
            self.stop();return
        self.slots+=1
        if self.slots>=MAX:
            self.stop();return
        self.reference=True
    def packet(self,t,phase,valid=True):
        # Consume reference even on invalid/late candidate. Fail closed if no recent SOF.
        if not (self.active and self.reference):return False
        self.reference=False
        if not valid or not 0<=t-self.last_sof<=124 or not 0<=phase<=124:return False
        self.last=phase
        if self.slots%4==0:
            self.emitted+=1;return True
        return False
def test():
    n=0
    for initial,offset,mode in itertools.product((0,1,127,255), (0,1,60,124,125,1000), ("none","one","two","invalid","gaps")):
        s=Lease();s.sof(0,initial);assert s.arm()
        for i in range(1,256):
            t=i*125
            if mode=="gaps" and i==18: continue
            s.sof(t,(initial+i)&255)
            if mode not in ("none","gaps"):
                send=s.packet(t+offset,3,mode!="invalid")
                if mode=="two":assert not s.packet(t+offset,3)
                if send:assert i%4==0 and offset<=124 and mode!="invalid"
        assert not s.active and not s.reference
        assert s.slots==(17 if mode=="gaps" else 255)
        assert s.emitted==(63 if mode in ("one","two") and offset<=124 else 0)
        assert not s.packet(50000,3)
        n+=1
    # Merely stopping the USB clock cannot leave a valid RF phase reference.
    for i in range(1,255):
        s=Lease();s.sof(0,0);s.arm()
        for k in range(1,i+1):s.sof(k*125,k&255)
        assert s.active and not s.packet(i*125+5000,3)
        s.sof(i*125+10000,(i+1)&255)
        assert not s.active and not s.reference
        n+=1
    for i in range(255):
        s=Lease();s.sof(0,0);s.arm()
        for k in range(1,i+1):s.sof(k*125,k&255)
        assert not s.arm()
        s.stop();assert not s.packet(i*125+1,0)
        assert s.arm() and s.slots==0 and s.last==127
        n+=1
    print("PASS",n,"lease/fault cases; no device access")
    return dict(model_only=True,cases=n,nominal_max_us=255*125,max_valid_sof_interval_us=130,
                maximum_us_for_contiguous_sof=255*130,maximum_marker_count=63,
                no_physical_test=True,count_means="elapsed SOF slots not valid observations")
if __name__=="__main__":
    with open("lease-model.json","w") as f:json.dump(test(),f,indent=2)