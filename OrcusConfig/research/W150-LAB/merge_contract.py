"""Source-level ordinary USB report merge reference, NOT integrated firmware.
The existing firmware releases a producer message even when its enqueue fails.
Do not deploy this reference without a proven retain/retry/epoch contract.

An 8-byte registered USB mouse body uses button state, signed wheel (logical
-127..127), signed little-endian X and Y, signed pan (logical -127..127),
and a reserved byte. The native type-3 record wraps that body at offset 2.

This helper makes no IO, uses no new firmware object, and does not acquire a
new lock. Its caller must hold the existing queue lock, revalidate full state
and that the mutable tail is not the head/in-flight record, and own the incoming
message. Results on refusal leave both records unchanged.
"""
import struct
from dataclasses import dataclass
from enum import Enum

class Decision(str,Enum):
    MERGE="merge"
    RETRY_SPACE="space_now_available"
    DEFER="defer_no_mutation"

@dataclass(frozen=True)
class Result:
    decision:Decision
    reason:str
    wheel:int|None=None

def decode(body):
    if len(body)!=8:raise ValueError("not a native USB mouse body")
    return struct.unpack("<BbhhbB",body)

def in_range(value):return -127<=value<=127

def checked_wheel(tail_body,new_body,*,full,tail_not_head,same_live_epoch,locked,strict=False):
    if not locked or not same_live_epoch:return Result(Decision.DEFER,"ownership")
    if not full:return Result(Decision.RETRY_SPACE,"enqueue ordinarily, never merge merely because earlier enqueue failed")
    if not tail_not_head:return Result(Decision.DEFER,"head/inflight alias")
    old_button,a,ox,oy,opan,ores=decode(tail_body)
    new_button,b,nx,ny,npan,nres=decode(new_body)
    if not in_range(a) or not in_range(b):return Result(Decision.DEFER,"invalid logical wheel")
    s=a+b
    if not in_range(s):return Result(Decision.DEFER,"wheel not representable")
    # Strict aggregate-only option illustrates additional semantic gates.
    # It does not prove per-frame event visibility or original owner support.
    if strict:
        if old_button!=new_button:return Result(Decision.DEFER,"button boundary")
        if a*b<0:return Result(Decision.DEFER,"wheel direction reversal")
        if not (-32768<=ox+nx<=32767 and -32768<=oy+ny<=32767):
            return Result(Decision.DEFER,"XY not representable")
        if not in_range(opan) or npan!=0 or ores!=0 or nres!=0:
            return Result(Decision.DEFER,"unsupported aggregate auxiliary fields")
    return Result(Decision.MERGE,"signed wheel aggregate representable",s)

def with_wheel_only(tail_body,result):
    """The one source-level change relative to native merge, if authorized.
    Native saturation / button update behavior is deliberately not reimplemented.
    No success status for a refused merge; terminal caller handling is REQUIRED.
    """
    if result.decision!=Decision.MERGE:raise ValueError("refusal cannot commit")
    return tail_body[:1]+struct.pack("<b",result.wheel)+tail_body[2:]

