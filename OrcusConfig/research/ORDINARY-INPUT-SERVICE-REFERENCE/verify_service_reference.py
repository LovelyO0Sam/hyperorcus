"""Three integrated ordinary causal regressions. No hardware or driver."""
import json,struct
from service_reference import OrdinaryInputService,AcceptedEightByte,OrdinaryEvent,Opportunity,Token,Intake as I,Submit as S,ServiceResult as R

def raw(b,w,x,y):return struct.pack('<BbhhBB',b,w,x,y,0,0)
def ev(q,i,kind,**kw):return OrdinaryEvent(q.epoch,i,kind,**kw)
def opp(q,n,ready=True,**kw):return Opportunity(kw.get('epoch',q.epoch),kw.get('generation',q.generation),n,kw.get('kind',q.kind),ready)
def opportunity(q,n,t,ready=True,outcome=S.ACCEPTED,**kw):return q.service(opp(q,n,ready,**kw),t,outcome)
def set_rate(q,hz,t,**kw):return q.change_rate(hz,epoch=kw.get('epoch',q.epoch),generation=kw.get('generation',q.generation),confirmed=kw.get('confirmed',True),t=t)
def payloads(q):return [r.payload for r in q.owner.transport.completed]
def head(q):return q.owner.transport.queue[0].payload
def current(q):assert q.current_token is not None;return q.current_token

def idle_wheel_rate_failure_buttons():
    """Zero sensor callbacks required. Rate generation expires old credits,
    signed relative data and buttons are one FIFO, rejection doesn't transfer
    terminal ownership; explicit retry after correct slots only."""
    q=OrdinaryInputService(8000,capacity=3)
    old_gen=q.generation
    assert opportunity(q,0,1)==R.CREDIT
    w=ev(q,0,'wheel',wheel=1);assert q.intake(w,2,S.REJECTED)==I.ACCEPTED
    assert head(q)==raw(0,1,0,0) and q.current_token is None and q.snapshot()['attempt_total']==1
    rejected=q.owner.transport.notices[-1].token
    assert q.intake(w,2)==I.DUPLICATE
    assert set_rate(q,4000,3) and q.generation==old_gen+1
    assert not set_rate(q,8000,4,generation=old_gen)
    r=AcceptedEightByte(q.epoch,1,raw(1,-128,32767,-32768)[:6]+bytes([2,3]));assert q.intake(r,5)==I.ACCEPTED and q.owner.buttons==1
    release=ev(q,2,'buttons',buttons=0);assert q.intake(release,6)==I.ACCEPTED and q.owner.buttons==0
    retained=ev(q,3,'wheel',wheel=-1);assert q.intake(retained,7)==I.BACKPRESSURE
    assert q.intake(ev(q,3,'wheel',wheel=1),7)==I.CONFLICT
    assert q.intake(ev(q,4,'motion',x=1,y=-1),7)==I.ORDER
    assert opportunity(q,1,8,generation=old_gen,kind='qualified_direct_ready')==R.IGNORED
    assert opportunity(q,0,9)==R.DIVIDED and q.slot==1
    # Idempotent rate change and duplicated slot cannot consume/rephase.
    assert not set_rate(q,4000,10) and q.slot==1
    assert opportunity(q,0,10)==R.IGNORED and q.slot==1
    assert opportunity(q,1,11,ready=False)==R.UNREADY and q.slot==0
    assert opportunity(q,2,12)==R.DIVIDED
    assert opportunity(q,3,13)==R.ATTEMPT;first_retry=current(q)
    assert first_retry.report==rejected.report and first_retry.epoch==rejected.epoch and first_retry.attempt!=rejected.attempt
    assert q.owner.transport.notices[-1].payload==raw(0,1,0,0)
    assert not q.terminal(rejected,'delivered',14) and current(q)==first_retry
    assert q.terminal(first_retry,'not-delivered',15) and head(q)==raw(0,1,0,0)
    assert opportunity(q,4,16)==R.DIVIDED and opportunity(q,5,17)==R.ATTEMPT
    second=current(q);assert second.report==first_retry.report and second.attempt!=first_retry.attempt
    assert not q.terminal(first_retry,'delivered',17) and q.terminal(second,'delivered',18)
    assert q.intake(retained,19)==I.ACCEPTED
    # Report accepted with exact bytes, including signed -128; composite
    # raw button/XY/wheel is NOT additionally offered as originating events.
    for s,t,p in ((6,20,r.payload),(8,24,raw(0,0,0,0)),(10,28,raw(0,-1,0,0))):
        assert opportunity(q,s,t)==R.DIVIDED
        assert opportunity(q,s+1,t+1)==R.ATTEMPT and q.owner.transport.notices[-1].payload==p
        assert q.terminal(current(q),'delivered',t+2)
    assert q.intake(ev(q,4,'motion',x=0,y=0),31)==I.ACCEPTED
    assert q.intake(ev(q,5,'buttons',buttons=0),31)==I.ACCEPTED
    assert payloads(q)==[raw(0,1,0,0),r.payload,raw(0,0,0,0),raw(0,-1,0,0)]
    assert q.delivered_count==4 and q.snapshot()['attempt_total']==6 and not q.owner.transport.queue
    return dict(name='idle-wheel-rate-change-rejection-retry-raw-button-order-bounded-ingress',end=q.snapshot(),expected_deliveries=[b.hex()for b in payloads(q)])

