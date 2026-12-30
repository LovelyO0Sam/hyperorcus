# W151 native USB allocator differential adapted to 1.10
from firmware import *
from unicorn import UC_HOOK_CODE
DATA=0x23022000
MODE=0x2300e6f8
def body(w,x=5,y=-3,pan=0,res=0,button=0):
 return struct.pack("<BbhhbB",button,w,x,y,pan,res)
EQ=0x230093cc;HEAP=0x23009264;USB=0x2300a760;USB_LIFECYCLE=0x2300ac78
GET=0xe07d724;PEEK=0xe085866;FREE=0xe085ef8;ALLOC=0xe07eaa0;SRC=0xe06dfac
def nodes(m):
 p=m.u32(EQ);tail=m.u32(EQ+4);result=[]
 while p:
  assert p%4==0 and p not in result and len(result)<300
  assert m.u32(p-4)==HEAP
  result.append(p);p=m.u32(p)
 assert tail==(result[-1]if result else 0)
 return result
def setup(m,driver_fixture=False,result="ok",start=0):
 assert m.u32(HEAP)==0 and m.u32(HEAP+4)==0x2301b9c0 and m.u32(HEAP+8)==8192
 assert bytes(m.uc.mem_read(EQ,16))==struct.pack("<IIII",0,0,EQ+8,EQ+8)
 # Run actual original ordinary heap initializer, not a fabricated free list.
 assert m.run(0xe07d320)==0 and m.u32(HEAP)==0x2301b9c0
 m.run(0xe0804f6) # ordinary report ring init, no device
 m.uc.mem_write(MODE,bytes([2]))
 m.uc.mem_write(0x2300e708,b"\1");m.put32(0x2300bb8c,0);m.uc.mem_write(M.TICKS,b"\x08")

def publish(m,b):
 m.uc.mem_write(DATA,b)
 ret=m.run(SRC,3,DATA,len(b));assert m.reg("basepri")==0
 return ret
def payload(m,p):return bytes(m.uc.mem_read(p+6,m.byte(p+4)))
def get(m):
 ret=m.run(GET,EQ,0,0,0);assert m.reg("basepri")==0
 return ret
def free(m,p):
 assert p and m.u32(p-4)==HEAP and p not in nodes(m)
 m.run(FREE,p);assert m.reg("basepri")==0
def observe_calls(m,addrs):
 calls=[]
 for a in addrs:m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:calls.append((p,m.reg("r0"),m.reg("r1"),m.reg("r2"))),begin=a,end=a)
 return calls

def native_heap_fifo(image):
 with Arm(image,layout=S.LAYOUT)as m:
  setup(m);calls=observe_calls(m,(0xe085ec8,0xe0808b4,0xe07eac0,FREE,0xe080844))
  expected=[];addresses=[]
  # Bound the replay. Natural allocator failure is required before end.
  for i in range(300):
   data=body(i%255-127,x=i,y=-i)
   old=(m.u32(EQ),m.u32(EQ+4))
   if not publish(m,data):
    assert (m.u32(EQ),m.u32(EQ+4))==old;break
   p=m.u32(EQ+4);assert m.u32(p-4)==HEAP and m.byte(p+4)==8 and m.byte(p+5)==3
   assert p not in addresses;addresses.append(p);expected.append(data)
  else:raise AssertionError("no bounded allocator failure")
  assert len(addresses)==254 and nodes(m)==addresses and all(payload(m,p)==b for p,b in zip(addresses,expected))
  assert all(t[1]==HEAP and t[3]==24 for t in calls if t[0]==0xe085ec8)
  raw_alloc=[t for t in calls if t[0]==0xe0808b4]
  assert len(raw_alloc)==255 and all(t[1]==HEAP and t[3]==28 for t in raw_alloc)
  assert not [t for t in calls if t[0]==0xe07eac0] # actual normal intrusive append: no wrapper allocation
  # Peek is the actual existing native helper, non-destructive. It does not
  # invent a new reservation or completion event.
  before=bytes(m.uc.mem_read(EQ,16))
  assert m.run(PEEK,EQ)==m.run(PEEK,EQ)==addresses[0] and bytes(m.uc.mem_read(EQ,16))==before
  retained=get(m);assert retained==addresses[0] and nodes(m)==addresses[1:]
  assert publish(m,body(1))==0 # still owns an allocated block despite dequeuing
  free(m,retained)
  assert publish(m,body(2))==1
  reused=m.u32(EQ+4);assert reused==retained and payload(m,reused)==body(2)
  expected_after=addresses[1:]+[reused]
  # A freed/reused pointer alone cannot identify a message/generation.
  for p in expected_after:
   assert m.run(PEEK,EQ)==p and get(m)==p;free(m,p)
  assert get(m)==m.run(PEEK,EQ)==0 and nodes(m)==[]
  freed=[t for t in calls if t[0]==FREE]
  inner=[t for t in calls if t[0]==0xe080844]
  assert [t[1]for t in freed]==[retained]+expected_after
  assert [(t[1],t[2])for t in inner]==[(HEAP,p-4)for p in [retained]+expected_after]
  # Refill exact native allocator after all owned messages released once.
  second=[]
  for i in range(300):
   if not publish(m,body(1,x=i)):break
   second.append(m.u32(EQ+4))
  assert len(second)==254 and set(second)==set(addresses)
  for p in second:assert get(m)==p;free(m,p)
  assert nodes(m)==[] and get(m)==0 and m.reg("basepri")==0
  return dict(original_shared_heap_bytes=8192,isolated_initial_message_capacity=254,
   ordinary_alloc_failure_at=255,user_message_allocation_bytes=24,raw_allocator_requested_bytes=28,
   intrusive_append_wrapper_allocations=0,held_message_uses_allocator_slot=True,
   after_release_new_message_reused_same_address=True,peek_does_not_unlink=True,
   native_fifo_order_verified=True,exact_release_pointer_and_heap_verified=True,isolated_refill_capacity=254,
   not_live_available_headroom_or_dedicated_queue_limit=True)

b,new=build()
old=native_heap_fifo(b.image)
candidate=native_heap_fifo(new)
assert old==candidate
Path('copy8_heap.json').write_text(json.dumps(candidate,indent=2))
print(candidate)
