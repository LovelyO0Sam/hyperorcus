"""W66 passive SPI callback prototype, no firmware output and no device access.
Uses W65 source as a read-only baseline, removes GRTC IRQ/CC telemetry in this
dedicated variant to keep the proven original recipe space and preserve radio.
"""
import sys,types,json,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
source=(HERE.parent/'W65-PASSIVE/firmware.py').read_text(encoding='utf-8')
start=source.index(' # Time stock ISR body')
end=source.index(' # Return of native GPPI',start)
# Replace original W65 timing taps with one sampled native SPI callback tap.
new=""" # Original IRQ's callback is executed only after END and BUSY checks.
 spi_site=0xe06d7dc
 assert b.image.get(spi_site,4).hex()=='11789847'
 observe=b.code('spi_end_sample',[
   'push.w {r4-r8,lr}',state,'movs r0,#1','strb r0,[r4,#52]',
   clock,'ldrd r6,r7,[r5]',f'ldr r8,={e1.GPIO+12:#x}','ldr r8,[r8]',
   # Restore original callback arguments from entry scratch frame, not from modified registers.
   'ldr r0,[sp,#24]','ldr r1,[sp,#28]','ldr r2,[sp,#32]',
   'blx r3','push {r0-r3}',*duration(8),'skip:',
   *inc(4),'tst.w r8,#256','bne before_high',*inc(12),'before_high:',
   f'ldr r0,={e1.GPIO+12:#x}','ldr r0,[r0]','tst r0,#256','bne after_high',*inc(16),'after_high:',
   'strd r6,r7,[r4,#20]','movs r0,#0','strb r0,[r4,#52]',
   'pop {r0-r3}','pop.w {r4-r8,lr}','ldr r4,[sp,#12]','add sp,#16',f'b.w #{spi_site+4:#x}', '.ltorg'])
 entry=b.code('spi_end_entry',['ldrb r1,[r2]','push {r0,r1,r2,r4}',state,*tag,'bne plain',
  f'ldr r0,={e1.SENSOR_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne plain',
  f'ldr r0,={e1.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne plain',
  *inc(0),'tst r0,#63','bne plain',f'b.w #{observe:#x}',
  'plain:','pop {r0,r1,r2,r4}','blx r3',f'b.w #{spi_site+4:#x}', '.ltorg'])
 b.branch(spi_site,entry,'native SPI callback sparse profiling')
"""
# In sampled path restore original r4 too: it is held on the entry scratch stack;
# sample routine restores its own saved r4 (telemetry ptr), then native r4.
new=new.replace("'add sp,#16','movs r3,#0'","'ldr r4,[sp,#12]','add sp,#16','movs r3,#0'")
source=source[:start]+new+source[end:]
source=source.replace('M.GROUP1,INIT,IRQ,CC,ALLOC,S.WRITE','M.GROUP1,INIT,IRQ,CC,ALLOC,S.WRITE,0xe06d7dc')
source=source.replace('SCHEMA=0x0141','SCHEMA=0x0142').replace('OP=0x65','OP=0x66').replace('MAGIC=0x6547','MAGIC=0x6647').replace('TAG=0x6531','TAG=0x6631')
mod=types.ModuleType('w66_candidate')
mod.__file__=str(HERE/'firmware.py')
exec(compile(source,mod.__file__,'exec'),mod.__dict__)
globals().update({k:v for k,v in mod.__dict__.items() if not k.startswith('__')})
if __name__=='__main__':
 b,im=build()
 print('W66 prototype assembled; no HEX emitted',b.allocations)
