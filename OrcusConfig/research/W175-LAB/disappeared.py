from retry import *
def diff():
 old=Image(ROOT/'release/W165-R38-EXPERIMENTAL/Mouse/W165-CPURAD.hex')
 _,new=build()
 totals=[0,0,0]
 for mode,mask,age in itertools.product((0,1),(0,1),(0,15,16,47,48)):
  for i,im in enumerate((old,new,new)):
   with fixture(im,mode,8,mask) as (m,out,failed,writes):
    complete(m,5);repeat(m,32+age);m.put32(spi+0x108,0);m.put32(NV+256,0)
    m.put32(spi+0x104,1)
    writes.clear()
    repeat(m,2)
    if not i:
     repeat(m,256)
     assert not writes and m.byte(BUSY) and not out
    else:
     assert writes==[(spi+0x104,0),(spi+4,1)] and m.byte(BUSY)
     if i==1:m.put32(spi+0x104,1)
     else:complete(m,5)
     repeat(m,1)
     next_packet(m,out,[] if i==1 else [q.decode(q.payload(5))])
     assert not failed
    totals[i]+=1
 return dict(w165_wedged=totals[0],w166_stopped_then_next=totals[1],w166_end_then_next=totals[2],hardware=False)
if __name__=='__main__':
 r=diff();print(r);(LAB/'disappeared.json').write_text(json.dumps(r,indent=2))
