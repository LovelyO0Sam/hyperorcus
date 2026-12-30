"""Host-only evidence comparator, not a controller or firmware patch.
Identities here must come from trusted, complete, same-run *software* trace.
The model cannot create actual firmware event IDs, prove optical exposure, or
prove that a hardware frame label was atomically sampled by the original IRQ.
"""
from dataclasses import dataclass
CLOCK=1<<52
LABEL=1<<14
@dataclass(frozen=True)
class Marker:
 epoch:int
 sequence:int
 label:int
 time:int
 coherent:bool=True
 flags_clear:bool=True
 def key(self):return self.epoch,self.sequence,self.label

def age(now,then):return (now-then)%CLOCK

def old_age_valid(marker,now):
 # W74 observed software mailbox predicate only, not the physical timer API.
 return marker.coherent and marker.flags_clear and marker.sequence!=0 and marker.sequence%2==0 and 0<=marker.time<CLOCK and 0<=now<CLOCK and age(now,marker.time)<=124

class PairEvidence:
 """Strict *interpretation* gate for complete marker and timer trace. Not
 appropriate as a drop-in circular PLL acquisition gate: two timer events can
 legitimately refer to one most recent marker while phase is settling. If
 stream completeness is unproved, classification is unknown, not paired.
 """
 def __init__(self,epoch,complete_stream):
  self.epoch=epoch;self.complete=complete_stream;self.last=None;self.pairable=False;self.used=set()
 def observe_marker(self,m):
  if (not self.complete or m.epoch!=self.epoch or not m.coherent or not m.flags_clear or
      m.sequence<=0 or m.sequence%2 or m.sequence>0xfffffffe or not 0<=m.label<LABEL or not 0<=m.time<CLOCK):
   self.last=None;self.pairable=False;return 'unknown_or_invalid'
  prev=self.last
  self.last=m;self.pairable=False
  if prev is None:return 'anchor_only'
  # No seq wrap expected in one bounded W74 lease; its sequence resets on ARM.
  if m.sequence!=prev.sequence+2:return 'sequence_gap_reanchor'
  if (m.label-prev.label)%LABEL!=1:return 'frame_label_not_adjacent_reanchor'
  dt=age(m.time,prev.time)
  if not 0<dt<CLOCK//2:return 'clock_order_unknown_reanchor'
  self.pairable=True;return 'consecutive_software_marker'
 def timer(self,m,now):
  if not self.complete:return 'unknown_stream'
  if m.epoch!=self.epoch:return 'wrong_epoch'
  if self.last!=m or not self.pairable:return 'not_adjacent_anchor'
  if not old_age_valid(m,now):return 'stale_or_incoherent'
  if m.key()in self.used:return 'marker_already_used'
  self.used.add(m.key());return 'qualified_unique_software_pair'

@dataclass(frozen=True)
class Launch:
 epoch:int
 acquisition:int|None
 marker:Marker
 time:int
@dataclass(frozen=True)
class Callback:
 epoch:int
 acquisition:int|None
 latest_marker:Marker
 time:int

def joint_acquisition(launch,cb):
 # Neither a latest mailbox age nor equality of sample values identifies a
 # transfer. A supported explicit acquisition identity and preserved launch
 # marker must have been recorded at the ordinary source; never infer these.
 if launch.acquisition is None or cb.acquisition is None:return 'unknown_acquisition_identity'
 if launch.epoch!=cb.epoch or launch.marker.epoch!=launch.epoch or cb.latest_marker.epoch!=cb.epoch:return 'wrong_epoch'
 if launch.acquisition!=cb.acquisition:return 'wrong_acquisition'
 if not old_age_valid(launch.marker,launch.time) or not old_age_valid(cb.latest_marker,cb.time):return 'unknown_or_stale_marker'
 if not 0<=launch.time<CLOCK or not 0<=cb.time<CLOCK or age(cb.time,launch.time)>=CLOCK//2:return 'clock_order_unknown'
 return 'same_acquisition_crossed_software_marker' if launch.marker.key()!=cb.latest_marker.key() else 'same_acquisition_same_software_marker'

