from pathlib import Path
src=Path('../W64-READONLY/firmware.py').read_text()
src=src.replace('W64','W65').replace('One nonce-bound diagnostic GET. No IRQ, SPI hook, experiment state or capture task.', 'Passive telemetry only. No capture setup.').replace('OP=0x64','OP=0x65').replace('0x6447','0x6547').replace('0x0140','0x0141')
src=src.replace(' entry=S.RECIPES.FLASH_RECIPES[0]',' for index,entry in enumerate(S.RECIPES.FLASH_RECIPES[:3]):')
i,j=src.index(' pairs='),src.index(' # E1')
src=src[:i]+''.join(' '+line for line in src[i:j].splitlines(True)).replace("'stock_pairs'","'stock_pairs'+str(index)")+ ' install(b)\n'+src[j:]
src=src.replace("f'movw r1,#{MAGIC}','cmp r0,r1','bne.w fail',","f'movw r1,#{MAGIC}','subs r0,r1','cmp r0,#1','bhi.w fail','mov r5,r0',")
src=src.replace("f'ldr r7,={e1.GRTC:#x}'","'cmp r5,#0','beq primary',f'bl #{b.symbols[\"stats\"]:#x}','cmp r0,#1','bne.w fail','b finish','primary:',f'ldr r7,={e1.GRTC:#x}'")
src=src.replace("ops+=['bl active'","ops+=['finish:','bl active'")
src=src.replace("assert all(start<=p<tail or M.GROUP1<=p<M.GROUP1+4 for p in b.changes)","assert all(any(a<=p<z for a,z in protected()) for p in b.changes)")
src=src.replace("def build():",Path('hooks.txt').read_text()+'\ndef build():')
Path('firmware.py').write_text(src)
