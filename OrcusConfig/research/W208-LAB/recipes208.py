from pair import S,assemble

def pack(b,start,tail,data,base,name):
    """Reuse a verified register sequence. Only values may differ."""
    b.add_pool(start+40,tail)
    if not hasattr(b,'tables208'):
        b.tables208={}
        b.code('write_delta',[
          'push {r5-r7,lr}','mov r5,r0','mov r6,r1','mov r7,r2','movs r4,#0',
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
    assert len(code)<=40
    b.edit(start,code,'W208 compact recipe '+name)

