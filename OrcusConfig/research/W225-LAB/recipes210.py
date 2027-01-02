from pair import S,assemble

def pack(b,start,tail,data,base,name):
    """Reuse a verified register sequence. Only values may differ."""
    header=getattr(b,'recipe_header',40)
    b.add_pool(start+header,tail+(68 if tail in getattr(b,'shared_tails',()) else 0))
    if hasattr(b,'regs255'):
        return pack255(b,start,tail,data,base,name)
    if not hasattr(b,'tables208'):
        b.tables208={}
        b.code('write_delta',[
          'push {r5-r7,lr}','mov r5,r0','mov r6,r1',
          *(['movt r5,#0xe08','movt r6,#0xe08'] if header==16 else []),
          'mov r7,r2','movs r4,#0',
          'again:','ldrb r0,[r5],#1','ldrb r1,[r5],#1','ldrb r2,[r6]',
          'cmp r2,r4','bne same','ldrb r0,[r6,#1]','ldrb r1,[r6,#2]','adds r6,#3',
          'same:',f'bl #{S.WRITE:#x}','adds r4,#1','cmp r4,r7','blo again',
          'movs r4,#0','pop {r5-r7,pc}'])
    if base not in b.tables208:
        b.tables208[base]=b.alloc(base,data,4),data
    addr,ref=b.tables208[base]
    skip=len(ref)-len(data)
    assert skip in (0,2)
    patches=bytes(v for j in range(len(data)//2) if ref[skip+j*2:skip+j*2+2]!=data[j*2:j*2+2]
                  for v in (j,*data[2*j:2*j+2]))+b'\xff'
    tab=b.alloc('delta_'+name,patches,1)
    code=assemble([f'ldr r0,={addr+skip:#x}',f'ldr r1,={tab:#x}',f'movs r2,#{len(data)//2}',
                   f'bl #{b.symbols["write_delta"]:#x}',f'b.w #{tail:#x}','.ltorg'],start)
    if header==16:
        # W253: every compact table is in the same 64 KiB flash segment.
        # Supply the shared upper half once in write_delta. Local tail is < 530 B away.
        assert (addr+skip)>>16 == tab>>16 == 0xe08 and 16 < tail-start <= 530
        code=assemble([f'movw r0,#{(addr+skip)&65535}', f'movw r1,#{tab&65535}',
                       f'movs r2,#{len(data)//2}',f'bl #{b.symbols["write_delta"]:#x}',
                       f'b.n #{tail:#x}'],start)
    assert len(code)<=header,(len(code),name)
    b.edit(start,code,'W210 compact recipe '+name)



def pack255(b,start,tail,data,base,name):
    """Share register numbers across A/B. Keep full (index,reg,val)
    patches because the second stock recipe also changes register 64.
    """
    compact=b.recipe_header==10
    if not hasattr(b,'tables208'):
        b.tables208={}
        regs=b.alloc('registers255',b.regs255,1)
        b.code('write_delta',[
            # W256 embeds table offsets and a return displacement after BL.
            # LR = start+5 (Thumb). Halfword loads at start+6/8 are aligned.
            *(['mov r1,lr','ldrb r3,[r1,#-1]','add lr,r3','addw lr,lr,#500',
               *(['cmp r3,#0','it eq', f'ldreq lr,={b.common_tail|1:#x}'] if hasattr(b,'common_tail') else []),
               'ldrb r2,[r1]','ldrh r0,[r1,#1]','ldrh r1,[r1,#3]'] if compact else []),
            'push {r3,r5-r8,lr}',f'ldr r5,={regs:#x}',
            'cmp r2,#64','it eq','addeq r5,#66',
            'cmp r2,#65','it eq','addeq r5,#1',
            'mov r6,r0','mov r7,r1','movt r6,#0xe08','movt r7,#0xe08',
            'mov r8,r2','movs r4,#0',
            'again:','ldrb r0,[r5,r4]','ldrb r1,[r6,r4]','ldrb r2,[r7]',
            *(['and r3,r2,#127','cmp r3,r4','bne same',
               'cmp r2,#128','blo value','ldrb r0,[r7,#1]','adds r7,#1',
               'value:','ldrb r1,[r7,#1]','adds r7,#2'] if compact else
              ['cmp r2,r4','bne same','ldrb r0,[r7,#1]','ldrb r1,[r7,#2]','adds r7,#3']),
            'same:',f'bl #{S.WRITE:#x}','adds r4,#1','cmp r4,r8','blo again',
            'movs r4,#0','pop {r3,r5-r8,pc}','.ltorg'])
    if base not in b.tables208:
        assert data[::2]==(b.regs255[:66] if base.startswith('head') else b.regs255[66:])
        b.tables208[base]=b.alloc(base,data[1::2],1),data
    addr,ref=b.tables208[base]
    skip=len(ref)-len(data)
    assert skip in (0,2) and len(data) in (128,130,132)
    addr+=skip//2
    patches=bytes(v for j in range(0,len(data),2) if ref[skip+j:skip+j+2]!=data[j:j+2]
                  for v in (j//2,*data[j:j+2]))+b'\xff'
    if compact:
        # Store the register only where it differs from the shared table.
        patches=bytes(v for j in range(0,len(data),2) if ref[skip+j:skip+j+2]!=data[j:j+2]
                      for v in ((128+j//2,*data[j:j+2]) if ref[skip+j]!=data[j] else (j//2,data[j+1])))+b'\xff'
    tab=b.alloc('delta_'+name,patches,1)
    assert addr>>16==tab>>16==0xe08 and 16<tail-start<=530
    code=assemble([f'movw r0,#{addr&65535}',f'movw r1,#{tab&65535}',
                   f'movs r2,#{len(data)//2}',f'bl #{b.symbols["write_delta"]:#x}',
                   f'b.n #{tail:#x}'],start)
    if compact:
        import struct
        assert tail-start in (512,514,520,528)
        code=assemble([f'bl #{b.symbols["write_delta"]:#x}'],start)
        code+=struct.pack('<BBHH',0 if tail in getattr(b,'shared_tails',()) else tail-start-504,len(data)//2,addr&65535,tab&65535)
    assert len(code)==b.recipe_header
    b.edit(start,code,'compact recipe '+name)
