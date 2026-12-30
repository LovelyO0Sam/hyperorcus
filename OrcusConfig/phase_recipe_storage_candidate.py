"""Cold-path-only recipe storage compaction candidate, applied in memory.

Original recipe events and ABI are retained and independently checked by
ORCUS sensor.verify. No new sensor registers or recipe values, no native
debug region reuse. The one known register override has an explicit flag;
all remaining deltas contain only index and value. Reject any new pattern.
"""
from contextlib import contextmanager
import struct

def compress(b,*,target,runner):
    from superlamzu.patch import check_external_recipe_entries,recipe_layout
    from superlamzu.common import assemble
    check_external_recipe_entries(b.image,target=target)
    registers,bases,variants=recipe_layout(b.image,target=target,runner=runner)
    assert len(registers)==136 and len(bases)==2 and len(variants)==7
    for entry,size in zip(target.FLASH_RECIPES,target.RECIPE_SIZES):
        stub=len(assemble(['ldr r0,=0',f'b.w #{entry:#x}','.ltorg'],entry))
        b.add_pool(entry+stub,entry+size)
    regs=b.alloc('recipe_registers',registers)
    values=[b.alloc(f'recipe_values_{i}',data) for i,data in enumerate(bases)]
    assert values[1]==values[0]+len(registers)
    descriptors=[];changed=[];old_bytes=0;new_bytes=0
    for i,(family,overrides,early) in enumerate(variants):
        assert len(overrides)%3==1 and overrides[-1]==0xff
        pairs=bytearray()
        exceptional=0
        for index,reg,val in zip(overrides[:-1:3],overrides[1:-1:3],overrides[2:-1:3]):
            if reg!=registers[index]:
                changed.append((i,index,registers[index],reg))
                assert (i,index,registers[index],reg)==(1,64,0x4a,0x44)
                exceptional=4
            pairs+=bytes((index,val))
        pairs+=b'\xff'
        delta=b.alloc(f'recipe_overrides_{i}',pairs)
        descriptor=struct.pack('<IB',delta,int(early)|(family<<1)|exceptional)
        descriptors.append(b.alloc(f'recipe_descriptor_{i}',descriptor))
        old_bytes+=len(overrides)+9;new_bytes+=len(pairs)+len(descriptor)
    assert changed==[(1,64,0x4a,0x44)]
    # The additional tests run at recipe application/startup only, not the
    # motion path. Original cached read/RMW semantics are preserved.
    interpreter=b.code('recipe_execute',[
        'push.w {r4,r5,r6,r7,r8,lr}','sub sp,#8','ldr r6,[r0]',
        'ldrb.w r8,[r0,#4]',f'ldr r5,={values[0]:#x}',
        'tst.w r8,#2','it ne',f'addne r5,#{len(registers)}',
        f'movw r4,#{regs&65535}',f'movt r4,#{regs>>16}',
        'movs r7,#0','str r7,[sp]','tst.w r8,#1','beq next',
        'movs r0,#0x40','mov r1,sp',f'bl #{target.RD:#x}',
        'next:','ldrb r0,[r4],#1','ldrb r1,[r5],#1','ldrb r2,[r6]','cmp r2,r7','bne selected',
        'ldrb r1,[r6,#1]','adds r6,#2',
        'cmp r7,#64','bne selected','tst.w r8,#4','it ne','movne r0,#0x44',
        'selected:','cmp r0,#0xc0','bhs special','write:',f'bl #{target.WR:#x}',
        'step:','adds r7,#1',f'cmp r7,#{len(registers)}','bne next','add sp,#8','pop.w {r4,r5,r6,r7,r8,pc}',
        'special:','cmp r0,#0xfe','beq cached','cmp r0,#0xc0','bne write',
        'read:','tst.w r8,#1','bne step','movs r0,#0x40','mov r1,sp',f'bl #{target.RD:#x}','b step',
        'cached:','ldrb r0,[sp]','and r0,r0,#0xfc','orrs r1,r0','movs r0,#0x40',f'bl #{target.WR:#x}','b step',
        '.ltorg'])
    for entry,descriptor in zip(target.FLASH_RECIPES,descriptors):
        code=assemble([f'ldr r0,={descriptor:#x}',f'b.w #{interpreter:#x}','.ltorg'],entry)
        assert len(code)==len(assemble(['ldr r0,=0',f'b.w #{entry:#x}','.ltorg'],entry))
        b.edit(entry,code,'equivalent compact recipe entry')
    return dict(register_count=len(registers),value_families=2,entries=len(descriptors),
                early_cached_read=[i+1 for i,v in enumerate(variants) if v[2]],
                compact_descriptor_delta_bytes_saved=old_bytes-new_bytes,
                exceptional_register_override=changed,experimental=True)

@contextmanager
def compact_recipes():
    from ORCUS import sensor
    original=sensor.compress_recipes
    sensor.compress_recipes=compress
    try:yield
    finally:sensor.compress_recipes=original