def old_epoch_and_direct_credit():
    """Previously accepted zero report remains exact. Old terminal/ready
    across a clean lifecycle boundary can't consume new report; a withdrawn
    one direct-ready credit cannot be reused by later source input."""
    q=OrdinaryInputService(8000,capacity=2)
    base=raw(0,0,0,0)
    assert opportunity(q,0,1)==R.CREDIT
    old=AcceptedEightByte(q.epoch,0,base);assert q.intake(old,2)==I.ACCEPTED
    token_old=current(q);old_gen=q.generation;old_epoch=q.epoch
    assert q.begin_transition(3,source_quiescent=True)
    assert not q.finish_transition(2,4,source_quiescent=True,authoritative_neutral=True)
    assert q.terminal(token_old,'delivered',5)
    assert q.finish_transition(2,6,source_quiescent=True,authoritative_neutral=True)
    assert q.epoch==2 and q.generation==old_gen+1
    assert opportunity(q,1,7,epoch=old_epoch,generation=old_gen)==R.IGNORED
    assert q.intake(old,7)==I.STALE
    assert opportunity(q,0,8)==R.CREDIT
    new=AcceptedEightByte(q.epoch,0,base);assert q.intake(new,9)==I.ACCEPTED
    token_new=current(q)
    assert not q.terminal(token_old,'delivered',10) and current(q)==token_new
    assert not q.terminal(Token(old_epoch,token_new.report,token_new.attempt),'delivered',10)
    assert q.terminal(token_new,'delivered',11)
    assert opportunity(q,1,12)==R.CREDIT and opportunity(q,2,13,ready=False)==R.UNREADY
    assert q.intake(ev(q,1,'wheel',wheel=1),14)==I.ACCEPTED and q.current_token is None
    assert opportunity(q,1,15)==R.IGNORED
    assert opportunity(q,3,16)==R.ATTEMPT and q.terminal(current(q),'delivered',17)
    assert payloads(q)==[base,base,raw(0,1,0,0)]and q.delivered_count==3
    return dict(name='clean-lifecycle-old-epoch-terminal-and-direct-credit-revocation',end=q.snapshot())

def ambiguous_and_abrupt():
    """Qualified low-rate due event cannot bank credit while empty; ambiguous
    acceptance survives rate change. Explicit exact terminal may resolve it,
    then a new ready attempts. Abrupt retained reports never auto-replay or
    silently disappear; bounded trace not same as bounded payload queue."""
    q=OrdinaryInputService(4000,capacity=2,diagnostic_capacity=2)
    assert opportunity(q,0,1)==R.DIVIDED and opportunity(q,1,2)==R.EMPTY
    assert q.intake(ev(q,0,'wheel',wheel=-1),3)==I.ACCEPTED and q.current_token is None
    assert opportunity(q,2,4)==R.DIVIDED and opportunity(q,3,5,outcome=S.UNKNOWN)==R.ATTEMPT
    unknown=current(q);gen=q.generation
    assert q.snapshot()['terminal_unknown']
    assert set_rate(q,8000,6) and current(q)==unknown
    assert opportunity(q,4,7,generation=gen,kind='qualified_software_slot')==R.IGNORED
    assert opportunity(q,0,8)==R.BUSY and not q.terminal(Token(q.epoch,unknown.report,unknown.attempt+1),'delivered',9)
    assert not q.terminal(unknown,'unknown',10) and q.snapshot()['terminal_unknown']
    assert q.terminal(unknown,'not-delivered',11) and q.current_token is None and head(q)==raw(0,-1,0,0)
    # No ready credit inherited from the terminal or ambiguous generation.
    assert opportunity(q,0,12)==R.IGNORED and opportunity(q,1,13)==R.ATTEMPT
    token=current(q);assert token!=unknown and not q.terminal(unknown,'delivered',14)
    assert q.terminal(token,'delivered',15)
    # Another pair in the same epoch, now demonstrate abrupt interruption.
    assert opportunity(q,2,16)==R.CREDIT
    assert q.intake(ev(q,1,'wheel',wheel=1),17)==I.ACCEPTED;old=current(q)
    assert q.intake(ev(q,2,'wheel',wheel=-1),18)==I.ACCEPTED
    q.interrupt(19)
    assert not q.finish_transition(2,20,source_quiescent=True,authoritative_neutral=True)
    assert opportunity(q,3,21)==R.IGNORED
    assert q.terminal(old,'delivered',22)
    assert not q.finish_transition(2,23,source_quiescent=True,authoritative_neutral=True)
    assert q.snapshot()['active'] is False and q.current_token is None
    assert head(q)==raw(0,-1,0,0) and q.snapshot()['queued_payloads']==[raw(0,-1,0,0).hex()]
    # Bounded diagnostic history: older attempt entries can roll off while
    # the separate cumulative count and retained data owner remain exact.
    assert len(q.owner.transport.notices)==2 and q.snapshot()['attempt_total']==3 and q.delivered_count==2
    return dict(name='ambiguous-acceptance-rate-generation-recovery-abrupt-refusal-bounded-trace',end=q.snapshot(),retained_unresolved_source='one old queued report; no automatic abandonment/replay')

def main():
    a=[idle_wheel_rate_failure_buttons(),old_epoch_and_direct_credit(),ambiguous_and_abrupt()]
    # Existing independent cadence remains owner Reference; not a second
    # scheduler, no extra simulation sweep. One late marker cannot generate
    # extra actual wheel work or authorize a send.
    q=OrdinaryInputService();assert q.tick('wheel',350) and q.owner.transport.tick_miss['wheel']==2
    assert q.phase_hint(q.epoch,1,351,351) and q.snapshot()['attempt_total']==0
    print(json.dumps(dict(model_only=True,device_adapter_present=False,one_owner_queue=True,event_api_only=True,case_count=len(a),cases=a,small_independent_cadence_check=True,hardware_latency_measured=False),indent=2))
if __name__=='__main__':main()

