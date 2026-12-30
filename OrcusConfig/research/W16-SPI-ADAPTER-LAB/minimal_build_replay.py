"""Allocate a minimal experimental branch using the proven stock recipe pools.
Constructed in memory only. No flash output or runtime enable interface.
"""
import sys,struct,itertools,types,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'bin/source'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'W16-WIRED-OFFLINE'))
from ORCUS import target as T,sensor as S,mouse as M,motion
from superlamzu.common import Builder,assemble
from superlamzu.verify import patched_image
from replay_w15 import Arm,setup,spi,rx,tx
from unicorn import UC_HOOK_MEM_WRITE
FLAG=M.STATE
SITE=0xe06dc8c;PTR=0xe08a555;INIT=0xe0805ea

def build():
 f=T.IMAGES['mouse'];target=types.SimpleNamespace(NAME=T.NAME,STOCK=f.path,BASE=f.base,SP=f.initial_sp,RESET=f.reset_vector,SPAN=f.span,flash_source=S.flash_source,PROTECTED_SOURCES=tuple(x.path for x in T.IMAGES.values()))
 b=Builder(f.path,target=target);S.install(b);baseline=patched_image(b);checks=S.verify(b)
 assert M.STATE+64<=M.QUEUE2+298; assert b.image.u32(PTR)==0xe07eee1
 assert b.image.get(INIT,4)==bytes.fromhex('f3f7e7ff')
 assert b.image.get(SITE,4)==assemble(['and r6,r6,#0x7f'],SITE)
 # Same stock-proven queue initializer; initialize only the dedicated experiment word.
 init=b.code('w16_lab_init',['push {r4,r5,r6,lr}','mov r4,r0','ldr.w r6,=0xe0745bd','blx r6','mov r5,r0','cmp r4,#2','bne out',f'ldr r0,={FLAG:#x}','movs r1,#0','movs r2,#64','zero:','subs r2,#4','str r1,[r0,r2]','bne zero','out:','mov r0,r5','pop {r4,r5,r6,pc}','.ltorg'])
 raw=b.code('w16_lab_spi_prepare',[f'ldr r0,={FLAG:#x}','ldrb r0,[r0]','cbz r0,native',f'ldr r0,={motion.TRANSPORT:#x}','ldrb r0,[r0]','cbnz r0,native','cmp r4,#1','bne readtest','movw r0,#0x41c0','cmp r6,r0','beq ctrl','movw r0,#0x40c0','cmp r6,r0','bne native','ctrl:','strh r6,[r3]','ldr.w pc,=0xe06dc9d','readtest:','cmp r4,#8','bne native','movw r0,#0x1616','cmp r6,r0','bne native','movw r0,#0xff16','movt r0,#0xffff','str r0,[r3]','mov.w r0,#0xffffffff','str r0,[r3,#4]','strb r0,[r3,#8]','ldr.w pc,=0xe06dc9d','native:','and r6,r6,#0x7f','ldr.w pc,=0xe06dc91','.ltorg'])
 guard=b.code('w16_lab_done_guard',[f'ldr r2,={FLAG:#x}','ldrb r2,[r2]','cbz r2,normal',f'ldr r2,={motion.TRANSPORT:#x}','ldrb r2,[r2]','cbnz r2,normal','cmp r1,#6','blo discard','normal:','ldr.w pc,=0xe07eee1','discard:','bx lr','.ltorg'])
 b.bl(INIT,init,'minimal branch initializes lab state');b.branch(SITE,raw,'minimal branch explicit wired SPI command lab');b.edit(PTR,struct.pack('<I',guard|1),'guarded native completion callback')
 return b,baseline,patched_image(b),checks,init,raw,guard

def run(im,enabled,wireless,commands):
 results=[]
 with Arm(im,layout=S.LAYOUT) as c:
  setup(c,init=True)
  for stub in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4):c.stub(stub,value=0)
  conf=0x23022100;c.put32(0x2300d390,conf);c.put32(conf+0x47,im.u32(PTR));c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1);c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0);assert c.run(0xe06d820)==1
  c.uc.mem_write(FLAG,bytes([enabled]));c.uc.mem_write(motion.TRANSPORT,bytes([wireless]));c.uc.mem_write(0x2300f382,b'\x01');c.uc.mem_write(M.TICKS,b'\x01');c.uc.mem_write(M.MOTION_STATE,b'\x00');c.uc.mem_write(0x2300f37f,b'\x00');c.uc.mem_write(0x2300f377,b'\xb7\x00');c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
  samples=[];c.stub(0xe087d84,effect=lambda a:samples.append(bytes(a.uc.mem_read(0x2300e04e,6)).hex()) or 0)
  for command,n in commands:
   captures=[]
   def watch(u,access,addr,size,val,data):
    if addr==spi and val==1:captures.append(bytes(u.mem_read(tx,n+1)).hex())
   hook=c.uc.hook_add(UC_HOOK_MEM_WRITE,watch,begin=spi,end=spi+3);assert c.run(0xe06dc34,command,n)==1;c.uc.hook_del(hook);assert len(captures)==1
   assert c.run(0xe06dc34,0x16,n)==0
   c.uc.mem_write(rx,b'\xab\x88\xb7\x01\x80\xff\x7f\x64\x00');c.put32(spi+0x108,1);before=len(samples);c.run(0xe06d7a0)
   assert c.byte(0x2300e1f1)==0 and c.u32(0x2300bb84)==1 and c.u32(spi+0x108)==0
   results.append((captures[0],samples[before:]));c.run(0xe06d7a0);assert len(samples)==before+len(results[-1][1])
 return results

def main():
 b,baseline,im,checks,init,raw,guard=build();normal=[(0x16,6),(0x16,8)];seq=[(0x41c0,1),(0x40c0,1),(0x1616,8)];cases=0
 for enable,wireless in itertools.product((0,1),(0,1)):
  normal_old=run(baseline,enable,wireless,normal);normal_new=run(im,enable,wireless,normal);assert normal_new==normal_old;cases+=2
 got=run(im,1,0,seq);assert [x[0] for x in got]==['c041','c040','16'+'ff'*8] and got[0][1]==got[1][1]==[];assert got[2][1]==run(baseline,0,0,[(0x16,8)])[0][1];cases+=3
 with Arm(im,layout=S.LAYOUT) as c:
  c.stub(0xe0745bc,value=17)
  for selector in (1,2,3):
   c.uc.mem_write(FLAG,bytes([0xca])*64);assert c.run(init,selector)==17;assert bytes(c.uc.mem_read(FLAG,64))==bytes([0 if selector==2 else 0xca])*64;cases+=1
 return {'native_recipe_checks':checks,'allocated':[(x['name'],x['bytes']) for x in b.allocations if x['name'].startswith('w16_lab')],'remaining_pool_total':sum(z-a for a,z in b.pools),'path_cases':cases,'minimal_base_not_W15':True,'image_created_in_memory_only':True,'firmware_generated':False,'hardware_tested':False}
if __name__=='__main__':print(json.dumps(main(),indent=2))
