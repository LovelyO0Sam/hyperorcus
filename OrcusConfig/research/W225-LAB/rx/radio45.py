"""Crystal 1.10 R45. Native five-slot advertisement with receiver-only durable settings."""
from pathlib import Path
import hashlib, struct, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import dual as d
import channel_lock as cl
r = d.r
Image = d.w.Image
BASE = 0xe0c7d90
LIMIT = 0xe0c8000
SLOT = 0xe116060
BOOT = 0xe0b29d6
GEN = 0xe0c4434
RAM = 0x23002118
CACHE = 0x23000950   # first channel row, offsets 8..19, never part of its six entries
GET, SET = 0x5245, 0x5246
CRC, CMP, WRITE = 0xe0bd060, 0xe0c2824, 0xe0b3958
ANCHORS, MODE, ACTIVE = cl.RX_RAM_ANCHOR_TABLE, cl.RX_RAM_MODE, cl.RX_RAM_SELECTED


def code():
    data = bytearray()
    symbols = {}
    def fn(name, ops):
        address = BASE + len(data)
        symbols[name] = address
        data.extend(r.assemble(ops+['.ltorg','.align 2'], address))
        return address

    # r0 = offsets, r1 = check the live search pair. 0 native, repeated or unique.
    search = fn('search',[
        f'ldr r0,={MODE:#x}','ldrb r0,[r0]','cmp r0,#1','bhi unknown',
        f'ldr r1,={ANCHORS:#x}','add r1,r1,r0,lsl #1','ldrb r2,[r1,#1]','ldrb r1,[r1]','bx lr',
        'unknown:','movs r1,#0','movs r2,#0','bx lr'])
    validate = fn('validate',[
        'push {r3-r7,lr}','mov r4,r0','mov r5,r1','mov r6,r1','movs r7,#0',
        'ldr r0,[r4]','ldrb r2,[r4,#4]','orrs r0,r2','beq done',
        'custom:','cbz r1,each',f'bl #{search:#x}',
        'cbz r1,collision','cbz r2,collision',
        'mov r5,r1','mov r6,r2',
        'each:','ldrb r2,[r4,r7]','subs r0,r2,#3','cmp r0,#77','bhi invalid',
        'subs r0,r2,r5','adds r0,#2','cmp r0,#4','bls collision',
        'subs r0,r2,r6','adds r0,#2','cmp r0,#4','bls collision',
        'mov r1,r7','prior:','cbz r1,next','subs r1,#1','ldrb r0,[r4,r1]','cmp r0,r2','bne prior',
        # A duplicate is valid only for an entirely fixed table.
        'movs r1,#4','fixed:','ldrb r0,[r4,r1]','cmp r0,r2','bne invalid','subs r1,#1','bpl fixed','b good',
        'next:','adds r7,#1','cmp r7,#5','blo each',
        'good:','movs r0,#0','pop {r3-r7,pc}','collision:','movs r0,#2','pop {r3-r7,pc}','invalid:','movs r0,#1',
        'done:','pop {r3-r7,pc}'])

    # Aligned MRAM journal. Native CRC over offsets and generation; inverted
    # copies detect partial writes. Return the sequence or zero for an invalid slot.
    check = fn('check',[
        'push {r4,lr}','mov r4,r0','ldm r0,{r0-r3}','mvns r2,r2','cmp r0,r2','bne bad',
        'mvns r3,r3','cmp r1,r3','bne bad','mov r0,r4','movs r1,#6','movs r2,#0',f'bl #{CRC:#x}',
        'ldrh r1,[r4,#6]','cmp r0,r1','bne bad','mov r0,r4','movs r1,#0',f'bl #{validate:#x}',
        'cbnz r0,bad','ldrb r0,[r4,#5]','pop {r4,pc}','bad:','movs r0,#0','pop {r4,pc}'])
    # Cache = five pending bytes, sequence, slot index, generation state, write lock.
    boot = fn('boot',[
        'push {r3-r7,lr}','bl #0xe0b3c34','mov r7,r0',f'ldr r4,={SLOT:#x}',
        'mov r0,r4',f'bl #{check:#x}','mov r5,r0','adds r0,r4,#16',f'bl #{check:#x}',
        f'ldr r6,={CACHE:#x}','movs r1,#0',
        'cbz r0,first','cbz r5,second','subs r2,r0,r5','lsls r2,#24','bmi first',
        'second:','adds r4,#16','adds r1,#1','first:','orrs r0,r5','beq done',
        'ldm r4!,{r2,r3}','str r2,[r6]','strh r3,[r6,#4]','strb r1,[r6,#6]',
        'done:','mov r0,r7','pop {r3-r7,pc}'])

    save = fn('save',[
        'push {r4-r7,lr}','sub sp,#20','mov r4,sp',
        'ldm r0!,{r1,r2}','stm r4,{r1,r2}','mov r0,r4',
        'movs r1,#1',f'bl #{validate:#x}','cmp r0,#0','bne out',
        'mov r0,r4','mov r1,r5','movs r2,#5',f'bl #{CMP:#x}','cmp r0,#0','beq out',
        'ldrb r3,[r5,#6]','movs r6,#1','bics r6,r3',f'ldr r7,={SLOT:#x}','add r7,r7,r6,lsl #4',
        # Refuse to claim a nonempty, unrecognised area on first install.
        'ldrb r3,[r5,#5]','cbnz r3,prepare','mov r1,r7','subs r1,#16','movs r2,#32',
        'blank:','subs r2,#1','ldrb r0,[r1,r2]','adds r0,#1','uxtb r0,r0','cmp r0,#1','bhi io','cmp r2,#0','bne blank',
        'prepare:','adds r3,#1','uxtb r3,r3','cbnz r3,seq','adds r3,#1','seq:',
        'strb r3,[r4,#5]',
        'mov r0,sp','movs r1,#6','movs r2,#0',f'bl #{CRC:#x}','strh r0,[r4,#6]',
        'ldm r4,{r0,r1}','mvns r0,r0','mvns r1,r1','strd r0,r1,[sp,#8]',
        'sub r0,r7,#0xe000000','mov r1,sp','movs r2,#16',f'bl #{WRITE:#x}','cbnz r0,io',
        'mov r0,sp','mov r1,r7','movs r2,#16',f'bl #{CMP:#x}','cbnz r0,io',
        '.hword 0xf3ef,0x8310','cpsid i','ldm r4,{r1,r2}','str r1,[r5]',
        'strh r2,[r5,#4]','strb r6,[r5,#6]','.hword 0xf383,0x8810','b out',
        'io:','movs r0,#3','out:','add sp,#20','pop {r4-r7,pc}'])

    # Exit veneer runs after the native random draw. Reproduce both seed stores
    # and unwind the original 48-byte frame. Never mask IRQs around the PRNG.
    fn('generate',[
        'ldr r2,=0x23003d80','str r3,[r2]','cbz r6,keep','str r0,[r7]','keep:',
        'mov r5,r0',f'ldr r4,={CACHE:#x}', '.hword 0xf3ef,0x8610','cpsid i',
        'ldrb r0,[r4]','cbz r0,done','mov r0,r4','movs r1,#1',f'bl #{validate:#x}',
        # Native final iteration leaves &selected[4] in its stack scratch word.
        'cbnz r0,done','ldr r1,[sp]','subs r1,#4','ldr r0,[r4]','str r0,[r1]','ldrb r0,[r4,#4]','strb r0,[r1,#4]',
        'movs r0,#1','done:','strb r0,[r4,#7]','.hword 0xf386,0x8810','mov r0,r5',
        'add sp,#12','pop.w {r4-r11,pc}'])

    fn('host',[
        'cmp r3,#0xf7','bne legacy','ldrh r2,[r4,#2]','cmp.w r2,#0xb00','bne legacy',
        f'ldr r5,={CACHE:#x}','ldrh r2,[r4,#6]',f'movw r1,#{GET}','subs r2,r2,r1','cbz r2,query','cmp r2,#1','bne legacy',
        'ldr r2,[r4,#8]','cbz r2,legacy',
        '.hword 0xf3ef,0x8610','cpsid i','ldrb r0,[r5,#8]','strb r3,[r5,#8]',
        '.hword 0xf386,0x8810','cbnz r0,legacy','add r0,r4,#12',f'bl #{save:#x}',
        'movs r1,#0','strb r1,[r5,#8]','b reply',
        'legacy:','b.w #0xe0c578a',
        'query:','mov r0,r2',
        'reply:','strb r0,[r4,#24]','.hword 0xf3ef,0x8610','cpsid i',
        'ldr r0,[r5]','str r0,[r4,#12]','ldrb r0,[r5,#4]','strb r0,[r4,#16]',
        f'ldr r1,={ACTIVE:#x}','ldr r0,[r1]','str r0,[r4,#20]','ldrb r0,[r1,#4]','strb r0,[r4,#17]',
        f'bl #{search:#x}','strb r1,[r4,#18]','strb r2,[r4,#19]','ldrb r0,[r5,#7]','strb r0,[r4,#25]',
        '.hword 0xf386,0x8810','movw r0,#0x452d','strh r0,[r4,#26]','movs r0,#22','strb r0,[r4,#3]',
        f'b.w #{r.HOST_RETURN:#x}'])
    return bytes(data),symbols



