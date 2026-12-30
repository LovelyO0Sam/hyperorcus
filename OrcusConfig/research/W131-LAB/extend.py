from pathlib import Path
p=Path('firmware.py')
s=p.read_text().replace('W127','W131').replace('0x0127','0x0131')
s=s.replace(' assert all(site<=p', ''' # Preserve both queue index reads and both length reads. Derive source from
 # the second slot base. Return directly after invoking the W127 byte copier.
 peek=0x23002dc0
 flash=S.flash_source(peek)
 assert flash==0x0e08b6d8 and fast==0x0e086288
 assert b.image.get(flash,72).hex()=='38b503460846d1b14ff4207253430d4de9184a78a2b91922cc7802fb04342c44247b00f8024bc97802fb01340e3312fb01312c44227b294403f032fd012038bd0020fce7bcbb0023'
 assert b.image.u32(S.flash_source(0x23006864))==0xe0885fd
 body=assemble(['add r4,r5','ldrb r2,[r4,#12]','add.w r1,r4,#14','ldr r3,[pc,#4]','blx r3','movs r0,#1','pop {r3,r4,r5,pc}',f'.word {fast|1}','movs r0,#0','pop {r3,r4,r5,pc}'],peek+44)
 assert len(body)==24 and body[16:20]==struct.pack('<I',fast|1)
 # Null destination still returns zero, with original stack restored.
 null=assemble(['cbz r1,#0x23002dfa'],peek+6)
 assert len(null)==2 and next(d.disasm(null,peek+6)).op_str=='r1, #0x23002dfa'
 b.edit(flash+6,null,'peek null exit')
 b.edit(flash+44,body,'W131 reuse verified forward16 in queue peek')
 assert all(flash<=p<flash+68 or site<=p''')
p.write_text(s)