def examples():
 # Pure mathematical, hypothetical timeline using original allowed correction
 # span: two timer ages valid against same software marker, not two frame IDs.
 before=Marker(1,2,100,875);m=Marker(1,4,101,1000)
 g=PairEvidence(1,True);assert g.observe_marker(before)=='anchor_only' and g.observe_marker(m)=='consecutive_software_marker'
 assert old_age_valid(m,1000)and old_age_valid(m,1121)
 assert g.timer(m,1000)=='qualified_unique_software_pair' and g.timer(m,1121)=='marker_already_used'
 # This is a plausible cycle acquisition phase, NOT a stock hardware trace or
 # evidence that old phase correction is necessarily harmful.
 cases=[dict(case='same_software_marker_valid_age_twice',ages=[0,121],old_eligible=2,distinct_qualified_pairs=1)]
 for label,seq,expected in [(101,6,'frame_label_not_adjacent_reanchor'),(103,6,'frame_label_not_adjacent_reanchor'),(102,8,'sequence_gap_reanchor'),(102,6,'consecutive_software_marker')]:
  x=Marker(1,seq,label,1125);a=PairEvidence(1,True);a.observe_marker(m);result=a.observe_marker(x)
  assert result==expected and old_age_valid(x,1140)
  cases.append(dict(case='fresh_timestamp_not_sufficient',label_delta=(label-m.label)%LABEL,sequence_delta=seq-m.sequence,legacy_age_eligible=True,qualification=result))
 a=PairEvidence(1,True);z=Marker(1,2,LABEL-1,CLOCK-100);y=Marker(1,4,0,25)
 assert a.observe_marker(z)=='anchor_only' and a.observe_marker(y)=='consecutive_software_marker' and a.timer(y,30)=='qualified_unique_software_pair'
 cases.append(dict(case='legitimate_frame_and_clock_wrap',qualified=True))
 for reason,x,t in [('wrong_epoch',Marker(2,6,102,1125),1130),('stale_or_incoherent',m,1125),('unknown_or_invalid',Marker(1,5,102,1125),1130),('unknown_or_invalid',Marker(1,6,102,1125,False),1130),('unknown_or_invalid',Marker(1,6,102,1125,True,False),1130)]:
  a=PairEvidence(1,True);a.observe_marker(before);a.observe_marker(m)
  z=a.timer(x,t)if reason in ('wrong_epoch','stale_or_incoherent')else a.observe_marker(x);assert z==reason
  cases.append(dict(case=reason,qualified=False))
 a=PairEvidence(1,False);assert a.observe_marker(m)=='unknown_or_invalid' and a.timer(m,1000)=='unknown_stream'
 cases.append(dict(case='missing_trace_identity',qualified=False))
 # Latest-marker age identical, launch belongs to different marker. Transfer
 # durations below are illustrative only; not joined from W99 or any other run.
 x=Marker(1,6,102,1125);cb1=Callback(1,7,x,1135);cb2=Callback(1,8,x,1135)
 p=Launch(1,7,m,1119);q=Launch(1,8,x,1125)
 assert old_age_valid(x,cb1.time) and age(cb1.time,x.time)==age(cb2.time,x.time)==10
 assert joint_acquisition(p,cb1)=='same_acquisition_crossed_software_marker' and joint_acquisition(q,cb2)=='same_acquisition_same_software_marker'
 assert joint_acquisition(p,cb2)=='wrong_acquisition' and joint_acquisition(Launch(1,None,m,1119),cb1)=='unknown_acquisition_identity'
 assert joint_acquisition(p,Callback(2,7,Marker(2,2,1,1125),1135))=='wrong_epoch'
 cases.append(dict(case='callback_age_alias',same_latest_marker_age=10,launch_ages=[119,0],
  with_identity=[joint_acquisition(p,cb1),joint_acquisition(q,cb2)],duration_fixture_only=[16,10],no_identity='unknown_acquisition_identity'))
 return cases