def build(path):
    stock = HERE/'R43.hex'
    if hashlib.sha256(stock.read_bytes()).hexdigest()!='ba0ee0be213b96f7b00527fb2e0563df88ce337ea84c4f19b76246147513fe43':
        raise ValueError("requires the verified Crystal R43 base")
    image=Image(stock)
    cl.check_stock(image,cl.RX)
    assert (image.end+15)&~15==BASE and image.get(0xe0b20ec,12)==bytes(12)
    assert image.u32(0xe0b1e18)==RAM+1 and r.R.flash_source(RAM)==GEN
    assert image.get(BOOT,4).hex()=='01f02df9'
    assert image.get(r.HOST_SITE,4).hex()=='12f00abc'
    assert image.u32(0xe0c4568)==ACTIVE and image.get(0xe0c4462,4).hex()=='d3180093'
    assert image.get(GEN+0x90,8).hex()=='294a136006b13860'
    # Native 96-byte settings start at 0x116000, 16-byte shared block at 0x116800.
    assert image.get(0xe0b3c44,6).hex()=='4ff48b116023'
    assert image.get(0xe0b399e,6).hex()=='4ff48b102a46'
    assert image.u32(0xe0b3ca8)==0x116800 and image.u32(0xe0b3970)==0xe0c2e90
    assert image.u32(0xe0c2e98)==0xe0c2ed0 and image.u32(0xe0c2ed4)==0xe0c192f
    assert SLOT==0xe116000+96 and SLOT+32<=0xe116800
    blob,symbols=code()
    if BASE+len(blob)>LIMIT: raise ValueError("R45 exceeds the last R43 4KiB page")
    patches={
        BOOT:r.assemble([f'bl #{symbols["boot"]:#x}'],BOOT),
        r.HOST_SITE:r.assemble([f'b.w #{symbols["host"]:#x}'],r.HOST_SITE),
        GEN+0x90:bytes.fromhex('dff800f0')+struct.pack('<I',symbols['generate']|1),
    }
    updated=r.replace(image,list(patches.items()))
    def record(addr,kind,buf):
        payload=struct.pack('>BHB',len(buf),addr&65535,kind)+buf
        return ':'+(payload+bytes([-sum(payload)&255])).hex().upper()
    lines=[]
    for a,kind,raw in image.records:
        if kind==5:
            assert lines and (BASE>>16)==0xe0c
            lines.extend(record(BASE+i,0,blob[i:i+16]) for i in range(0,len(blob),16))
        lines.append(record(a,kind,updated.get(a,len(raw)) if kind==0 else raw))
    path.write_text('\n'.join(lines)+'\n',encoding='ascii',newline='\n')
    result=Image(path)
    expected=updated.mem.copy()
    expected.update(enumerate(blob,BASE))
    assert result.entry==image.entry and result.mem==expected
    return result

if __name__=='__main__':
    image=build(HERE/'R45.hex')
    print('R45',hex(image.end),hashlib.sha256(image.path.read_bytes()).hexdigest())

