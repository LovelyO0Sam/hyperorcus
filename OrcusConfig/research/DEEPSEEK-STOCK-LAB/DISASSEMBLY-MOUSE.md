# 鼠标 CPURAD 完整 CFG 恢复汇编

本文件由 `recover.py` 生成。每个条目从 V5 原入口根开始，以递归下降恢复所有可达控制流；`search_limit` 是扫描边界，不代表函数长度，函数体范围以 `footprint_end` 为准。标签是实验性地址别名，不是原厂符号。

输入镜像固定 SHA-256：`a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed`

## `0xe068208` — signed_divide64

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe068208`–`0xe0682a8`（160 B）；search_limit=`0xe0682a8`；指令 50 条 / 146 B
- 调用 4 条；返回点 4 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e068208: cbnz      r3, #0xe06822a    ; -> 0xe06822a
0e06820a: cbnz      r2, #0xe06822a    ; -> 0xe06822a
0e06820c: cmp       r1, #0
0e06820e: ittt      lt
0e068210: movs      r0, #0
0e068212: mov.w     r1, #-0x80000000
0e068216: b         #0xe068226    ; -> 0xe068226

; loc_0e068226
0e068226: b.w       #0xe0682d8    ; -> 0xe0682d8

; loc_0e06822a
0e06822a: sub.w     ip, sp, #8
0e06822e: strd      ip, lr, [sp, #-0x10]!
0e068232: cmp       r1, #0
0e068234: blt       #0xe06824a    ; -> 0xe06824a
0e068236: cmp       r3, #0
0e068238: blt       #0xe068270    ; -> 0xe068270
0e06823a: bl        #0xe0682f0    ; -> 0xe0682f0
0e06823e: ldr.w     lr, [sp, #4]
0e068242: ldrd      r2, r3, [sp, #8]
0e068246: add       sp, #0x10
0e068248: bx        lr

; loc_0e06824a
0e06824a: rsbs      r0, r0, #0
0e06824c: sbc.w     r1, r1, r1, lsl #1
0e068250: cmp       r3, #0
0e068252: blt       #0xe06828c    ; -> 0xe06828c
0e068254: bl        #0xe0682f0    ; -> 0xe0682f0
0e068258: ldr.w     lr, [sp, #4]
0e06825c: ldrd      r2, r3, [sp, #8]
0e068260: add       sp, #0x10
0e068262: rsbs      r0, r0, #0
0e068264: sbc.w     r1, r1, r1, lsl #1
0e068268: rsbs      r2, r2, #0
0e06826a: sbc.w     r3, r3, r3, lsl #1
0e06826e: bx        lr

; loc_0e068270
0e068270: rsbs      r2, r2, #0
0e068272: sbc.w     r3, r3, r3, lsl #1
0e068276: bl        #0xe0682f0    ; -> 0xe0682f0
0e06827a: ldr.w     lr, [sp, #4]
0e06827e: ldrd      r2, r3, [sp, #8]
0e068282: add       sp, #0x10
0e068284: rsbs      r0, r0, #0
0e068286: sbc.w     r1, r1, r1, lsl #1
0e06828a: bx        lr

; loc_0e06828c
0e06828c: rsbs      r2, r2, #0
0e06828e: sbc.w     r3, r3, r3, lsl #1
0e068292: bl        #0xe0682f0    ; -> 0xe0682f0
0e068296: ldr.w     lr, [sp, #4]
0e06829a: ldrd      r2, r3, [sp, #8]
0e06829e: add       sp, #0x10
0e0682a0: rsbs      r2, r2, #0
0e0682a2: sbc.w     r3, r3, r3, lsl #1
0e0682a6: bx        lr
```

## `0xe0682a8` — ordinary_unsigned_divide_helper

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0682a8`–`0xe0682da`（50 B）；search_limit=`0xe06875c`；指令 17 条 / 50 B
- 调用 1 条；返回点 2 个；尾转移 0 条；跳转表 0 个
- 历史别名：`unsigned_divide64`、`ordinary_unsigned_divide_helper`

```asm
; ENTRY
0e0682a8: cbnz      r3, #0xe0682c0    ; -> 0xe0682c0
0e0682aa: cbnz      r2, #0xe0682c0    ; -> 0xe0682c0
0e0682ac: cmp       r1, #0
0e0682ae: it        eq
0e0682b0: cmp       r0, #0
0e0682b2: itt       ne
0e0682b4: mov.w     r1, #-1
0e0682b8: mov.w     r0, #-1
0e0682bc: b.w       #0xe0682d8    ; -> 0xe0682d8

; loc_0e0682c0
0e0682c0: sub.w     ip, sp, #8
0e0682c4: strd      ip, lr, [sp, #-0x10]!
0e0682c8: bl        #0xe0682f0    ; -> 0xe0682f0
0e0682cc: ldr.w     lr, [sp, #4]
0e0682d0: ldrd      r2, r3, [sp, #8]
0e0682d4: add       sp, #0x10
0e0682d6: bx        lr

; loc_0e0682d8
0e0682d8: bx        lr
```

## `0xe06875c` — periodic_speed_estimator

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06875c`–`0xe06886c`（272 B）；search_limit=`0xe06886c`；指令 93 条 / 268 B
- 调用 3 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06875c: push.w    {r4, r5, r6, r7, r8, lr}
0e068760: mov       r7, r3
0e068762: mov       r5, r0
0e068764: cmp       r0, #0
0e068766: beq       #0xe0687f0    ; -> 0xe0687f0
0e068768: cmp       r3, #0
0e06876a: it        eq
0e06876c: mov.w     r7, #0x3e8
0e068770: mov.w     lr, #0
0e068774: mov.w     r6, #0x40000000
0e068778: it        ne
0e06877a: mov       r7, r3
0e06877c: smull     r2, r3, r2, r2
0e068780: smlalbb   r2, r3, r1, r1

; loc_0e068784
0e068784: cmp       r2, lr
0e068786: sbcs.w    r1, r3, r6
0e06878a: blo       #0xe0687f4    ; -> 0xe0687f4
0e06878c: movs      r1, #0
0e06878e: mov       ip, r1

; loc_0e068790
0e068790: orrs.w    r0, lr, r6
0e068794: bne       #0xe068800    ; -> 0xe068800
0e068796: ldrh.w    r0, [r5, #0x40]
0e06879a: ldr       r4, [pc, #0xcc]
0e06879c: umull     r0, r1, r0, r1
0e0687a0: umull     r0, r6, r0, r4
0e0687a4: ldrh.w    r3, [r5, #0x42]
0e0687a8: mla       r1, r4, r1, r6
0e0687ac: umull     r2, r3, r3, r7
0e0687b0: bl        #0xe0682a8    ; -> ordinary_unsigned_divide_helper
0e0687b4: ldrb.w    r3, [r5, #0x46]
0e0687b8: cmp       r1, #0
0e0687ba: mov       r4, r0
0e0687bc: mov       r8, r1
0e0687be: itete     eq
0e0687c0: mov       r4, r0
0e0687c2: mov.w     r4, #-1
0e0687c6: mov       r8, r1
0e0687c8: mov.w     r8, #0
0e0687cc: cbz       r3, #0xe0687d6    ; -> 0xe0687d6
0e0687ce: movw      r3, #0x4e1f
0e0687d2: cmp       r7, r3
0e0687d4: bls       #0xe06883a    ; -> 0xe06883a

; loc_0e0687d6
0e0687d6: movs      r3, #1
0e0687d8: str       r4, [r5, #0x38]
0e0687da: strb.w    r3, [r5, #0x46]

; loc_0e0687de
0e0687de: mov       r0, r5
0e0687e0: ldr       r1, [r5, #0x38]
0e0687e2: bl        #0xe08006a    ; -> curve_interpolate
0e0687e6: ldrh      r3, [r5, #0x3e]
0e0687e8: cmp       r3, r0
0e0687ea: it        hs
0e0687ec: mov       r3, r0
0e0687ee: strh      r3, [r5, #0x3c]

; loc_0e0687f0
0e0687f0: pop.w     {r4, r5, r6, r7, r8, pc}

; loc_0e0687f4
0e0687f4: lsr.w     r0, lr, #2
0e0687f8: orr.w     lr, r0, r6, lsl #30
0e0687fc: lsrs      r6, r6, #2
0e0687fe: b         #0xe068784    ; -> 0xe068784

; loc_0e068800
0e068800: adds.w    r0, lr, r1
0e068804: adc.w     r4, r6, ip
0e068808: cmp       r2, r0
0e06880a: lsr.w     r1, r1, #1
0e06880e: sbcs.w    r8, r3, r4
0e068812: orr.w     r1, r1, ip, lsl #31
0e068816: lsr.w     ip, ip, #1
0e06881a: blo       #0xe06882e    ; -> 0xe06882e
0e06881c: subs      r0, r2, r0
0e06881e: sbc.w     r4, r3, r4
0e068822: mov       r2, r0
0e068824: mov       r3, r4
0e068826: adds.w    r1, lr, r1
0e06882a: adc.w     ip, r6, ip

; loc_0e06882e
0e06882e: lsr.w     r0, lr, #2
0e068832: orr.w     lr, r0, r6, lsl #30
0e068836: lsrs      r6, r6, #2
0e068838: b         #0xe068790    ; -> 0xe068790

; loc_0e06883a
0e06883a: movs      r3, #0
0e06883c: add.w     r2, r7, #0x3e8
0e068840: lsls      r0, r7, #0x10
0e068842: lsrs      r1, r7, #0x10
0e068844: bl        #0xe0682a8    ; -> ordinary_unsigned_divide_helper
0e068848: ldr       r6, [r5, #0x38]
0e06884a: subs      r4, r4, r6
0e06884c: sbc       r3, r8, #0
0e068850: muls      r3, r0, r3
0e068852: mla       r3, r4, r1, r3
0e068856: umull     r0, r4, r0, r4
0e06885a: add       r3, r4
0e06885c: lsrs      r0, r0, #0x10
0e06885e: orr.w     r0, r0, r3, lsl #16
0e068862: add       r6, r0
0e068864: str       r6, [r5, #0x38]
0e068866: b         #0xe0687de    ; -> 0xe0687de
```

## `0xe06886c` — optional_gain_transform

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06886c`–`0xe06893c`（208 B）；search_limit=`0xe06893c`；指令 76 条 / 202 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`history_transform_boundary`、`optional_gain_transform`

```asm
; ENTRY
0e06886c: push.w    {r4, r5, r6, r7, r8, sb, sl, lr}
0e068870: mov       ip, r1
0e068872: mov       r8, r2
0e068874: mov       r6, r3
0e068876: mov       r4, r0
0e068878: ldr       r5, [sp, #0x20]
0e06887a: cmp       r0, #0
0e06887c: beq       #0xe068912    ; -> 0xe068912
0e06887e: cmp       r3, #0
0e068880: beq       #0xe068912    ; -> 0xe068912
0e068882: cmp       r5, #0
0e068884: beq       #0xe068912    ; -> 0xe068912
0e068886: ldrb      r3, [r0]
0e068888: cmp       r3, #0
0e06888a: beq       #0xe068916    ; -> 0xe068916
0e06888c: ldrh      r7, [r0, #0x3c]

; loc_0e06888e
0e06888e: ldrh.w    r3, [r4, #0x44]
0e068892: ldr       r2, [r4, #0x30]
0e068894: cmp       r3, #1
0e068896: asr.w     r1, r2, #0x1f
0e06889a: it        lo
0e06889c: movs      r3, #1
0e06889e: smlal     r2, r1, ip, r7
0e0688a2: mov.w     sl, #0x64
0e0688a6: mov       sb, r2
0e0688a8: umull     sl, r3, r3, sl
0e0688ac: mov       r0, sb
0e0688ae: mov       r2, sl
0e0688b0: bl        #0xe068208    ; -> signed_divide64
0e0688b4: cmp.w     r0, #0x8000
0e0688b8: sbcs      r3, r1, #0
0e0688bc: bge       #0xe06891a    ; -> 0xe06891a
0e0688be: cmn.w     r0, #0x8000
0e0688c2: sbcs      r1, r1, #-1
0e0688c6: blt       #0xe068922    ; -> 0xe068922
0e0688c8: mls       r2, sl, r0, sb
0e0688cc: sxth      r0, r0

; loc_0e0688ce
0e0688ce: str       r2, [r4, #0x30]
0e0688d0: strh      r0, [r6]
0e0688d2: ldrh.w    r3, [r4, #0x44]
0e0688d6: mov.w     sb, #0x64
0e0688da: cmp       r3, #1
0e0688dc: it        lo
0e0688de: movs      r3, #1
0e0688e0: ldr       r6, [r4, #0x34]
0e0688e2: umull     sb, r3, r3, sb
0e0688e6: asrs      r1, r6, #0x1f
0e0688e8: smlal     r6, r1, r8, r7
0e0688ec: mov       r2, sb
0e0688ee: mov       r0, r6
0e0688f0: bl        #0xe068208    ; -> signed_divide64
0e0688f4: cmp.w     r0, #0x8000
0e0688f8: sbcs      r3, r1, #0
0e0688fc: bge       #0xe068928    ; -> 0xe068928
0e0688fe: cmn.w     r0, #0x8000
0e068902: sbcs      r1, r1, #-1
0e068906: blt       #0xe068930    ; -> 0xe068930
0e068908: mls       r6, sb, r0, r6
0e06890c: sxth      r0, r0

; loc_0e06890e
0e06890e: str       r6, [r4, #0x34]
0e068910: strh      r0, [r5]

; loc_0e068912
0e068912: pop.w     {r4, r5, r6, r7, r8, sb, sl, pc}

; loc_0e068916
0e068916: movs      r7, #0x64
0e068918: b         #0xe06888e    ; -> 0xe06888e

; loc_0e06891a
0e06891a: movs      r2, #0
0e06891c: movw      r0, #0x7fff
0e068920: b         #0xe0688ce    ; -> 0xe0688ce

; loc_0e068922
0e068922: movs      r2, #0
0e068924: ldr       r0, [pc, #0x10]
0e068926: b         #0xe0688ce    ; -> 0xe0688ce

; loc_0e068928
0e068928: movs      r6, #0
0e06892a: movw      r0, #0x7fff
0e06892e: b         #0xe06890e    ; -> 0xe06890e

; loc_0e068930
0e068930: movs      r6, #0
0e068932: ldr       r0, [pc, #4]
0e068934: b         #0xe06890e    ; -> 0xe06890e
```

## `0xe06893c` — effective_DPI_resolver

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06893c`–`0xe06899c`（96 B）；search_limit=`0xe06899c`；指令 32 条 / 78 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06893c: push      {r4, lr}
0e06893e: ldr       r3, [pc, #0x4c]
0e068940: ldrb      r3, [r3]
0e068942: cbz       r3, #0xe068962    ; -> 0xe068962
0e068944: ldr       r3, [pc, #0x48]
0e068946: ldrh      r3, [r3]
0e068948: strh      r3, [r1]
0e06894a: ldr       r3, [pc, #0x48]
0e06894c: ldrh      r3, [r3]
0e06894e: uxth      r3, r3

; loc_0e068950
0e068950: strh      r3, [r2]
0e068952: ldrh      r0, [r1]
0e068954: cbnz      r0, #0xe068960    ; -> 0xe068960
0e068956: cbnz      r3, #0xe068960    ; -> 0xe068960
0e068958: mov.w     r3, #0x640
0e06895c: strh      r3, [r1]
0e06895e: strh      r3, [r2]

; loc_0e068960
0e068960: pop       {r4, pc}

; loc_0e068962
0e068962: movs      r4, #0xe9
0e068964: ldr       r3, [pc, #0x30]
0e068966: mla       r0, r4, r0, r3
0e06896a: ldrb.w    r3, [r0, #0x5e]
0e06896e: adds      r0, #0x30
0e068970: cbz       r3, #0xe06897e    ; -> 0xe06897e
0e068972: ldrh.w    r3, [r0, #0xb]
0e068976: strh      r3, [r1]
0e068978: ldrh.w    r3, [r0, #0xd]
0e06897c: b         #0xe068950    ; -> 0xe068950

; loc_0e06897e
0e06897e: ldrh.w    r3, [r0, #7]
0e068982: strh      r3, [r1]
0e068984: ldrh.w    r3, [r0, #9]
0e068988: b         #0xe068950    ; -> 0xe068950
```

## `0xe06899c` — known_ordinary_curve_profile_flag_getter

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06899c`–`0xe0689c8`（44 B）；search_limit=`0xe0689c8`；指令 15 条 / 40 B
- 调用 0 条；返回点 2 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_profile_optional_flag`、`known_ordinary_curve_profile_flag_getter`

```asm
; ENTRY
0e06899c: cmp       r0, #2
0e06899e: bhi       #0xe0689c0    ; -> 0xe0689c0
0e0689a0: mrs       r3, basepri
0e0689a4: movs      r2, #0x60
0e0689a6: msr       basepri_max, r2
0e0689aa: isb       sy
0e0689ae: movs      r2, #0x1c
0e0689b0: muls      r0, r2, r0
0e0689b2: ldr       r2, [pc, #0x10]
0e0689b4: ldrb      r0, [r2, r0]
0e0689b6: msr       basepri, r3
0e0689ba: isb       sy
0e0689be: bx        lr

; loc_0e0689c0
0e0689c0: movs      r0, #0
0e0689c2: bx        lr
```

## `0xe0689c8` — ordinary_DPI_preparation

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0689c8`–`0xe068a5c`（148 B）；search_limit=`0xe068c0c`；指令 57 条 / 142 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0689c8: push.w    {r0, r1, r4, r5, r6, r7, r8, sb, sl, lr}
0e0689cc: mov       r8, r1
0e0689ce: mov       r7, r2
0e0689d0: add       r1, sp, #4
0e0689d2: add.w     r2, sp, #6
0e0689d6: mov       sb, r3
0e0689d8: mov       sl, r0
0e0689da: bl        #0xe06893c    ; -> effective_DPI_resolver
0e0689de: ldr       r3, [pc, #0x78]
0e0689e0: ldrh.w    r1, [sp, #6]
0e0689e4: ldrh.w    r6, [sp, #4]
0e0689e8: ldr       r3, [r3, #4]
0e0689ea: cmp       r1, r6
0e0689ec: mov       r5, r1
0e0689ee: it        lo
0e0689f0: mov       r5, r6
0e0689f2: cbz       r3, #0xe068a44    ; -> 0xe068a44
0e0689f4: ldrh.w    r4, [r3, #1]
0e0689f8: cmp       r4, #0
0e0689fa: it        eq
0e0689fc: mov       r4, r5

; loc_0e0689fe
0e0689fe: mov       r0, sl
0e068a00: bl        #0xe06899c    ; -> known_ordinary_curve_profile_flag_getter
0e068a04: cbz       r0, #0xe068a48    ; -> 0xe068a48
0e068a06: ubfx      r3, r4, #2, #0x10
0e068a0a: cmp       r5, r3
0e068a0c: bhi       #0xe068a48    ; -> 0xe068a48
0e068a0e: cmp       r4, #3
0e068a10: bls       #0xe068a48    ; -> 0xe068a48
0e068a12: lsls      r6, r6, #2
0e068a14: lsls      r0, r1, #2
0e068a16: cmp       r6, r4
0e068a18: it        hs
0e068a1a: mov       r6, r4
0e068a1c: cmp       r0, r4
0e068a1e: it        hs
0e068a20: mov       r0, r4
0e068a22: movs      r3, #4
0e068a24: strh.w    r6, [r8]
0e068a28: strh      r0, [r7]
0e068a2a: strh.w    r3, [sb]
0e068a2e: ldrh      r5, [r7]
0e068a30: ldrh.w    r3, [r8]
0e068a34: cmp       r5, r3
0e068a36: it        lo
0e068a38: mov       r5, r3

; loc_0e068a3a
0e068a3a: ldr       r3, [sp, #0x28]
0e068a3c: strh      r5, [r3]
0e068a3e: add       sp, #8
0e068a40: pop.w     {r4, r5, r6, r7, r8, sb, sl, pc}

; loc_0e068a44
0e068a44: mov       r4, r5
0e068a46: b         #0xe0689fe    ; -> 0xe0689fe

; loc_0e068a48
0e068a48: movs      r3, #1
0e068a4a: strh.w    r6, [r8]
0e068a4e: strh      r1, [r7]
0e068a50: strh.w    r3, [sb]
0e068a54: b         #0xe068a3a    ; -> 0xe068a3a
```

## `0xe068c0c` — motion_flag

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe068c0c`–`0xe068c18`（12 B）；search_limit=`0xe068c18`；指令 3 条 / 6 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e068c0c: ldr       r3, [pc, #4]
0e068c0e: ldrb      r0, [r3]
0e068c10: bx        lr
```

## `0xe068c18` — ordinary_DPI_apply

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe068c18`–`0xe068c98`（128 B）；search_limit=`0xe068c98`；指令 40 条 / 114 B
- 调用 6 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e068c18: movs      r2, #1
0e068c1a: push      {r4, r5, lr}
0e068c1c: ldr       r3, [pc, #0x6c]
0e068c1e: ldr       r4, [pc, #0x70]
0e068c20: sub       sp, #0x1c
0e068c22: strb      r2, [r3]
0e068c24: bl        #0xe068a5c    ; -> 0xe068a5c
0e068c28: ldrb      r0, [r4, #4]
0e068c2a: bl        #0xe06899c    ; -> known_ordinary_curve_profile_flag_getter
0e068c2e: cbnz      r0, #0xe068c82    ; -> 0xe068c82
0e068c30: bl        #0xe068a90    ; -> 0xe068a90

; loc_0e068c34
0e068c34: ldr       r5, [pc, #0x5c]
0e068c36: ldr       r3, [r5, #4]
0e068c38: cbz       r3, #0xe068c7e    ; -> 0xe068c7e
0e068c3a: ldr.w     r3, [r3, #0x13]
0e068c3e: cbz       r3, #0xe068c7e    ; -> 0xe068c7e
0e068c40: add.w     r3, sp, #0x12
0e068c44: str       r3, [sp]
0e068c46: ldrb      r0, [r4, #4]
0e068c48: add       r3, sp, #0x10
0e068c4a: add.w     r2, sp, #0xe
0e068c4e: add       r1, sp, #0xc
0e068c50: bl        #0xe0689c8    ; -> ordinary_DPI_preparation
0e068c54: ldrh.w    r0, [sp, #0xc]
0e068c58: ldrh.w    r1, [sp, #0xe]
0e068c5c: add.w     r3, sp, #0x16
0e068c60: add       r2, sp, #0x14
0e068c62: strh.w    r0, [sp, #0x14]
0e068c66: strh.w    r1, [sp, #0x16]
0e068c6a: bl        #0xe0730bc    ; -> ordinary_axis_coefficient_cap_selection
0e068c6e: ldr       r3, [r5, #4]
0e068c70: ldrh.w    r1, [sp, #0x16]
0e068c74: ldr.w     r3, [r3, #0x13]
0e068c78: ldrh.w    r0, [sp, #0x14]
0e068c7c: blx       r3

; loc_0e068c7e
0e068c7e: add       sp, #0x1c
0e068c80: pop       {r4, r5, pc}

; loc_0e068c82
0e068c82: ldrb      r0, [r4, #4]
0e068c84: bl        #0xe068b0c    ; -> 0xe068b0c
0e068c88: b         #0xe068c34    ; -> 0xe068c34
```

## `0xe068c98` — temporary_DPI_override_set

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe068c98`–`0xe068cb8`（32 B）；search_limit=`0xe068cb8`；指令 8 条 / 18 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e068c98: movs      r2, #1
0e068c9a: ldr       r3, [pc, #0x10]
0e068c9c: strh      r0, [r3]
0e068c9e: ldr       r3, [pc, #0x10]
0e068ca0: strh      r1, [r3]
0e068ca2: ldr       r3, [pc, #0x10]
0e068ca4: strb      r2, [r3]
0e068ca6: b.w       #0xe068c18    ; -> ordinary_DPI_apply
```

## `0xe068cb8` — temporary_DPI_override_clear

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe068cb8`–`0xe068cc8`（16 B）；search_limit=`0xe069228`；指令 4 条 / 10 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e068cb8: movs      r2, #0
0e068cba: ldr       r3, [pc, #8]
0e068cbc: strb      r2, [r3]
0e068cbe: b.w       #0xe068c18    ; -> ordinary_DPI_apply
```

## `0xe069228` — history_transform

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe069228`–`0xe0692dc`（180 B）；search_limit=`0xe0692dc`；指令 55 条 / 162 B
- 调用 0 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e069228: push      {r4, r5, r6, r7}
0e06922a: ldr       r5, [sp, #0x10]
0e06922c: cbz       r3, #0xe06923e    ; -> 0xe06923e
0e06922e: cbz       r5, #0xe06923e    ; -> 0xe06923e
0e069230: ldr       r4, [pc, #0x98]
0e069232: ldrb      r4, [r4]
0e069234: cbz       r4, #0xe06923a    ; -> 0xe06923a
0e069236: cmp       r0, #2
0e069238: bls       #0xe069242    ; -> 0xe069242

; loc_0e06923a
0e06923a: strh      r1, [r3]
0e06923c: strh      r2, [r5]

; loc_0e06923e
0e06923e: pop       {r4, r5, r6, r7}
0e069240: bx        lr

; loc_0e069242
0e069242: mrs       r6, basepri
0e069246: movs      r0, #0x60
0e069248: msr       basepri_max, r0
0e06924c: isb       sy
0e069250: ldr.w     ip, [pc, #0x7c]
0e069254: asrs      r4, r1, #0x1f
0e069256: ldr.w     r7, [ip]
0e06925a: adds      r0, r7, r1
0e06925c: adc.w     r4, r4, r7, asr #31
0e069260: cmp.w     r0, #-0x80000000
0e069264: sbcs      r7, r4, #0
0e069268: bge       #0xe0692b2    ; -> 0xe0692b2
0e06926a: cmp.w     r0, #-0x80000000
0e06926e: sbcs      r4, r4, #-1
0e069272: blt       #0xe0692b8    ; -> 0xe0692b8

; loc_0e069274
0e069274: str.w     r0, [ip]
0e069278: ldr.w     ip, [pc, #0x58]
0e06927c: asrs      r4, r2, #0x1f
0e06927e: ldr.w     r7, [ip]
0e069282: adds      r0, r7, r2
0e069284: adc.w     r4, r4, r7, asr #31
0e069288: cmp.w     r0, #-0x80000000
0e06928c: sbcs      r7, r4, #0
0e069290: bge       #0xe0692be    ; -> 0xe0692be
0e069292: cmp.w     r0, #-0x80000000
0e069296: sbcs      r4, r4, #-1
0e06929a: blt       #0xe0692c4    ; -> 0xe0692c4

; loc_0e06929c
0e06929c: str.w     r0, [ip]
0e0692a0: msr       basepri, r6
0e0692a4: isb       sy
0e0692a8: ldr       r0, [pc, #0x2c]
0e0692aa: str       r5, [sp, #0x10]
0e0692ac: pop       {r4, r5, r6, r7}
0e0692ae: b.w       #0xe06886c    ; -> optional_gain_transform

; loc_0e0692b2
0e0692b2: mvn       r0, #0x80000000
0e0692b6: b         #0xe069274    ; -> 0xe069274

; loc_0e0692b8
0e0692b8: mov.w     r0, #-0x80000000
0e0692bc: b         #0xe069274    ; -> 0xe069274

; loc_0e0692be
0e0692be: mvn       r0, #0x80000000
0e0692c2: b         #0xe06929c    ; -> 0xe06929c

; loc_0e0692c4
0e0692c4: mov.w     r0, #-0x80000000
0e0692c8: b         #0xe06929c    ; -> 0xe06929c
```

## `0xe0692dc` — ordinary_inactive_maintenance

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0692dc`–`0xe0693f0`（276 B）；search_limit=`0xe069ca4`；指令 86 条 / 230 B
- 调用 6 条；返回点 1 个；尾转移 1 条；跳转表 0 个
- 历史别名：`maintenance`、`ordinary_inactive_maintenance`

```asm
; ENTRY
0e0692dc: push      {r0, r1, r2, r4, r5, lr}
0e0692de: bl        #0xe068a5c    ; -> 0xe068a5c
0e0692e2: ldr       r3, [pc, #0xe0]
0e0692e4: movs      r1, #0x60
0e0692e6: ldrb      r4, [r3]
0e0692e8: ldr       r2, [pc, #0xdc]
0e0692ea: ldr       r3, [pc, #0xe0]
0e0692ec: and       r0, r4, #0xff
0e0692f0: cbnz      r4, #0xe06930e    ; -> 0xe06930e
0e0692f2: mrs       r4, basepri
0e0692f6: msr       basepri_max, r1
0e0692fa: isb       sy
0e0692fe: str       r0, [r2]
0e069300: str       r0, [r3]
0e069302: msr       basepri, r4
0e069306: isb       sy

; loc_0e06930a
0e06930a: add       sp, #0xc
0e06930c: pop       {r4, r5, pc}

; loc_0e06930e
0e06930e: mrs       r0, basepri
0e069312: msr       basepri_max, r1
0e069316: isb       sy
0e06931a: ldr       r4, [r2]
0e06931c: cmp.w     r4, #0x8000
0e069320: bge       #0xe0693ae    ; -> 0xe0693ae
0e069322: cmn.w     r4, #0x8000
0e069326: blt       #0xe0693b4    ; -> 0xe0693b4
0e069328: sxth      r4, r4

; loc_0e06932a
0e06932a: ldr       r5, [r3]
0e06932c: cmp.w     r5, #0x8000
0e069330: bge       #0xe0693b8    ; -> 0xe0693b8
0e069332: cmn.w     r5, #0x8000
0e069336: blt       #0xe0693be    ; -> 0xe0693be
0e069338: sxth      r5, r5

; loc_0e06933a
0e06933a: movs      r1, #0
0e06933c: str       r1, [r2]
0e06933e: str       r1, [r3]
0e069340: msr       basepri, r0
0e069344: isb       sy
0e069348: ldr       r3, [pc, #0x84]
0e06934a: ldrb      r0, [r3, #4]
0e06934c: bl        #0xe068b0c    ; -> 0xe068b0c
0e069350: mov       r2, r5
0e069352: mov       r1, r4
0e069354: mov.w     r3, #0x3e8
0e069358: ldr       r0, [pc, #0x78]
0e06935a: bl        #0xe06875c    ; -> periodic_speed_estimator
0e06935e: ldr       r0, [pc, #0x74]
0e069360: bl        #0xe08024a    ; -> 0xe08024a
0e069364: ldr       r3, [pc, #0x70]
0e069366: strh      r0, [r3]
0e069368: ldr       r0, [pc, #0x68]
0e06936a: bl        #0xe08025e    ; -> 0xe08025e
0e06936e: ldr       r3, [pc, #0x6c]
0e069370: movs      r2, #8
0e069372: strh      r0, [r3]
0e069374: mov       r1, sp
0e069376: mov.w     r0, #0x3e8
0e06937a: bl        #0xe069170    ; -> 0xe069170
0e06937e: cmp       r0, #0
0e069380: beq       #0xe06930a    ; -> 0xe06930a
0e069382: movs      r2, #1
0e069384: ldr       r3, [pc, #0x58]

; loc_0e069386
0e069386: ldaex     r1, [r3]
0e06938a: cmp       r1, #0
0e06938c: bne       #0xe069396    ; -> 0xe069396
0e06938e: stlex     r0, r2, [r3]
0e069392: cmp       r0, #0
0e069394: bne       #0xe069386    ; -> 0xe069386

; loc_0e069396
0e069396: bne       #0xe06930a    ; -> 0xe06930a
0e069398: mov       r3, sp
0e06939a: ldr       r2, [pc, #0x48]
0e06939c: ldm       r3!, {r0, r1}
0e06939e: str       r0, [r2]
0e0693a0: ldr       r0, [pc, #0x44]
0e0693a2: str       r1, [r2, #4]
0e0693a4: add       sp, #0xc
0e0693a6: pop.w     {r4, r5, lr}
0e0693aa: b.w       #0xe07da7c    ; -> 0xe07da7c

; loc_0e0693ae
0e0693ae: movw      r4, #0x7fff
0e0693b2: b         #0xe06932a    ; -> 0xe06932a

; loc_0e0693b4
0e0693b4: ldr       r4, [pc, #0x34]
0e0693b6: b         #0xe06932a    ; -> 0xe06932a

; loc_0e0693b8
0e0693b8: movw      r5, #0x7fff
0e0693bc: b         #0xe06933a    ; -> 0xe06933a

; loc_0e0693be
0e0693be: ldr       r5, [pc, #0x2c]
0e0693c0: b         #0xe06933a    ; -> 0xe06933a
```

## `0xe069ca4` — ordinary_button_work_init_0

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe069ca4`–`0xe069cb4`（16 B）；search_limit=`0xe069cb4`；指令 3 条 / 8 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e069ca4: ldr       r1, [pc, #4]
0e069ca6: ldr       r0, [pc, #8]
0e069ca8: b.w       #0xe08599e    ; -> ordinary_delayable_work_init
```

## `0xe069cb4` — ordinary_button_work_init_1

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe069cb4`–`0xe069cc4`（16 B）；search_limit=`0xe069cc4`；指令 3 条 / 8 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e069cb4: ldr       r1, [pc, #4]
0e069cb6: ldr       r0, [pc, #8]
0e069cb8: b.w       #0xe08599e    ; -> ordinary_delayable_work_init
```

## `0xe069cc4` — ordinary_button_work_init_2

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe069cc4`–`0xe069cd4`（16 B）；search_limit=`0xe069cd4`；指令 3 条 / 8 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e069cc4: ldr       r1, [pc, #4]
0e069cc6: ldr       r0, [pc, #8]
0e069cc8: b.w       #0xe08599e    ; -> ordinary_delayable_work_init
```

## `0xe069cd4` — ordinary_button_work_init_3

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe069cd4`–`0xe069ce4`（16 B）；search_limit=`0xe069ce4`；指令 3 条 / 8 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e069cd4: ldr       r1, [pc, #4]
0e069cd6: ldr       r0, [pc, #8]
0e069cd8: b.w       #0xe08599e    ; -> ordinary_delayable_work_init
```

## `0xe069ce4` — ordinary_button_work_init_4

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe069ce4`–`0xe069cf4`（16 B）；search_limit=`0xe069d78`；指令 3 条 / 8 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e069ce4: ldr       r1, [pc, #4]
0e069ce6: ldr       r0, [pc, #8]
0e069ce8: b.w       #0xe08599e    ; -> ordinary_delayable_work_init
```

## `0xe069d78` — ordinary_button_work_init_5

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe069d78`–`0xe069d88`（16 B）；search_limit=`0xe069d88`；指令 3 条 / 8 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e069d78: ldr       r1, [pc, #4]
0e069d7a: ldr       r0, [pc, #8]
0e069d7c: b.w       #0xe08599e    ; -> ordinary_delayable_work_init
```

## `0xe069d88` — ordinary_button_work_init_6

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe069d88`–`0xe069d98`（16 B）；search_limit=`0xe069e88`；指令 3 条 / 8 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e069d88: ldr       r1, [pc, #4]
0e069d8a: ldr       r0, [pc, #8]
0e069d8c: b.w       #0xe08599e    ; -> ordinary_delayable_work_init
```

## `0xe069e88` — ordinary_button_work_init_7

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe069e88`–`0xe069e98`（16 B）；search_limit=`0xe06a0a4`；指令 3 条 / 8 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e069e88: ldr       r1, [pc, #4]
0e069e8a: ldr       r0, [pc, #8]
0e069e8c: b.w       #0xe08599e    ; -> ordinary_delayable_work_init
```

## `0xe06a0a4` — post_status_a

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe06a0a4`–`0xe06a0dc`（56 B）；search_limit=`0xe06a0dc`；指令 17 条 / 44 B
- 调用 2 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e06a0a4: movs      r1, #0xe9
0e06a0a6: push      {r3, lr}
0e06a0a8: ldr       r3, [pc, #0x24]
0e06a0aa: ldrb      r2, [r3, #4]
0e06a0ac: mla       r3, r1, r2, r3
0e06a0b0: ldrb      r3, [r3, #0x1b]
0e06a0b2: cbz       r3, #0xe06a0ce    ; -> 0xe06a0ce
0e06a0b4: ldr       r0, [pc, #0x1c]
0e06a0b6: bl        #0xe0802e6    ; -> ordinary_button_state_atomic_get
0e06a0ba: cbnz      r0, #0xe06a0ce    ; -> 0xe06a0ce
0e06a0bc: movs      r1, #1
0e06a0be: ldr       r0, [pc, #0x14]
0e06a0c0: bl        #0xe080306    ; -> ordinary_button_state_atomic_set
0e06a0c4: pop.w     {r3, lr}
0e06a0c8: ldr       r0, [pc, #0xc]
0e06a0ca: b.w       #0xe07d750    ; -> ordinary_SPI_completion_sem_give

; loc_0e06a0ce
0e06a0ce: pop       {r3, pc}
```

## `0xe06a0dc` — post_status_b

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe06a0dc`–`0xe06a104`（40 B）；search_limit=`0xe06a104`；指令 12 条 / 32 B
- 调用 2 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e06a0dc: push      {r3, lr}
0e06a0de: ldr       r0, [pc, #0x1c]
0e06a0e0: bl        #0xe0802e6    ; -> ordinary_button_state_atomic_get
0e06a0e4: cmp       r0, #1
0e06a0e6: bne       #0xe06a0fa    ; -> 0xe06a0fa
0e06a0e8: movs      r1, #0
0e06a0ea: ldr       r0, [pc, #0x10]
0e06a0ec: bl        #0xe080306    ; -> ordinary_button_state_atomic_set
0e06a0f0: pop.w     {r3, lr}
0e06a0f4: ldr       r0, [pc, #8]
0e06a0f6: b.w       #0xe07d750    ; -> ordinary_SPI_completion_sem_give

; loc_0e06a0fa
0e06a0fa: pop       {r3, pc}
```

## `0xe06a104` — ordinary_button_alternate_wrapper_0

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe06a104`–`0xe06a224`（288 B）；search_limit=`0xe06a224`；指令 102 条 / 264 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 1 个
- 跳转表：
  - `0xe06a156` tbb bound=4 cases=5 table=`0xe06a15a`–`0xe06a15f`

```asm
; ENTRY
0e06a104: movs      r1, #0
0e06a106: push      {r3, r4, r5, r6, r7, lr}
0e06a108: ldr       r3, [pc, #0x108]
0e06a10a: ldr       r7, [pc, #0x10c]
0e06a10c: ldr       r4, [r3]
0e06a10e: ldr       r3, [pc, #0x10c]
0e06a110: ldr       r5, [r3]
0e06a112: ldrb      r3, [r4, #5]
0e06a114: ldr       r2, [r5]
0e06a116: adds      r3, #0x40
0e06a118: str.w     r1, [r2, r3, lsl #2]
0e06a11c: ldrb      r2, [r4, #5]
0e06a11e: ldr       r3, [r5]
0e06a120: add.w     r3, r3, r2, lsl #2
0e06a124: ldr.w     r2, [r3, #0x510]
0e06a128: bic       r2, r2, #0x30000
0e06a12c: str.w     r2, [r3, #0x510]
0e06a130: ldrb      r1, [r4, #2]
0e06a132: ldrb      r0, [r4, #1]
0e06a134: bl        #0xe069b00    ; -> 0xe069b00
0e06a138: mov       r1, r0
0e06a13a: mov       r6, r0
0e06a13c: ldrb      r0, [r4, #6]
0e06a13e: blx       r7
0e06a140: cmp       r0, #1
0e06a142: bne       #0xe06a150    ; -> 0xe06a150
0e06a144: ldrb      r2, [r4, #5]
0e06a146: ldr       r3, [r5]
0e06a148: lsls      r0, r2
0e06a14a: str.w     r0, [r3, #0x358]

; loc_0e06a14e
0e06a14e: pop       {r3, r4, r5, r6, r7, pc}

; loc_0e06a150
0e06a150: subs      r3, r0, #2
0e06a152: cmp       r3, #4
0e06a154: bhi       #0xe06a14e    ; -> 0xe06a14e
0e06a156: tbb       [pc, r3]

; loc_0e06a160
0e06a160: cmp       r6, #0
0e06a162: beq       #0xe06a1ca    ; -> 0xe06a1ca
0e06a164: movs      r1, #1
0e06a166: ldrb      r0, [r4, #6]
0e06a168: blx       r7

; loc_0e06a16a
0e06a16a: ldrb      r2, [r4, #5]
0e06a16c: ldr       r3, [r5]
0e06a16e: add.w     r3, r3, r2, lsl #2
0e06a172: ldr.w     r2, [r3, #0x510]
0e06a176: orr       r2, r2, #0x20000
0e06a17a: b         #0xe06a18c    ; -> 0xe06a18c

; loc_0e06a17c
0e06a17c: ldrb      r2, [r4, #5]
0e06a17e: ldr       r3, [r5]
0e06a180: add.w     r3, r3, r2, lsl #2
0e06a184: ldr.w     r2, [r3, #0x510]
0e06a188: orr       r2, r2, #0x30000

; loc_0e06a18c
0e06a18c: str.w     r2, [r3, #0x510]
0e06a190: movs      r3, #1
0e06a192: ldrb      r1, [r4, #5]
0e06a194: ldr       r2, [r5]
0e06a196: lsls      r3, r1
0e06a198: str.w     r3, [r2, #0x354]
0e06a19c: b         #0xe06a14e    ; -> 0xe06a14e

; loc_0e06a19e
0e06a19e: ldrb      r1, [r4, #2]
0e06a1a0: ldrb      r0, [r4, #1]
0e06a1a2: bl        #0xe069b00    ; -> 0xe069b00
0e06a1a6: mov       r6, r0
0e06a1a8: cmp       r0, #0
0e06a1aa: bne       #0xe06a16a    ; -> 0xe06a16a
0e06a1ac: mov       r1, r0
0e06a1ae: ldr       r3, [pc, #0x70]
0e06a1b0: ldrb      r0, [r4, #6]
0e06a1b2: blx       r3
0e06a1b4: cbnz      r0, #0xe06a1dc    ; -> 0xe06a1dc
0e06a1b6: ldrb      r2, [r4, #5]
0e06a1b8: ldr       r3, [r5]
0e06a1ba: add.w     r3, r3, r2, lsl #2
0e06a1be: ldr.w     r2, [r3, #0x510]
0e06a1c2: bic       r2, r2, #0x30000
0e06a1c6: str.w     r2, [r3, #0x510]

; loc_0e06a1ca
0e06a1ca: ldrb      r2, [r4, #5]
0e06a1cc: ldr       r3, [r5]
0e06a1ce: add.w     r3, r3, r2, lsl #2
0e06a1d2: ldr.w     r2, [r3, #0x510]
0e06a1d6: orr       r2, r2, #0x10000
0e06a1da: b         #0xe06a18c    ; -> 0xe06a18c

; loc_0e06a1dc
0e06a1dc: cmp       r0, #1
0e06a1de: bne       #0xe06a1f6    ; -> 0xe06a1f6
0e06a1e0: ldrb      r2, [r4, #5]
0e06a1e2: ldr       r3, [r5]
0e06a1e4: add.w     r3, r3, r2, lsl #2
0e06a1e8: ldr.w     r2, [r3, #0x510]
0e06a1ec: bic       r2, r2, #0x30000
0e06a1f0: str.w     r2, [r3, #0x510]
0e06a1f4: b         #0xe06a14e    ; -> 0xe06a14e

; loc_0e06a1f6
0e06a1f6: cmp       r0, #5
0e06a1f8: bne       #0xe06a14e    ; -> 0xe06a14e
0e06a1fa: movs      r3, #1
0e06a1fc: ldrb      r1, [r4, #5]
0e06a1fe: ldr       r2, [r5]
0e06a200: lsls      r3, r1
0e06a202: str.w     r3, [r2, #0x354]
0e06a206: ldrb      r3, [r4, #5]
0e06a208: ldr       r2, [r5]
0e06a20a: adds      r3, #0x40
0e06a20c: str.w     r6, [r2, r3, lsl #2]
0e06a210: b         #0xe06a14e    ; -> 0xe06a14e
```

## `0xe06a224` — ordinary_button_alternate_wrapper_1

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe06a224`–`0xe06a358`（308 B）；search_limit=`0xe06a358`；指令 108 条 / 284 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 1 个
- 跳转表：
  - `0xe06a276` tbb bound=4 cases=5 table=`0xe06a27a`–`0xe06a27f`

```asm
; ENTRY
0e06a224: movs      r1, #0
0e06a226: push      {r3, r4, r5, r6, r7, lr}
0e06a228: ldr       r3, [pc, #0x11c]
0e06a22a: ldr       r7, [pc, #0x120]
0e06a22c: ldr       r4, [r3]
0e06a22e: ldr       r3, [pc, #0x120]
0e06a230: ldr       r5, [r3]
0e06a232: ldrb      r3, [r4, #5]
0e06a234: ldr       r2, [r5]
0e06a236: adds      r3, #0x40
0e06a238: str.w     r1, [r2, r3, lsl #2]
0e06a23c: ldrb      r2, [r4, #5]
0e06a23e: ldr       r3, [r5]
0e06a240: add.w     r3, r3, r2, lsl #2
0e06a244: ldr.w     r2, [r3, #0x510]
0e06a248: bic       r2, r2, #0x30000
0e06a24c: str.w     r2, [r3, #0x510]
0e06a250: ldrb      r1, [r4, #2]
0e06a252: ldrb      r0, [r4, #1]
0e06a254: bl        #0xe069b00    ; -> 0xe069b00
0e06a258: mov       r1, r0
0e06a25a: mov       r6, r0
0e06a25c: ldrb      r0, [r4, #6]
0e06a25e: blx       r7
0e06a260: cmp       r0, #1
0e06a262: bne       #0xe06a270    ; -> 0xe06a270
0e06a264: ldrb      r2, [r4, #5]
0e06a266: ldr       r3, [r5]
0e06a268: lsls      r0, r2
0e06a26a: str.w     r0, [r3, #0x358]

; loc_0e06a26e
0e06a26e: pop       {r3, r4, r5, r6, r7, pc}

; loc_0e06a270
0e06a270: subs      r3, r0, #2
0e06a272: cmp       r3, #4
0e06a274: bhi       #0xe06a26e    ; -> 0xe06a26e
0e06a276: tbb       [pc, r3]

; loc_0e06a280
0e06a280: cmp       r6, #0
0e06a282: beq       #0xe06a2fe    ; -> 0xe06a2fe
0e06a284: movs      r1, #1
0e06a286: ldrb      r0, [r4, #6]
0e06a288: blx       r7

; loc_0e06a28a
0e06a28a: ldrb      r2, [r4, #5]
0e06a28c: ldr       r3, [r5]
0e06a28e: add.w     r3, r3, r2, lsl #2
0e06a292: ldr.w     r2, [r3, #0x510]
0e06a296: orr       r2, r2, #0x20000
0e06a29a: b         #0xe06a2ac    ; -> 0xe06a2ac

; loc_0e06a29c
0e06a29c: ldrb      r2, [r4, #5]
0e06a29e: ldr       r3, [r5]
0e06a2a0: add.w     r3, r3, r2, lsl #2
0e06a2a4: ldr.w     r2, [r3, #0x510]
0e06a2a8: orr       r2, r2, #0x30000

; loc_0e06a2ac
0e06a2ac: str.w     r2, [r3, #0x510]
0e06a2b0: movs      r3, #1
0e06a2b2: ldrb      r1, [r4, #5]
0e06a2b4: ldr       r2, [r5]
0e06a2b6: lsls      r3, r1
0e06a2b8: str.w     r3, [r2, #0x354]
0e06a2bc: b         #0xe06a26e    ; -> 0xe06a26e

; loc_0e06a2be
0e06a2be: ldrb      r2, [r4, #5]
0e06a2c0: ldr       r3, [r5]
0e06a2c2: add.w     r3, r3, r2, lsl #2
0e06a2c6: ldr.w     r2, [r3, #0x510]
0e06a2ca: orr       r2, r2, #0x20000
0e06a2ce: str.w     r2, [r3, #0x510]
0e06a2d2: ldrb      r1, [r4, #2]
0e06a2d4: ldrb      r0, [r4, #1]
0e06a2d6: bl        #0xe069b00    ; -> 0xe069b00
0e06a2da: mov       r6, r0
0e06a2dc: cmp       r0, #0
0e06a2de: bne       #0xe06a28a    ; -> 0xe06a28a
0e06a2e0: mov       r1, r0
0e06a2e2: ldr       r3, [pc, #0x70]
0e06a2e4: ldrb      r0, [r4, #6]
0e06a2e6: blx       r3
0e06a2e8: cbnz      r0, #0xe06a310    ; -> 0xe06a310
0e06a2ea: ldrb      r2, [r4, #5]
0e06a2ec: ldr       r3, [r5]
0e06a2ee: add.w     r3, r3, r2, lsl #2
0e06a2f2: ldr.w     r2, [r3, #0x510]
0e06a2f6: bic       r2, r2, #0x30000
0e06a2fa: str.w     r2, [r3, #0x510]

; loc_0e06a2fe
0e06a2fe: ldrb      r2, [r4, #5]
0e06a300: ldr       r3, [r5]
0e06a302: add.w     r3, r3, r2, lsl #2
0e06a306: ldr.w     r2, [r3, #0x510]
0e06a30a: orr       r2, r2, #0x10000
0e06a30e: b         #0xe06a2ac    ; -> 0xe06a2ac

; loc_0e06a310
0e06a310: cmp       r0, #1
0e06a312: bne       #0xe06a32a    ; -> 0xe06a32a
0e06a314: ldrb      r2, [r4, #5]
0e06a316: ldr       r3, [r5]
0e06a318: add.w     r3, r3, r2, lsl #2
0e06a31c: ldr.w     r2, [r3, #0x510]
0e06a320: bic       r2, r2, #0x30000
0e06a324: str.w     r2, [r3, #0x510]
0e06a328: b         #0xe06a26e    ; -> 0xe06a26e

; loc_0e06a32a
0e06a32a: cmp       r0, #5
0e06a32c: bne       #0xe06a26e    ; -> 0xe06a26e
0e06a32e: movs      r3, #1
0e06a330: ldrb      r1, [r4, #5]
0e06a332: ldr       r2, [r5]
0e06a334: lsls      r3, r1
0e06a336: str.w     r3, [r2, #0x354]
0e06a33a: ldrb      r3, [r4, #5]
0e06a33c: ldr       r2, [r5]
0e06a33e: adds      r3, #0x40
0e06a340: str.w     r6, [r2, r3, lsl #2]
0e06a344: b         #0xe06a26e    ; -> 0xe06a26e
```

## `0xe06a358` — ordinary_button_continuation_wrapper_2

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06a358`–`0xe06a3a8`（80 B）；search_limit=`0xe06a3a8`；指令 30 条 / 62 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06a358: push      {r4, r5, r6, lr}
0e06a35a: ldr       r3, [pc, #0x3c]
0e06a35c: ldr       r6, [pc, #0x3c]
0e06a35e: ldr       r5, [r3]
0e06a360: ldr       r3, [pc, #0x3c]
0e06a362: ldrb      r0, [r5, #6]
0e06a364: ldrb      r4, [r3]
0e06a366: uxtb      r4, r4
0e06a368: mov       r1, r4
0e06a36a: blx       r6
0e06a36c: cmp       r0, #1
0e06a36e: beq       #0xe06a378    ; -> 0xe06a378
0e06a370: cmp       r0, #3
0e06a372: beq       #0xe06a37a    ; -> 0xe06a37a
0e06a374: cmp       r0, #4
0e06a376: beq       #0xe06a38a    ; -> 0xe06a38a

; loc_0e06a378
0e06a378: pop       {r4, r5, r6, pc}

; loc_0e06a37a
0e06a37a: cmp       r4, #0
0e06a37c: beq       #0xe06a378    ; -> 0xe06a378
0e06a37e: movs      r1, #1
0e06a380: mov       r3, r6
0e06a382: ldrb      r0, [r5, #6]

; loc_0e06a384
0e06a384: pop.w     {r4, r5, r6, lr}
0e06a388: bx        r3

; loc_0e06a38a
0e06a38a: cmp       r4, #0
0e06a38c: bne       #0xe06a378    ; -> 0xe06a378
0e06a38e: mov       r1, r4
0e06a390: ldrb      r0, [r5, #6]
0e06a392: ldr       r3, [pc, #0x10]
0e06a394: b         #0xe06a384    ; -> 0xe06a384
```

## `0xe06a3a8` — ordinary_button_continuation_wrapper_3

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06a3a8`–`0xe06a3f8`（80 B）；search_limit=`0xe06a3f8`；指令 30 条 / 62 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06a3a8: push      {r4, r5, r6, lr}
0e06a3aa: ldr       r3, [pc, #0x3c]
0e06a3ac: ldr       r6, [pc, #0x3c]
0e06a3ae: ldr       r5, [r3]
0e06a3b0: ldr       r3, [pc, #0x3c]
0e06a3b2: ldrb      r0, [r5, #6]
0e06a3b4: ldrb      r4, [r3]
0e06a3b6: uxtb      r4, r4
0e06a3b8: mov       r1, r4
0e06a3ba: blx       r6
0e06a3bc: cmp       r0, #1
0e06a3be: beq       #0xe06a3c8    ; -> 0xe06a3c8
0e06a3c0: cmp       r0, #3
0e06a3c2: beq       #0xe06a3ca    ; -> 0xe06a3ca
0e06a3c4: cmp       r0, #4
0e06a3c6: beq       #0xe06a3da    ; -> 0xe06a3da

; loc_0e06a3c8
0e06a3c8: pop       {r4, r5, r6, pc}

; loc_0e06a3ca
0e06a3ca: cmp       r4, #0
0e06a3cc: beq       #0xe06a3c8    ; -> 0xe06a3c8
0e06a3ce: movs      r1, #1
0e06a3d0: mov       r3, r6
0e06a3d2: ldrb      r0, [r5, #6]

; loc_0e06a3d4
0e06a3d4: pop.w     {r4, r5, r6, lr}
0e06a3d8: bx        r3

; loc_0e06a3da
0e06a3da: cmp       r4, #0
0e06a3dc: bne       #0xe06a3c8    ; -> 0xe06a3c8
0e06a3de: mov       r1, r4
0e06a3e0: ldrb      r0, [r5, #6]
0e06a3e2: ldr       r3, [pc, #0x10]
0e06a3e4: b         #0xe06a3d4    ; -> 0xe06a3d4
```

## `0xe06a3f8` — ordinary_button_continuation_wrapper_4

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06a3f8`–`0xe06a450`（88 B）；search_limit=`0xe06a450`；指令 34 条 / 74 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06a3f8: push      {r4, r5, r6, lr}
0e06a3fa: ldr       r3, [pc, #0x48]
0e06a3fc: ldr       r6, [pc, #0x48]
0e06a3fe: ldr       r4, [r3]
0e06a400: ldrb      r1, [r4, #2]
0e06a402: ldrb      r0, [r4, #1]
0e06a404: bl        #0xe069b00    ; -> 0xe069b00
0e06a408: mov       r1, r0
0e06a40a: mov       r5, r0
0e06a40c: ldrb      r0, [r4, #6]
0e06a40e: blx       r6
0e06a410: cmp       r0, #1
0e06a412: beq       #0xe06a41c    ; -> 0xe06a41c
0e06a414: cmp       r0, #3
0e06a416: beq       #0xe06a41e    ; -> 0xe06a41e
0e06a418: cmp       r0, #4
0e06a41a: beq       #0xe06a42e    ; -> 0xe06a42e

; loc_0e06a41c
0e06a41c: pop       {r4, r5, r6, pc}

; loc_0e06a41e
0e06a41e: cmp       r5, #0
0e06a420: beq       #0xe06a41c    ; -> 0xe06a41c
0e06a422: movs      r1, #1
0e06a424: mov       r3, r6
0e06a426: ldrb      r0, [r4, #6]

; loc_0e06a428
0e06a428: pop.w     {r4, r5, r6, lr}
0e06a42c: bx        r3

; loc_0e06a42e
0e06a42e: ldrb      r1, [r4, #2]
0e06a430: ldrb      r0, [r4, #1]
0e06a432: bl        #0xe069b00    ; -> 0xe069b00
0e06a436: mov       r1, r0
0e06a438: cmp       r0, #0
0e06a43a: bne       #0xe06a41c    ; -> 0xe06a41c
0e06a43c: ldrb      r0, [r4, #6]
0e06a43e: ldr       r3, [pc, #0xc]
0e06a440: b         #0xe06a428    ; -> 0xe06a428
```

## `0xe06a450` — ordinary_button_continuation_wrapper_5

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06a450`–`0xe06a4a8`（88 B）；search_limit=`0xe06a4a8`；指令 34 条 / 74 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06a450: push      {r4, r5, r6, lr}
0e06a452: ldr       r3, [pc, #0x48]
0e06a454: ldr       r6, [pc, #0x48]
0e06a456: ldr       r4, [r3]
0e06a458: ldrb      r1, [r4, #2]
0e06a45a: ldrb      r0, [r4, #1]
0e06a45c: bl        #0xe069b00    ; -> 0xe069b00
0e06a460: mov       r1, r0
0e06a462: mov       r5, r0
0e06a464: ldrb      r0, [r4, #6]
0e06a466: blx       r6
0e06a468: cmp       r0, #1
0e06a46a: beq       #0xe06a474    ; -> 0xe06a474
0e06a46c: cmp       r0, #3
0e06a46e: beq       #0xe06a476    ; -> 0xe06a476
0e06a470: cmp       r0, #4
0e06a472: beq       #0xe06a486    ; -> 0xe06a486

; loc_0e06a474
0e06a474: pop       {r4, r5, r6, pc}

; loc_0e06a476
0e06a476: cmp       r5, #0
0e06a478: beq       #0xe06a474    ; -> 0xe06a474
0e06a47a: movs      r1, #1
0e06a47c: mov       r3, r6
0e06a47e: ldrb      r0, [r4, #6]

; loc_0e06a480
0e06a480: pop.w     {r4, r5, r6, lr}
0e06a484: bx        r3

; loc_0e06a486
0e06a486: ldrb      r1, [r4, #2]
0e06a488: ldrb      r0, [r4, #1]
0e06a48a: bl        #0xe069b00    ; -> 0xe069b00
0e06a48e: mov       r1, r0
0e06a490: cmp       r0, #0
0e06a492: bne       #0xe06a474    ; -> 0xe06a474
0e06a494: ldrb      r0, [r4, #6]
0e06a496: ldr       r3, [pc, #0xc]
0e06a498: b         #0xe06a480    ; -> 0xe06a480
```

## `0xe06a4a8` — ordinary_button_continuation_wrapper_6

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06a4a8`–`0xe06a500`（88 B）；search_limit=`0xe06a500`；指令 34 条 / 74 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06a4a8: push      {r4, r5, r6, lr}
0e06a4aa: ldr       r3, [pc, #0x48]
0e06a4ac: ldr       r6, [pc, #0x48]
0e06a4ae: ldr       r4, [r3]
0e06a4b0: ldrb      r1, [r4, #2]
0e06a4b2: ldrb      r0, [r4, #1]
0e06a4b4: bl        #0xe069b00    ; -> 0xe069b00
0e06a4b8: mov       r1, r0
0e06a4ba: mov       r5, r0
0e06a4bc: ldrb      r0, [r4, #6]
0e06a4be: blx       r6
0e06a4c0: cmp       r0, #1
0e06a4c2: beq       #0xe06a4cc    ; -> 0xe06a4cc
0e06a4c4: cmp       r0, #3
0e06a4c6: beq       #0xe06a4ce    ; -> 0xe06a4ce
0e06a4c8: cmp       r0, #4
0e06a4ca: beq       #0xe06a4de    ; -> 0xe06a4de

; loc_0e06a4cc
0e06a4cc: pop       {r4, r5, r6, pc}

; loc_0e06a4ce
0e06a4ce: cmp       r5, #0
0e06a4d0: beq       #0xe06a4cc    ; -> 0xe06a4cc
0e06a4d2: movs      r1, #1
0e06a4d4: mov       r3, r6
0e06a4d6: ldrb      r0, [r4, #6]

; loc_0e06a4d8
0e06a4d8: pop.w     {r4, r5, r6, lr}
0e06a4dc: bx        r3

; loc_0e06a4de
0e06a4de: ldrb      r1, [r4, #2]
0e06a4e0: ldrb      r0, [r4, #1]
0e06a4e2: bl        #0xe069b00    ; -> 0xe069b00
0e06a4e6: mov       r1, r0
0e06a4e8: cmp       r0, #0
0e06a4ea: bne       #0xe06a4cc    ; -> 0xe06a4cc
0e06a4ec: ldrb      r0, [r4, #6]
0e06a4ee: ldr       r3, [pc, #0xc]
0e06a4f0: b         #0xe06a4d8    ; -> 0xe06a4d8
```

## `0xe06a500` — ordinary_button_continuation_wrapper_7

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06a500`–`0xe06a558`（88 B）；search_limit=`0xe06ab28`；指令 34 条 / 74 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06a500: push      {r4, r5, r6, lr}
0e06a502: ldr       r3, [pc, #0x48]
0e06a504: ldr       r6, [pc, #0x48]
0e06a506: ldr       r4, [r3]
0e06a508: ldrb      r1, [r4, #2]
0e06a50a: ldrb      r0, [r4, #1]
0e06a50c: bl        #0xe069b00    ; -> 0xe069b00
0e06a510: mov       r1, r0
0e06a512: mov       r5, r0
0e06a514: ldrb      r0, [r4, #6]
0e06a516: blx       r6
0e06a518: cmp       r0, #1
0e06a51a: beq       #0xe06a524    ; -> 0xe06a524
0e06a51c: cmp       r0, #3
0e06a51e: beq       #0xe06a526    ; -> 0xe06a526
0e06a520: cmp       r0, #4
0e06a522: beq       #0xe06a536    ; -> 0xe06a536

; loc_0e06a524
0e06a524: pop       {r4, r5, r6, pc}

; loc_0e06a526
0e06a526: cmp       r5, #0
0e06a528: beq       #0xe06a524    ; -> 0xe06a524
0e06a52a: movs      r1, #1
0e06a52c: mov       r3, r6
0e06a52e: ldrb      r0, [r4, #6]

; loc_0e06a530
0e06a530: pop.w     {r4, r5, r6, lr}
0e06a534: bx        r3

; loc_0e06a536
0e06a536: ldrb      r1, [r4, #2]
0e06a538: ldrb      r0, [r4, #1]
0e06a53a: bl        #0xe069b00    ; -> 0xe069b00
0e06a53e: mov       r1, r0
0e06a540: cmp       r0, #0
0e06a542: bne       #0xe06a524    ; -> 0xe06a524
0e06a544: ldrb      r0, [r4, #6]
0e06a546: ldr       r3, [pc, #0xc]
0e06a548: b         #0xe06a530    ; -> 0xe06a530
```

## `0xe06ab28` — ordinary_button_workqueue_setup

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06ab28`–`0xe06ab78`（80 B）；search_limit=`0xe06abe8`；指令 22 条 / 70 B
- 调用 10 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e06ab28: push      {r0, r1, r4, lr}
0e06ab2a: ldr       r4, [pc, #0x44]
0e06ab2c: mov       r0, r4
0e06ab2e: bl        #0xe085992    ; -> 0xe085992
0e06ab32: movs      r3, #0
0e06ab34: mov.w     r2, #0x800
0e06ab38: mov       r0, r4
0e06ab3a: ldr       r1, [pc, #0x38]
0e06ab3c: str       r3, [sp]
0e06ab3e: movs      r3, #5
0e06ab40: bl        #0xe07da88    ; -> 0xe07da88
0e06ab44: bl        #0xe069ca4    ; -> ordinary_button_work_init_0
0e06ab48: bl        #0xe069cb4    ; -> ordinary_button_work_init_1
0e06ab4c: bl        #0xe069cc4    ; -> ordinary_button_work_init_2
0e06ab50: bl        #0xe069cd4    ; -> ordinary_button_work_init_3
0e06ab54: bl        #0xe06ab18    ; -> 0xe06ab18
0e06ab58: bl        #0xe069ce4    ; -> ordinary_button_work_init_4
0e06ab5c: bl        #0xe069d78    ; -> ordinary_button_work_init_5
0e06ab60: bl        #0xe069d88    ; -> ordinary_button_work_init_6
0e06ab64: add       sp, #8
0e06ab66: pop.w     {r4, lr}
0e06ab6a: b.w       #0xe069e88    ; -> ordinary_button_work_init_7
```

## `0xe06abe8` — ordinary_button_stop_cleanup_prefix

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06abe8`–`0xe06acd8`（240 B）；search_limit=`0xe06ad60`；指令 73 条 / 190 B
- 调用 14 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e06abe8: push      {r0, r1, r4, r5, r6, lr}
0e06abea: ldr       r0, [pc, #0xbc]
0e06abec: bl        #0xe0859ba    ; -> ordinary_async_delayable_cancel
0e06abf0: ldr       r0, [pc, #0xb8]
0e06abf2: bl        #0xe0859ba    ; -> ordinary_async_delayable_cancel
0e06abf6: ldr       r0, [pc, #0xb8]
0e06abf8: bl        #0xe0859ba    ; -> ordinary_async_delayable_cancel
0e06abfc: ldr       r0, [pc, #0xb4]
0e06abfe: bl        #0xe0859ba    ; -> ordinary_async_delayable_cancel
0e06ac02: ldr       r0, [pc, #0xb4]
0e06ac04: bl        #0xe0859ba    ; -> ordinary_async_delayable_cancel
0e06ac08: ldr       r0, [pc, #0xb0]
0e06ac0a: bl        #0xe0859ba    ; -> ordinary_async_delayable_cancel
0e06ac0e: ldr       r0, [pc, #0xb0]
0e06ac10: bl        #0xe0859ba    ; -> ordinary_async_delayable_cancel
0e06ac14: ldr       r0, [pc, #0xac]
0e06ac16: bl        #0xe0859ba    ; -> ordinary_async_delayable_cancel
0e06ac1a: movs      r6, #0xc
0e06ac1c: movs      r3, #2
0e06ac1e: movs      r1, #0
0e06ac20: movs      r5, #1
0e06ac22: ldr       r4, [pc, #0xa4]

; loc_0e06ac24
0e06ac24: mul       r0, r6, r3
0e06ac28: adds      r3, #1
0e06ac2a: adds      r2, r4, r0
0e06ac2c: cmp       r3, #8
0e06ac2e: strb      r1, [r2, #1]
0e06ac30: strb      r5, [r4, r0]
0e06ac32: strb      r1, [r2, #0xa]
0e06ac34: strb      r1, [r2, #0xb]
0e06ac36: bne       #0xe06ac24    ; -> 0xe06ac24
0e06ac38: ldr       r0, [pc, #0x90]
0e06ac3a: movs      r1, #0
0e06ac3c: bl        #0xe080306    ; -> ordinary_button_state_atomic_set
0e06ac40: ldr       r0, [pc, #0x8c]
0e06ac42: bl        #0xe0802e6    ; -> ordinary_button_state_atomic_get
0e06ac46: uxtb      r0, r0
0e06ac48: cmp       r0, #1
0e06ac4a: beq       #0xe06ac56    ; -> 0xe06ac56
0e06ac4c: tst.w     r0, #0xfd
0e06ac50: bne       #0xe06ac56    ; -> 0xe06ac56
0e06ac52: bl        #0xe06aa04    ; -> 0xe06aa04

; loc_0e06ac56
0e06ac56: ldr       r5, [pc, #0x7c]
0e06ac58: add       r0, sp, #4
0e06ac5a: ldrh.w    r4, [r5, #0x42]
0e06ac5e: str       r4, [sp, #4]
0e06ac60: bl        #0xe069ae0    ; -> 0xe069ae0
0e06ac64: ldr       r3, [sp, #4]
0e06ac66: ldr       r1, [r0, #0xc]
0e06ac68: mov       r0, r4
0e06ac6a: lsrs      r1, r3
0e06ac6c: ands      r1, r1, #1
0e06ac70: itee      eq
0e06ac72: movs      r2, #2
0e06ac74: movs      r2, #3
0e06ac76: movs      r1, #0
0e06ac78: bl        #0xe069c48    ; -> 0xe069c48
0e06ac7c: ldrh.w    r4, [r5, #0x49]
0e06ac80: add       r0, sp, #4
0e06ac82: str       r4, [sp, #4]
0e06ac84: bl        #0xe069ae0    ; -> 0xe069ae0
0e06ac88: ldr       r3, [sp, #4]
0e06ac8a: ldr       r1, [r0, #0xc]
0e06ac8c: mov       r0, r4
0e06ac8e: lsrs      r1, r3
0e06ac90: ands      r1, r1, #1
0e06ac94: itee      eq
0e06ac96: movs      r2, #2
0e06ac98: movs      r2, #3
0e06ac9a: movs      r1, #0
0e06ac9c: add       sp, #8
0e06ac9e: pop.w     {r4, r5, r6, lr}
0e06aca2: b.w       #0xe069c48    ; -> 0xe069c48
```

## `0xe06ad60` — ordinary_button_start_init_prefix

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06ad60`–`0xe06afb4`（596 B）；search_limit=`0xe06b18c`；指令 182 条 / 444 B
- 调用 19 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06ad60: push      {r4, r5, r6, r7, lr}
0e06ad62: sub       sp, #0x24
0e06ad64: mrs       r6, basepri
0e06ad68: movs      r2, #0x60
0e06ad6a: msr       basepri_max, r2
0e06ad6e: isb       sy
0e06ad72: movs      r1, #0
0e06ad74: ldr       r0, [pc, #0x1a4]
0e06ad76: bl        #0xe08864a    ; -> ordinary_byte_fill
0e06ad7a: movs      r3, #0
0e06ad7c: movs      r7, #0xc
0e06ad7e: movs      r0, #1
0e06ad80: mov       r4, r3
0e06ad82: ldr       r1, [pc, #0x198]

; loc_0e06ad84
0e06ad84: mul       r2, r7, r3
0e06ad88: adds      r3, #1
0e06ad8a: adds      r5, r1, r2
0e06ad8c: cmp       r3, #8
0e06ad8e: strb      r0, [r5, #9]
0e06ad90: strb      r4, [r5, #0xa]
0e06ad92: strb      r0, [r1, r2]
0e06ad94: bne       #0xe06ad84    ; -> 0xe06ad84
0e06ad96: bl        #0xe06ab28    ; -> ordinary_button_workqueue_setup
0e06ad9a: movs      r2, #0
0e06ad9c: movs      r3, #0
0e06ad9e: strd      r2, r3, [sp, #0x18]
0e06ada2: movs      r3, #5
0e06ada4: mov.w     r2, #0x400
0e06ada8: strd      r4, r3, [sp, #8]
0e06adac: strd      r4, r4, [sp]
0e06adb0: ldr       r3, [pc, #0x16c]
0e06adb2: ldr       r1, [pc, #0x170]
0e06adb4: str       r4, [sp, #0x10]
0e06adb6: ldr       r0, [pc, #0x170]
0e06adb8: bl        #0xe07dc50    ; -> 0xe07dc50
0e06adbc: ldr       r1, [pc, #0x16c]
0e06adbe: ldr       r0, [pc, #0x168]
0e06adc0: bl        #0xe0859ec    ; -> 0xe0859ec
0e06adc4: ldr       r0, [pc, #0x160]
0e06adc6: bl        #0xe07e31c    ; -> 0xe07e31c
0e06adca: ldr       r4, [pc, #0x164]
0e06adcc: ldr       r3, [pc, #0x164]
0e06adce: ldr       r5, [pc, #0x168]
0e06add0: str       r4, [r3]
0e06add2: ldr       r3, [pc, #0x168]
0e06add4: str       r5, [r3]
0e06add6: ldrb      r3, [r4, #5]
0e06add8: cmp       r3, #0xff
0e06adda: beq       #0xe06ade4    ; -> 0xe06ade4
0e06addc: mov       r0, r5
0e06adde: adds      r1, r4, #5
0e06ade0: bl        #0xe07aed8    ; -> 0xe07aed8

; loc_0e06ade4
0e06ade4: ldr       r3, [pc, #0x158]
0e06ade6: ldr       r1, [pc, #0x15c]
0e06ade8: str       r1, [r3]
0e06adea: ldr       r3, [pc, #0x15c]
0e06adec: str       r5, [r3]
0e06adee: ldrb      r3, [r4, #0xc]
0e06adf0: cmp       r3, #0xff
0e06adf2: beq       #0xe06adfc    ; -> 0xe06adfc
0e06adf4: ldr       r0, [pc, #0x140]
0e06adf6: adds      r1, #5
0e06adf8: bl        #0xe07aed8    ; -> 0xe07aed8

; loc_0e06adfc
0e06adfc: ldr       r3, [pc, #0x14c]
0e06adfe: ldr       r1, [pc, #0x150]
0e06ae00: str       r1, [r3]
0e06ae02: ldr       r3, [pc, #0x150]
0e06ae04: str       r5, [r3]
0e06ae06: ldrb      r3, [r4, #0x13]
0e06ae08: cmp       r3, #0xff
0e06ae0a: beq       #0xe06ae14    ; -> 0xe06ae14
0e06ae0c: ldr       r0, [pc, #0x128]
0e06ae0e: adds      r1, #5
0e06ae10: bl        #0xe07aed8    ; -> 0xe07aed8

; loc_0e06ae14
0e06ae14: ldr       r3, [pc, #0x140]
0e06ae16: ldr       r1, [pc, #0x144]
0e06ae18: str       r1, [r3]
0e06ae1a: ldr       r3, [pc, #0x144]
0e06ae1c: str       r5, [r3]
0e06ae1e: ldrb      r3, [r4, #0x1a]
0e06ae20: cmp       r3, #0xff
0e06ae22: beq       #0xe06ae2c    ; -> 0xe06ae2c
0e06ae24: ldr       r0, [pc, #0x110]
0e06ae26: adds      r1, #5
0e06ae28: bl        #0xe07aed8    ; -> 0xe07aed8

; loc_0e06ae2c
0e06ae2c: ldr       r3, [pc, #0x134]
0e06ae2e: ldr       r1, [pc, #0x138]
0e06ae30: str       r1, [r3]
0e06ae32: ldr       r3, [pc, #0x138]
0e06ae34: str       r5, [r3]
0e06ae36: ldrb.w    r3, [r4, #0x21]
0e06ae3a: cmp       r3, #0xff
0e06ae3c: beq       #0xe06ae46    ; -> 0xe06ae46
0e06ae3e: ldr       r0, [pc, #0xf8]
0e06ae40: adds      r1, #5
0e06ae42: bl        #0xe07aed8    ; -> 0xe07aed8

; loc_0e06ae46
0e06ae46: movs      r1, #1
0e06ae48: ldr       r0, [pc, #0x124]
0e06ae4a: bl        #0xe080306    ; -> ordinary_button_state_atomic_set
0e06ae4e: ldr       r3, [pc, #0x124]
0e06ae50: ldr       r1, [pc, #0x124]
0e06ae52: str       r1, [r3]
0e06ae54: ldr       r3, [pc, #0x124]
0e06ae56: str       r5, [r3]
0e06ae58: ldrb.w    r3, [r4, #0x28]
0e06ae5c: cmp       r3, #0xff
0e06ae5e: beq       #0xe06ae68    ; -> 0xe06ae68
0e06ae60: ldr       r0, [pc, #0xd4]
0e06ae62: adds      r1, #5
0e06ae64: bl        #0xe07aed8    ; -> 0xe07aed8

; loc_0e06ae68
0e06ae68: ldr       r3, [pc, #0x114]
0e06ae6a: ldr       r1, [pc, #0x118]
0e06ae6c: str       r1, [r3]
0e06ae6e: ldr       r3, [pc, #0x118]
0e06ae70: str       r5, [r3]
0e06ae72: ldrb.w    r3, [r4, #0x2f]
0e06ae76: cmp       r3, #0xff
0e06ae78: beq       #0xe06ae82    ; -> 0xe06ae82
0e06ae7a: ldr       r0, [pc, #0xbc]
0e06ae7c: adds      r1, #5
0e06ae7e: bl        #0xe07aed8    ; -> 0xe07aed8

; loc_0e06ae82
0e06ae82: ldr       r3, [pc, #0x108]
0e06ae84: ldr       r1, [pc, #0x108]
0e06ae86: str       r1, [r3]
0e06ae88: ldr       r3, [pc, #0x108]
0e06ae8a: str       r5, [r3]
0e06ae8c: ldrb.w    r3, [r4, #0x36]
0e06ae90: cmp       r3, #0xff
0e06ae92: beq       #0xe06ae9c    ; -> 0xe06ae9c
0e06ae94: ldr       r0, [pc, #0xa0]
0e06ae96: adds      r1, #5
0e06ae98: bl        #0xe07aed8    ; -> 0xe07aed8

; loc_0e06ae9c
0e06ae9c: ldr       r3, [pc, #0xf8]
0e06ae9e: ldr       r1, [pc, #0xfc]
0e06aea0: str       r1, [r3]
0e06aea2: ldr       r3, [pc, #0xfc]
0e06aea4: str       r5, [r3]
0e06aea6: ldrb.w    r3, [r4, #0x3d]
0e06aeaa: cmp       r3, #0xff
0e06aeac: beq       #0xe06aeb6    ; -> 0xe06aeb6
0e06aeae: ldr       r0, [pc, #0x88]
0e06aeb0: adds      r1, #5
0e06aeb2: bl        #0xe07aed8    ; -> 0xe07aed8

; loc_0e06aeb6
0e06aeb6: movs      r4, #0
0e06aeb8: ldr       r3, [pc, #0x74]

; loc_0e06aeba
0e06aeba: ldr       r2, [pc, #0xe8]
0e06aebc: movs      r1, #0
0e06aebe: mov       r0, r2
0e06aec0: ldrb      r5, [r3]
0e06aec2: b         #0xe06aece    ; -> 0xe06aece

; loc_0e06aec4
0e06aec4: adds      r1, #1
0e06aec6: cmp       r1, #8
0e06aec8: add.w     r2, r2, #0x10
0e06aecc: beq       #0xe06aeee    ; -> 0xe06aeee

; loc_0e06aece
0e06aece: cmp       r5, #0
0e06aed0: beq       #0xe06aec4    ; -> 0xe06aec4
0e06aed2: ldrb.w    r7, [r2, #0x70]
0e06aed6: cmp       r7, r5
0e06aed8: bne       #0xe06aec4    ; -> 0xe06aec4
0e06aeda: add.w     r0, r0, r1, lsl #4
0e06aede: ldrb      r1, [r3, #6]
0e06aee0: ldrb.w    r2, [r0, #0x6f]
0e06aee4: cmp       r1, #0xfe
0e06aee6: it        eq
0e06aee8: orn       r2, r2, #0x7f
0e06aeec: strb      r2, [r3, #6]

; loc_0e06aeee
0e06aeee: adds      r4, #1
0e06aef0: cmp       r4, #0xb
0e06aef2: add.w     r3, r3, #7
0e06aef6: bne       #0xe06aeba    ; -> 0xe06aeba
0e06aef8: movs      r1, #0
0e06aefa: ldr       r0, [pc, #0xac]
0e06aefc: bl        #0xe080306    ; -> ordinary_button_state_atomic_set
0e06af00: ldr       r0, [pc, #0xa8]
0e06af02: bl        #0xe080306    ; -> ordinary_button_state_atomic_set
0e06af06: ldr       r0, [pc, #0xa8]
0e06af08: bl        #0xe080306    ; -> ordinary_button_state_atomic_set
0e06af0c: bl        #0xe06c1d8    ; -> 0xe06c1d8
0e06af10: msr       basepri, r6
0e06af14: isb       sy
0e06af18: add       sp, #0x24
0e06af1a: pop       {r4, r5, r6, r7, pc}
```

## `0xe06b18c` — wheel_worker

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06b18c`–`0xe06bd88`（3068 B）；search_limit=`0xe06c108`；指令 1083 条 / 2854 B
- 调用 55 条；返回点 0 个；尾转移 0 条；跳转表 4 个
- 跳转表：
  - `0xe06b1ba` ldr pc pointer table bound=19 cases=20 table=`0xe06b1c0`–`0xe06b210`
  - `0xe06b83e` tbh bound=3 cases=4 table=`0xe06b842`–`0xe06b84a`
  - `0xe06b5b4` tbb bound=3 cases=4 table=`0xe06b5b8`–`0xe06b5bc`
  - `0xe06b272` ldr pc pointer table bound=6 cases=7 table=`0xe06b278`–`0xe06b294`

```asm
; ENTRY
0e06b18c: push.w    {r4, r5, r6, r7, r8, lr}
0e06b190: ldr       r6, [pc, #0x310]
0e06b192: ldr       r5, [pc, #0x314]
0e06b194: sub       sp, #0x78

; loc_0e06b196
0e06b196: mov.w     r2, #-1
0e06b19a: mov.w     r3, #-1
0e06b19e: add       r1, sp, #0xc
0e06b1a0: mov       r0, r6
0e06b1a2: bl        #0xe07d494    ; -> msgq_get
0e06b1a6: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06b1aa: cmp       r0, #1
0e06b1ac: beq       #0xe06b210    ; -> 0xe06b210

; loc_0e06b1ae
0e06b1ae: ldrb.w    r3, [sp, #0xd]
0e06b1b2: subs      r3, #1
0e06b1b4: cmp       r3, #0x13
0e06b1b6: bhi       #0xe06b196    ; -> 0xe06b196
0e06b1b8: adr       r2, #4
0e06b1ba: ldr.w     pc, [r2, r3, lsl #2]

; loc_0e06b210
0e06b210: bl        #0xe088848    ; -> 0xe088848
0e06b214: cmp       r0, #7
0e06b216: bne       #0xe06b1ae    ; -> 0xe06b1ae
0e06b218: b         #0xe06b196    ; -> 0xe06b196

; loc_0e06b21a
0e06b21a: ldrb.w    r3, [sp, #0xc]
0e06b21e: cmp       r3, #1
0e06b220: bne       #0xe06b196    ; -> 0xe06b196
0e06b222: ldrb.w    r3, [sp, #0x10]
0e06b226: cmp       r3, #0x10
0e06b228: bne       #0xe06b246    ; -> 0xe06b246
0e06b22a: ldr       r2, [pc, #0x280]
0e06b22c: ldrb      r3, [r2]
0e06b22e: adds      r3, #1
0e06b230: strb      r3, [r2]
0e06b232: ldr       r3, [pc, #0x27c]

; loc_0e06b234
0e06b234: ldaex     r1, [r3]
0e06b238: orr       r1, r1, #2
0e06b23c: stlex     r2, r1, [r3]
0e06b240: cmp       r2, #0
0e06b242: beq       #0xe06b196    ; -> 0xe06b196
0e06b244: b         #0xe06b234    ; -> 0xe06b234

; loc_0e06b246
0e06b246: cmp       r3, #0x11
0e06b248: bne       #0xe06b196    ; -> 0xe06b196
0e06b24a: ldr       r2, [pc, #0x260]
0e06b24c: ldrb      r3, [r2]
0e06b24e: subs      r3, #1
0e06b250: strb      r3, [r2]
0e06b252: ldr       r3, [pc, #0x25c]

; loc_0e06b254
0e06b254: ldaex     r1, [r3]
0e06b258: orr       r1, r1, #2
0e06b25c: stlex     r2, r1, [r3]
0e06b260: cmp       r2, #0
0e06b262: beq       #0xe06b196    ; -> 0xe06b196
0e06b264: b         #0xe06b254    ; -> 0xe06b254

; loc_0e06b266
0e06b266: ldrb.w    r3, [sp, #0x10]
0e06b26a: subs      r3, #1
0e06b26c: cmp       r3, #6
0e06b26e: bhi       #0xe06b196    ; -> 0xe06b196
0e06b270: adr       r2, #4
0e06b272: ldr.w     pc, [r2, r3, lsl #2]

; loc_0e06b294
0e06b294: ldrb.w    r3, [sp, #0xc]
0e06b298: cmp       r3, #1
0e06b29a: bne.w     #0xe06b196    ; -> 0xe06b196
0e06b29e: ldr       r2, [pc, #0x214]
0e06b2a0: ldrb      r1, [r2]
0e06b2a2: ldrb      r3, [r2, #1]
0e06b2a4: subs      r1, #1
0e06b2a6: cmp       r3, r1
0e06b2a8: beq       #0xe06b314    ; -> 0xe06b314
0e06b2aa: adds      r3, #1
0e06b2ac: cmp       r3, r1
0e06b2ae: it        ge
0e06b2b0: mov       r3, r1

; loc_0e06b2b2
0e06b2b2: mov.w     r8, #0xe9
0e06b2b6: movs      r7, #0
0e06b2b8: uxtb      r3, r3
0e06b2ba: strb      r3, [r2, #1]
0e06b2bc: add.w     r2, r2, r3, lsl #2
0e06b2c0: ldrh      r0, [r2, #2]
0e06b2c2: ldr       r4, [pc, #0x1f4]
0e06b2c4: strh      r0, [r4]
0e06b2c6: ldrh      r1, [r2, #4]
0e06b2c8: strh      r1, [r4, #2]
0e06b2ca: ldr       r4, [pc, #0x1dc]
0e06b2cc: ldrb      r2, [r4, #4]
0e06b2ce: mla       r2, r8, r2, r4
0e06b2d2: strb.w    r3, [r2, #0x40]
0e06b2d6: strh.w    r0, [r2, #0x37]
0e06b2da: strh.w    r1, [r2, #0x39]
0e06b2de: strb.w    r7, [r2, #0x5e]
0e06b2e2: bl        #0xe068c18    ; -> ordinary_DPI_apply
0e06b2e6: ldrb      r3, [r4, #4]
0e06b2e8: mla       r4, r8, r3, r4
0e06b2ec: ldrb.w    r3, [r4, #0x5e]
0e06b2f0: cbz       r3, #0xe06b2f6    ; -> 0xe06b2f6
0e06b2f2: strb.w    r7, [r4, #0x5e]

; loc_0e06b2f6
0e06b2f6: movs      r2, #0
0e06b2f8: movs      r4, #1
0e06b2fa: ldr       r3, [pc, #0x1c0]
0e06b2fc: strb      r4, [r3, #9]
0e06b2fe: strb      r2, [r3, #8]
0e06b300: str       r2, [r3]
0e06b302: strh      r2, [r3, #4]
0e06b304: strb      r4, [r3, #7]

; loc_0e06b306
0e06b306: movs      r0, #8
0e06b308: movs      r1, #0xff
0e06b30a: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e06b30e: movs      r0, #1

; loc_0e06b310
0e06b310: bl        #0xe07022c    ; -> 0xe07022c

; loc_0e06b314
0e06b314: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06b318: cmp       r0, #1
0e06b31a: b         #0xe06b43e    ; -> 0xe06b43e

; loc_0e06b31c
0e06b31c: ldrb.w    r3, [sp, #0xc]
0e06b320: cmp       r3, #1
0e06b322: bne.w     #0xe06b196    ; -> 0xe06b196
0e06b326: ldr       r2, [pc, #0x18c]
0e06b328: ldrb      r3, [r2, #1]
0e06b32a: cmp       r3, #0
0e06b32c: beq       #0xe06b314    ; -> 0xe06b314
0e06b32e: subs      r3, #1
0e06b330: b         #0xe06b2b2    ; -> 0xe06b2b2

; loc_0e06b332
0e06b332: ldrb.w    r3, [sp, #0xc]
0e06b336: cmp       r3, #1
0e06b338: bne.w     #0xe06b196    ; -> 0xe06b196
0e06b33c: ldr       r2, [pc, #0x174]
0e06b33e: ldrb.w    r3, [sp, #0x12]
0e06b342: ldrb      r1, [r2]
0e06b344: subs      r3, #1
0e06b346: uxtb      r3, r3
0e06b348: cmp       r1, r3
0e06b34a: strb      r3, [r2, #1]
0e06b34c: bls       #0xe06b314    ; -> 0xe06b314
0e06b34e: mov.w     r8, #0xe9
0e06b352: movs      r7, #0
0e06b354: add.w     r2, r2, r3, lsl #2
0e06b358: ldrh      r0, [r2, #2]
0e06b35a: ldr       r4, [pc, #0x15c]
0e06b35c: strh      r0, [r4]
0e06b35e: ldrh      r1, [r2, #4]
0e06b360: strh      r1, [r4, #2]
0e06b362: ldr       r4, [pc, #0x144]
0e06b364: ldrb      r2, [r4, #4]
0e06b366: mla       r2, r8, r2, r4
0e06b36a: strb.w    r3, [r2, #0x40]
0e06b36e: strh.w    r0, [r2, #0x37]
0e06b372: strh.w    r1, [r2, #0x39]
0e06b376: strb.w    r7, [r2, #0x5e]
0e06b37a: bl        #0xe068c18    ; -> ordinary_DPI_apply
0e06b37e: ldrb      r3, [r4, #4]
0e06b380: mla       r4, r8, r3, r4
0e06b384: ldrb.w    r3, [r4, #0x5e]
0e06b388: cmp       r3, #0
0e06b38a: beq       #0xe06b306    ; -> 0xe06b306
0e06b38c: strb.w    r7, [r4, #0x5e]
0e06b390: b         #0xe06b306    ; -> 0xe06b306

; loc_0e06b392
0e06b392: ldrb.w    r3, [sp, #0xc]
0e06b396: cmp       r3, #1
0e06b398: bne       #0xe06b3b0    ; -> 0xe06b3b0
0e06b39a: ldrh.w    r1, [sp, #0x13]
0e06b39e: ldrh.w    r0, [sp, #0x11]
0e06b3a2: rev16     r1, r1
0e06b3a4: rev16     r0, r0
0e06b3a6: uxth      r1, r1
0e06b3a8: uxth      r0, r0
0e06b3aa: bl        #0xe068c98    ; -> temporary_DPI_override_set
0e06b3ae: b         #0xe06b196    ; -> 0xe06b196

; loc_0e06b3b0
0e06b3b0: bl        #0xe068cb8    ; -> temporary_DPI_override_clear
0e06b3b4: b         #0xe06b196    ; -> 0xe06b196

; loc_0e06b3b6
0e06b3b6: ldrb.w    r3, [sp, #0xc]
0e06b3ba: cmp       r3, #1
0e06b3bc: bne.w     #0xe06b196    ; -> 0xe06b196
0e06b3c0: ldr       r2, [pc, #0xf0]
0e06b3c2: mov.w     r8, #0xe9
0e06b3c6: ldrb      r3, [r2, #1]
0e06b3c8: ldrb      r1, [r2]
0e06b3ca: adds      r3, #1
0e06b3cc: cmp       r3, r1
0e06b3ce: it        ge
0e06b3d0: movs      r3, #0
0e06b3d2: mov.w     r7, #0
0e06b3d6: it        lt
0e06b3d8: uxtb      r3, r3
0e06b3da: strb      r3, [r2, #1]
0e06b3dc: add.w     r2, r2, r3, lsl #2
0e06b3e0: ldrh      r0, [r2, #2]
0e06b3e2: ldr       r4, [pc, #0xd4]
0e06b3e4: strh      r0, [r4]
0e06b3e6: ldrh      r1, [r2, #4]
0e06b3e8: strh      r1, [r4, #2]
0e06b3ea: ldr       r4, [pc, #0xbc]
0e06b3ec: ldrb      r2, [r4, #4]
0e06b3ee: mla       r2, r8, r2, r4
0e06b3f2: strb.w    r3, [r2, #0x40]
0e06b3f6: strh.w    r0, [r2, #0x37]
0e06b3fa: strh.w    r1, [r2, #0x39]
0e06b3fe: strb.w    r7, [r2, #0x5e]
0e06b402: bl        #0xe068c18    ; -> ordinary_DPI_apply
0e06b406: ldrb      r3, [r4, #4]
0e06b408: mla       r4, r8, r3, r4
0e06b40c: ldrb.w    r3, [r4, #0x5e]
0e06b410: cbz       r3, #0xe06b416    ; -> 0xe06b416
0e06b412: strb.w    r7, [r4, #0x5e]

; loc_0e06b416
0e06b416: movs      r4, #1
0e06b418: ldr       r3, [pc, #0xa4]
0e06b41a: strb      r4, [r3]
0e06b41c: ldr       r3, [pc, #0x9c]

; loc_0e06b41e
0e06b41e: movs      r2, #0
0e06b420: strb      r4, [r3, #9]
0e06b422: movs      r1, #0xff
0e06b424: str       r2, [r3]
0e06b426: movs      r0, #8
0e06b428: strb      r2, [r3, #8]
0e06b42a: strh      r2, [r3, #4]
0e06b42c: strb      r4, [r3, #7]
0e06b42e: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e06b432: mov       r0, r4
0e06b434: bl        #0xe07022c    ; -> 0xe07022c
0e06b438: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06b43c: cmp       r0, r4

; loc_0e06b43e
0e06b43e: bne.w     #0xe06b196    ; -> 0xe06b196

; loc_0e06b442
0e06b442: bl        #0xe06d678    ; -> ordinary_sleep_refresh_software_guard
0e06b446: b         #0xe06b196    ; -> 0xe06b196

; loc_0e06b448
0e06b448: ldrb.w    r3, [sp, #0xc]
0e06b44c: cmp       r3, #1
0e06b44e: bne.w     #0xe06b196    ; -> 0xe06b196
0e06b452: ldr       r2, [pc, #0x60]
0e06b454: ldrb      r3, [r2, #1]
0e06b456: cbz       r3, #0xe06b4c4    ; -> 0xe06b4c4

; loc_0e06b458
0e06b458: mov.w     r8, #0xe9
0e06b45c: movs      r7, #0
0e06b45e: subs      r3, #1
0e06b460: uxtb      r3, r3
0e06b462: strb      r3, [r2, #1]
0e06b464: add.w     r2, r2, r3, lsl #2
0e06b468: ldrh      r0, [r2, #2]
0e06b46a: ldr       r4, [pc, #0x4c]
0e06b46c: strh      r0, [r4]
0e06b46e: ldrh      r1, [r2, #4]
0e06b470: strh      r1, [r4, #2]
0e06b472: ldr       r4, [pc, #0x34]
0e06b474: ldrb      r2, [r4, #4]
0e06b476: mla       r2, r8, r2, r4
0e06b47a: strb.w    r3, [r2, #0x40]
0e06b47e: strh.w    r0, [r2, #0x37]
0e06b482: strh.w    r1, [r2, #0x39]
0e06b486: strb.w    r7, [r2, #0x5e]
0e06b48a: bl        #0xe068c18    ; -> ordinary_DPI_apply
0e06b48e: ldrb      r3, [r4, #4]
0e06b490: mla       r4, r8, r3, r4
0e06b494: ldrb.w    r3, [r4, #0x5e]
0e06b498: cbz       r3, #0xe06b49e    ; -> 0xe06b49e
0e06b49a: strb.w    r7, [r4, #0x5e]

; loc_0e06b49e
0e06b49e: movs      r4, #1
0e06b4a0: ldr       r3, [pc, #0x18]
0e06b4a2: b         #0xe06b41e    ; -> 0xe06b41e

; loc_0e06b4c4
0e06b4c4: ldrb      r3, [r2]
0e06b4c6: b         #0xe06b458    ; -> 0xe06b458

; loc_0e06b4c8
0e06b4c8: movs      r1, #0
0e06b4ca: ldrb.w    r7, [sp, #0xc]
0e06b4ce: ldr       r3, [pc, #0x284]
0e06b4d0: cmp       r7, #1
0e06b4d2: mov       r0, r1
0e06b4d4: ldrb      r2, [r3]
0e06b4d6: ldrb.w    r4, [sp, #0x10]
0e06b4da: bne       #0xe06b540    ; -> 0xe06b540

; loc_0e06b4dc
0e06b4dc: asr.w     ip, r4, r1
0e06b4e0: tst.w     ip, #1
0e06b4e4: itt       ne
0e06b4e6: lsl.w     r0, r7, r1
0e06b4ea: orrs      r2, r0
0e06b4ec: add.w     r1, r1, #1
0e06b4f0: itt       ne
0e06b4f2: movs      r0, #1
0e06b4f4: uxtb      r2, r2
0e06b4f6: cmp       r1, #8
0e06b4f8: bne       #0xe06b4dc    ; -> 0xe06b4dc
0e06b4fa: cbz       r0, #0xe06b4fe    ; -> 0xe06b4fe
0e06b4fc: strb      r2, [r3]

; loc_0e06b4fe
0e06b4fe: movs      r2, #2

; loc_0e06b500
0e06b500: ldrb      r1, [r3, r2]
0e06b502: cbnz      r1, #0xe06b516    ; -> 0xe06b516
0e06b504: ldrb.w    r1, [sp, #0x11]

; loc_0e06b508
0e06b508: strb      r1, [r3, r2]
0e06b50a: ldr       r2, [pc, #0x24c]
0e06b50c: ldr       r3, [r2]
0e06b50e: orr       r3, r3, #8
0e06b512: str       r3, [r2]
0e06b514: b         #0xe06b51c    ; -> 0xe06b51c

; loc_0e06b516
0e06b516: adds      r2, #1
0e06b518: cmp       r2, #8
0e06b51a: bne       #0xe06b500    ; -> 0xe06b500

; loc_0e06b51c
0e06b51c: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06b520: cbnz      r0, #0xe06b57a    ; -> 0xe06b57a
0e06b522: movs      r1, #3
0e06b524: add.w     r0, sp, #0x35
0e06b528: bl        #0xe0706f8    ; -> 0xe0706f8
0e06b52c: movs      r3, #3
0e06b52e: movs      r2, #8
0e06b530: movs      r0, #6
0e06b532: strb.w    r3, [sp, #0x34]
0e06b536: add.w     r1, sp, #0x35

; loc_0e06b53a
0e06b53a: bl        #0xe06df88    ; -> source_publish
0e06b53e: b         #0xe06b196    ; -> 0xe06b196

; loc_0e06b540
0e06b540: movs      r7, #1

; loc_0e06b542
0e06b542: asr.w     ip, r4, r1
0e06b546: tst.w     ip, #1
0e06b54a: it        ne
0e06b54c: lsl.w     r0, r7, r1
0e06b550: add.w     r1, r1, #1
0e06b554: itt       ne
0e06b556: bics      r2, r0
0e06b558: movs      r0, #1
0e06b55a: cmp       r1, #8
0e06b55c: bne       #0xe06b542    ; -> 0xe06b542
0e06b55e: cbz       r0, #0xe06b562    ; -> 0xe06b562
0e06b560: strb      r2, [r3]

; loc_0e06b562
0e06b562: movs      r2, #2
0e06b564: ldrb.w    r1, [sp, #0x11]

; loc_0e06b568
0e06b568: ldrb      r0, [r3, r2]
0e06b56a: cmp       r0, r1
0e06b56c: bne       #0xe06b572    ; -> 0xe06b572
0e06b56e: movs      r1, #0
0e06b570: b         #0xe06b508    ; -> 0xe06b508

; loc_0e06b572
0e06b572: adds      r2, #1
0e06b574: cmp       r2, #8
0e06b576: bne       #0xe06b568    ; -> 0xe06b568
0e06b578: b         #0xe06b51c    ; -> 0xe06b51c

; loc_0e06b57a
0e06b57a: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06b57e: cmp       r0, #1
0e06b580: bne.w     #0xe06b196    ; -> 0xe06b196
0e06b584: bl        #0xe088848    ; -> 0xe088848
0e06b588: cmp       r0, #7
0e06b58a: beq.w     #0xe06b442    ; -> 0xe06b442
0e06b58e: movs      r1, #3
0e06b590: add.w     r0, sp, #0x36
0e06b594: bl        #0xe0706f8    ; -> 0xe0706f8
0e06b598: movs      r3, #8
0e06b59a: movs      r0, #3
0e06b59c: strb.w    r3, [sp, #0x34]
0e06b5a0: add       r1, sp, #0x34

; loc_0e06b5a2
0e06b5a2: bl        #0xe088808    ; -> radio_dispatch_boundary
0e06b5a6: b         #0xe06b442    ; -> 0xe06b442

; loc_0e06b5a8
0e06b5a8: ldrb.w    r3, [sp, #0x10]
0e06b5ac: subs      r3, #1
0e06b5ae: cmp       r3, #3
0e06b5b0: bhi.w     #0xe06b314    ; -> 0xe06b314
0e06b5b4: tbb       [pc, r3]

; loc_0e06b5bc
0e06b5bc: ldrb.w    r3, [sp, #0xc]
0e06b5c0: cmp       r3, #1
0e06b5c2: bne.w     #0xe06b314    ; -> 0xe06b314
0e06b5c6: ldr       r3, [pc, #0x194]
0e06b5c8: ldrb      r3, [r3]
0e06b5ca: cbz       r3, #0xe06b5e2    ; -> 0xe06b5e2

; loc_0e06b5cc
0e06b5cc: ldr       r2, [pc, #0x190]
0e06b5ce: ldr       r0, [pc, #0x194]
0e06b5d0: ldrb      r1, [r2, #4]
0e06b5d2: ldrb      r3, [r0, r1]
0e06b5d4: cmp       r3, #1
0e06b5d6: bls       #0xe06b5fa    ; -> 0xe06b5fa
0e06b5d8: cmp       r3, #5
0e06b5da: bhi       #0xe06b5ea    ; -> 0xe06b5ea
0e06b5dc: adds      r3, #1

; loc_0e06b5de
0e06b5de: uxtb      r3, r3
0e06b5e0: b         #0xe06b5fc    ; -> 0xe06b5fc

; loc_0e06b5e2
0e06b5e2: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06b5e6: cmp       r0, #1
0e06b5e8: beq       #0xe06b5cc    ; -> 0xe06b5cc

; loc_0e06b5ea
0e06b5ea: ldr       r3, [pc, #0x17c]

; loc_0e06b5ec
0e06b5ec: movs      r2, #1
0e06b5ee: movs      r1, #0
0e06b5f0: strb      r2, [r3, #9]
0e06b5f2: str       r1, [r3]
0e06b5f4: strh      r1, [r3, #4]
0e06b5f6: strb      r2, [r3, #7]
0e06b5f8: b         #0xe06b314    ; -> 0xe06b314

; loc_0e06b5fa
0e06b5fa: movs      r3, #2

; loc_0e06b5fc
0e06b5fc: strb      r3, [r0, r1]
0e06b5fe: movs      r0, #0xe9
0e06b600: mla       r2, r0, r1, r2
0e06b604: ldr       r1, [pc, #0x164]
0e06b606: movs      r0, #5
0e06b608: ldrb      r3, [r1, r3]
0e06b60a: strb.w    r3, [r2, #0x55]
0e06b60e: bl        #0xe06ff90    ; -> ordinary_rate_delayed_work_wrapper
0e06b612: movs      r1, #0
0e06b614: movs      r0, #8
0e06b616: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e06b61a: b         #0xe06b5ea    ; -> 0xe06b5ea

; loc_0e06b61c
0e06b61c: ldrb.w    r3, [sp, #0xc]
0e06b620: cmp       r3, #1
0e06b622: bne.w     #0xe06b314    ; -> 0xe06b314
0e06b626: ldr       r3, [pc, #0x134]
0e06b628: ldrb      r4, [r3]
0e06b62a: cbz       r4, #0xe06b646    ; -> 0xe06b646
0e06b62c: ldr       r2, [pc, #0x130]
0e06b62e: ldr       r0, [pc, #0x134]
0e06b630: ldrb      r1, [r2, #4]
0e06b632: ldrb      r4, [r0, r1]
0e06b634: cmp       r4, #3
0e06b636: mov       r3, r4
0e06b638: it        lo
0e06b63a: movs      r3, #3
0e06b63c: subs      r3, #1
0e06b63e: uxtb      r3, r3
0e06b640: cmp       r4, r3

; loc_0e06b642
0e06b642: beq       #0xe06b5ea    ; -> 0xe06b5ea
0e06b644: b         #0xe06b5fc    ; -> 0xe06b5fc

; loc_0e06b646
0e06b646: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06b64a: cmp       r0, #1
0e06b64c: bne       #0xe06b5ea    ; -> 0xe06b5ea
0e06b64e: ldr       r2, [pc, #0x110]
0e06b650: ldr       r0, [pc, #0x110]
0e06b652: ldrb      r1, [r2, #4]
0e06b654: ldrb      r7, [r0, r1]
0e06b656: cmp       r7, #3
0e06b658: mov       r3, r7
0e06b65a: it        lo
0e06b65c: movs      r3, #3
0e06b65e: subs      r3, #1
0e06b660: uxtb      r3, r3
0e06b662: cmp       r7, r3
0e06b664: b         #0xe06b642    ; -> 0xe06b642

; loc_0e06b666
0e06b666: ldrb.w    r3, [sp, #0xc]
0e06b66a: cmp       r3, #1
0e06b66c: bne.w     #0xe06b314    ; -> 0xe06b314
0e06b670: ldr       r3, [pc, #0xe8]
0e06b672: ldrb      r3, [r3]
0e06b674: cbz       r3, #0xe06b6b0    ; -> 0xe06b6b0

; loc_0e06b676
0e06b676: ldr       r2, [pc, #0xe8]
0e06b678: ldr       r0, [pc, #0xe8]
0e06b67a: ldrb      r1, [r2, #4]
0e06b67c: ldrb      r3, [r0, r1]
0e06b67e: subs      r4, r3, #2
0e06b680: cmp       r4, #3
0e06b682: itee      hi
0e06b684: movs      r3, #2
0e06b686: adds      r3, #1
0e06b688: uxtb      r3, r3
0e06b68a: strb      r3, [r0, r1]
0e06b68c: movs      r0, #0xe9
0e06b68e: mla       r2, r0, r1, r2
0e06b692: ldr       r1, [pc, #0xd8]
0e06b694: movs      r0, #5
0e06b696: ldrb      r3, [r1, r3]
0e06b698: strb.w    r3, [r2, #0x55]
0e06b69c: bl        #0xe06ff90    ; -> ordinary_rate_delayed_work_wrapper
0e06b6a0: movs      r1, #0
0e06b6a2: movs      r0, #8
0e06b6a4: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e06b6a8: movs      r0, #8
0e06b6aa: bl        #0xe07022c    ; -> 0xe07022c
0e06b6ae: b         #0xe06b5ea    ; -> 0xe06b5ea

; loc_0e06b6b0
0e06b6b0: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06b6b4: cmp       r0, #1
0e06b6b6: bne       #0xe06b5ea    ; -> 0xe06b5ea
0e06b6b8: b         #0xe06b676    ; -> 0xe06b676

; loc_0e06b6ba
0e06b6ba: ldrb.w    r3, [sp, #0xc]
0e06b6be: cmp       r3, #1
0e06b6c0: bne.w     #0xe06b314    ; -> 0xe06b314
0e06b6c4: ldr       r3, [pc, #0x94]
0e06b6c6: ldrb      r3, [r3]
0e06b6c8: cbz       r3, #0xe06b6da    ; -> 0xe06b6da

; loc_0e06b6ca
0e06b6ca: ldr       r2, [pc, #0x94]
0e06b6cc: ldr       r0, [pc, #0x94]
0e06b6ce: ldrb      r1, [r2, #4]
0e06b6d0: ldrb      r3, [r0, r1]
0e06b6d2: cmp       r3, #2
0e06b6d4: bls       #0xe06b6e4    ; -> 0xe06b6e4
0e06b6d6: subs      r3, #1
0e06b6d8: b         #0xe06b5de    ; -> 0xe06b5de

; loc_0e06b6da
0e06b6da: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06b6de: cmp       r0, #1
0e06b6e0: bne       #0xe06b5ea    ; -> 0xe06b5ea
0e06b6e2: b         #0xe06b6ca    ; -> 0xe06b6ca

; loc_0e06b6e4
0e06b6e4: movs      r3, #6
0e06b6e6: b         #0xe06b5fc    ; -> 0xe06b5fc

; loc_0e06b6e8
0e06b6e8: ldrb.w    r1, [sp, #0xc]
0e06b6ec: cmp       r1, #1
0e06b6ee: bne.w     #0xe06b314    ; -> 0xe06b314
0e06b6f2: movs      r3, #0xe9
0e06b6f4: ldrb      r2, [r5, #4]
0e06b6f6: mla       r3, r3, r2, r5
0e06b6fa: ldrb.w    r4, [r3, #0x59]
0e06b6fe: ldrb.w    r0, [r3, #0x5d]
0e06b702: cbnz      r4, #0xe06b744    ; -> 0xe06b744
0e06b704: cbnz      r0, #0xe06b70a    ; -> 0xe06b70a
0e06b706: strb.w    r1, [r3, #0x59]

; loc_0e06b70a
0e06b70a: ldr       r4, [pc, #0x64]
0e06b70c: ldr       r3, [r4, #4]
0e06b70e: cmp       r3, #0
0e06b710: beq       #0xe06b788    ; -> 0xe06b788
0e06b712: movs      r1, #0xe9
0e06b714: mla       r2, r1, r2, r5
0e06b718: ldrb.w    r1, [r2, #0x59]
0e06b71c: cmp       r1, #0
0e06b71e: beq       #0xe06b7b4    ; -> 0xe06b7b4
0e06b720: ldrb.w    r2, [r2, #0x5d]
0e06b724: ldr.w     r1, [r3, #0xf]
0e06b728: cmp       r2, #0
0e06b72a: beq       #0xe06b7aa    ; -> 0xe06b7aa
0e06b72c: cbz       r1, #0xe06b788    ; -> 0xe06b788
0e06b72e: ldrb      r2, [r4]
0e06b730: ldr.w     r3, [r3, #7]
0e06b734: cmp       r2, #4
0e06b736: bne       #0xe06b794    ; -> 0xe06b794
0e06b738: cbnz      r3, #0xe06b774    ; -> 0xe06b774

; loc_0e06b73a
0e06b73a: ldr       r3, [r4, #4]
0e06b73c: ldr.w     r3, [r3, #0xf]

; loc_0e06b740
0e06b740: movs      r0, #4
0e06b742: b         #0xe06b79e    ; -> 0xe06b79e

; loc_0e06b744
0e06b744: cbnz      r0, #0xe06b74c    ; -> 0xe06b74c

; loc_0e06b746
0e06b746: strb.w    r1, [r3, #0x5d]
0e06b74a: b         #0xe06b70a    ; -> 0xe06b70a

; loc_0e06b74c
0e06b74c: movs      r1, #0
0e06b74e: strb.w    r1, [r3, #0x59]
0e06b752: b         #0xe06b746    ; -> 0xe06b746

; loc_0e06b774
0e06b774: blx       r3
0e06b776: cmp       r0, #4
0e06b778: bne       #0xe06b73a    ; -> 0xe06b73a
0e06b77a: ldr       r3, [r4, #4]
0e06b77c: ldr.w     r3, [r3, #0xb]
0e06b780: cbz       r3, #0xe06b788    ; -> 0xe06b788
0e06b782: blx       r3
0e06b784: cmp       r0, #3
0e06b786: bne       #0xe06b73a    ; -> 0xe06b73a

; loc_0e06b788
0e06b788: movs      r0, #8
0e06b78a: movs      r1, #0xff
0e06b78c: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e06b790: movs      r0, #0xd
0e06b792: b         #0xe06b310    ; -> 0xe06b310

; loc_0e06b794
0e06b794: cbnz      r3, #0xe06b7a2    ; -> 0xe06b7a2

; loc_0e06b796
0e06b796: movs      r0, #5
0e06b798: ldr       r3, [r4, #4]
0e06b79a: ldr.w     r3, [r3, #0xf]

; loc_0e06b79e
0e06b79e: blx       r3
0e06b7a0: b         #0xe06b788    ; -> 0xe06b788

; loc_0e06b7a2
0e06b7a2: blx       r3
0e06b7a4: cmp       r0, #5
0e06b7a6: bne       #0xe06b796    ; -> 0xe06b796
0e06b7a8: b         #0xe06b788    ; -> 0xe06b788

; loc_0e06b7aa
0e06b7aa: cmp       r1, #0
0e06b7ac: beq       #0xe06b788    ; -> 0xe06b788
0e06b7ae: movs      r0, #4
0e06b7b0: blx       r1
0e06b7b2: b         #0xe06b788    ; -> 0xe06b788

; loc_0e06b7b4
0e06b7b4: ldrb.w    r2, [r2, #0x55]
0e06b7b8: cmp       r2, #0x1f
0e06b7ba: bhi       #0xe06b7c8    ; -> 0xe06b7c8
0e06b7bc: ldr.w     r3, [r3, #0xf]
0e06b7c0: cmp       r3, #0
0e06b7c2: beq       #0xe06b788    ; -> 0xe06b788
0e06b7c4: movs      r0, #2
0e06b7c6: b         #0xe06b79e    ; -> 0xe06b79e

; loc_0e06b7c8
0e06b7c8: ldrb      r1, [r4]
0e06b7ca: cmp       r1, #4
0e06b7cc: bne       #0xe06b82c    ; -> 0xe06b82c
0e06b7ce: cmp       r2, #0x20
0e06b7d0: bne       #0xe06b7ee    ; -> 0xe06b7ee
0e06b7d2: ldr.w     r3, [r3, #7]
0e06b7d6: cmp       r3, #0
0e06b7d8: beq       #0xe06b788    ; -> 0xe06b788
0e06b7da: blx       r3
0e06b7dc: cmp       r0, #6
0e06b7de: beq       #0xe06b788    ; -> 0xe06b788
0e06b7e0: ldr       r3, [r4, #4]
0e06b7e2: ldr.w     r3, [r3, #0xf]
0e06b7e6: cmp       r3, #0
0e06b7e8: beq       #0xe06b788    ; -> 0xe06b788
0e06b7ea: movs      r0, #6
0e06b7ec: b         #0xe06b79e    ; -> 0xe06b79e

; loc_0e06b7ee
0e06b7ee: cmp       r2, #0x40
0e06b7f0: bne       #0xe06b80e    ; -> 0xe06b80e
0e06b7f2: ldr.w     r3, [r3, #7]
0e06b7f6: cmp       r3, #0
0e06b7f8: beq       #0xe06b788    ; -> 0xe06b788
0e06b7fa: blx       r3
0e06b7fc: cmp       r0, #7
0e06b7fe: beq       #0xe06b788    ; -> 0xe06b788
0e06b800: ldr       r3, [r4, #4]
0e06b802: ldr.w     r3, [r3, #0xf]
0e06b806: cmp       r3, #0
0e06b808: beq       #0xe06b788    ; -> 0xe06b788
0e06b80a: movs      r0, #7
0e06b80c: b         #0xe06b79e    ; -> 0xe06b79e

; loc_0e06b80e
0e06b80e: cmp       r2, #0x80
0e06b810: bne       #0xe06b788    ; -> 0xe06b788
0e06b812: ldr.w     r3, [r3, #7]
0e06b816: cmp       r3, #0
0e06b818: beq       #0xe06b788    ; -> 0xe06b788
0e06b81a: blx       r3
0e06b81c: cmp       r0, #4
0e06b81e: beq       #0xe06b788    ; -> 0xe06b788
0e06b820: ldr       r3, [r4, #4]

; loc_0e06b822
0e06b822: ldr.w     r3, [r3, #0xf]
0e06b826: cmp       r3, #0
0e06b828: bne       #0xe06b740    ; -> 0xe06b740
0e06b82a: b         #0xe06b788    ; -> 0xe06b788

; loc_0e06b82c
0e06b82c: cmp       r1, #2
0e06b82e: bne       #0xe06b788    ; -> 0xe06b788
0e06b830: b         #0xe06b822    ; -> 0xe06b822

; loc_0e06b832
0e06b832: ldrb.w    r3, [sp, #0x10]
0e06b836: subs      r2, r3, #1
0e06b838: cmp       r2, #3
0e06b83a: bhi.w     #0xe06b314    ; -> 0xe06b314
0e06b83e: tbh       [pc, r2, lsl #1]

; loc_0e06b84a
0e06b84a: ldrb.w    r3, [sp, #0xc]
0e06b84e: cmp       r3, #1
0e06b850: bne.w     #0xe06b314    ; -> 0xe06b314
0e06b854: ldr.w     ip, [pc, #0x27c]
0e06b858: ldr.w     r4, [ip, #4]
0e06b85c: cmp       r4, #0
0e06b85e: beq       #0xe06b92e    ; -> 0xe06b92e
0e06b860: movs      r2, #0xe9
0e06b862: ldr       r1, [pc, #0x274]
0e06b864: ldr.w     lr, [pc, #0x274]
0e06b868: ldrb      r7, [r1, #4]
0e06b86a: mla       r2, r2, r7, r1
0e06b86e: ldrb.w    r0, [r2, #0x5b]
0e06b872: ldrb.w    r2, [lr]
0e06b876: cmp       r2, r0
0e06b878: ldrb.w    r2, [ip]
0e06b87c: bne       #0xe06b886    ; -> 0xe06b886

; loc_0e06b87e
0e06b87e: cmp       r2, #1
0e06b880: beq       #0xe06b8c4    ; -> 0xe06b8c4
0e06b882: movs      r3, #0
0e06b884: b         #0xe06b894    ; -> 0xe06b894

; loc_0e06b886
0e06b886: ldrb.w    ip, [lr, #1]
0e06b88a: cmp       ip, r0
0e06b88c: bne       #0xe06b8a8    ; -> 0xe06b8a8
0e06b88e: cmp       r2, #1
0e06b890: mov       r0, r2
0e06b892: beq       #0xe06b8ba    ; -> 0xe06b8ba

; loc_0e06b894
0e06b894: cmp       r2, #2
0e06b896: beq       #0xe06b8c8    ; -> 0xe06b8c8

; loc_0e06b898
0e06b898: ldrb.w    r0, [lr, r3]
0e06b89c: movs      r3, #0xe9
0e06b89e: mla       r1, r3, r7, r1
0e06b8a2: strb.w    r0, [r1, #0x5b]
0e06b8a6: b         #0xe06b918    ; -> 0xe06b918

; loc_0e06b8a8
0e06b8a8: ldrb.w    r3, [lr, #2]
0e06b8ac: cmp       r3, r0
0e06b8ae: bne       #0xe06b87e    ; -> 0xe06b87e
0e06b8b0: cmp       r2, #1
0e06b8b2: beq       #0xe06b8b8    ; -> 0xe06b8b8

; loc_0e06b8b4
0e06b8b4: movs      r3, #2
0e06b8b6: b         #0xe06b898    ; -> 0xe06b898

; loc_0e06b8b8
0e06b8b8: movs      r0, #2

; loc_0e06b8ba
0e06b8ba: cmp       r0, #1
0e06b8bc: mov       r3, r0
0e06b8be: it        lo
0e06b8c0: movs      r3, #1
0e06b8c2: b         #0xe06b898    ; -> 0xe06b898

; loc_0e06b8c4
0e06b8c4: movs      r0, #0
0e06b8c6: b         #0xe06b8ba    ; -> 0xe06b8ba

; loc_0e06b8c8
0e06b8c8: adds      r3, #1

; loc_0e06b8ca
0e06b8ca: uxtb      r3, r3
0e06b8cc: b         #0xe06b898    ; -> 0xe06b898

; loc_0e06b8ce
0e06b8ce: ldrb.w    ip, [sp, #0xc]
0e06b8d2: cmp.w     ip, #1
0e06b8d6: bne.w     #0xe06b314    ; -> 0xe06b314
0e06b8da: ldr       r2, [pc, #0x1f8]
0e06b8dc: ldr       r4, [r2, #4]
0e06b8de: cbz       r4, #0xe06b92e    ; -> 0xe06b92e
0e06b8e0: movs      r1, #0xe9
0e06b8e2: ldr       r2, [pc, #0x1f4]
0e06b8e4: ldrb      r7, [r2, #4]
0e06b8e6: mla       r1, r1, r7, r2
0e06b8ea: ldrb.w    r0, [r1, #0x5b]
0e06b8ee: ldr       r1, [pc, #0x1ec]
0e06b8f0: ldrb.w    lr, [r1]
0e06b8f4: cmp       lr, r0
0e06b8f6: beq       #0xe06b936    ; -> 0xe06b936
0e06b8f8: ldrb.w    lr, [r1, #1]
0e06b8fc: cmp       lr, r0
0e06b8fe: beq       #0xe06b932    ; -> 0xe06b932
0e06b900: ldrb.w    ip, [r1, #2]
0e06b904: cmp       ip, r0
0e06b906: bne       #0xe06b936    ; -> 0xe06b936

; loc_0e06b908
0e06b908: subs      r3, #1
0e06b90a: uxtb      r3, r3

; loc_0e06b90c
0e06b90c: ldrb      r0, [r1, r3]
0e06b90e: movs      r3, #0xe9
0e06b910: mla       r2, r3, r7, r2
0e06b914: strb.w    r0, [r2, #0x5b]

; loc_0e06b918
0e06b918: ldr.w     r3, [r4, #0x1b]
0e06b91c: cbz       r3, #0xe06b920    ; -> 0xe06b920
0e06b91e: blx       r3

; loc_0e06b920
0e06b920: movs      r0, #8
0e06b922: movs      r1, #0xff
0e06b924: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e06b928: movs      r0, #7
0e06b92a: bl        #0xe07022c    ; -> 0xe07022c

; loc_0e06b92e
0e06b92e: ldr       r3, [pc, #0x1b0]
0e06b930: b         #0xe06b5ec    ; -> 0xe06b5ec

; loc_0e06b932
0e06b932: mov       r3, ip
0e06b934: b         #0xe06b908    ; -> 0xe06b908

; loc_0e06b936
0e06b936: movs      r3, #0
0e06b938: b         #0xe06b90c    ; -> 0xe06b90c

; loc_0e06b93a
0e06b93a: ldrb.w    r3, [sp, #0xc]
0e06b93e: cmp       r3, #1
0e06b940: bne.w     #0xe06b314    ; -> 0xe06b314
0e06b944: ldr       r2, [pc, #0x18c]
0e06b946: ldr       r4, [pc, #0x198]
0e06b948: ldr       r7, [r2, #4]
0e06b94a: cmp       r7, #0
0e06b94c: beq       #0xe06ba48    ; -> 0xe06ba48
0e06b94e: ldrb      r2, [r2]
0e06b950: cmp       r2, #1
0e06b952: beq       #0xe06ba3a    ; -> 0xe06ba3a
0e06b954: cmp       r2, #2
0e06b956: bne       #0xe06b9b6    ; -> 0xe06b9b6
0e06b958: movs      r1, #0xe9
0e06b95a: ldr       r2, [pc, #0x17c]
0e06b95c: ldrb.w    ip, [r2, #4]
0e06b960: mla       r1, r1, ip, r2
0e06b964: ldrb.w    r0, [r1, #0x5b]
0e06b968: ldr       r1, [pc, #0x170]
0e06b96a: ldrb.w    lr, [r1]
0e06b96e: cmp       lr, r0
0e06b970: beq       #0xe06b9aa    ; -> 0xe06b9aa
0e06b972: ldrb.w    lr, [r1, #1]
0e06b976: cmp       lr, r0
0e06b978: beq       #0xe06b984    ; -> 0xe06b984
0e06b97a: ldrb      r3, [r1, #2]
0e06b97c: cmp       r3, r0
0e06b97e: mov.w     r3, #0
0e06b982: beq       #0xe06b988    ; -> 0xe06b988

; loc_0e06b984
0e06b984: adds      r3, #1
0e06b986: uxtb      r3, r3

; loc_0e06b988
0e06b988: ldrb      r0, [r1, r3]
0e06b98a: movs      r3, #0xe9
0e06b98c: mla       r2, r3, ip, r2
0e06b990: movs      r3, #1
0e06b992: strb.w    r0, [r2, #0x5b]
0e06b996: movs      r2, #0
0e06b998: cmp       r0, #2
0e06b99a: strb      r3, [r4, #9]
0e06b99c: str       r2, [r4]
0e06b99e: strh      r2, [r4, #4]
0e06b9a0: strb      r3, [r4, #7]
0e06b9a2: bne       #0xe06b9ae    ; -> 0xe06b9ae

; loc_0e06b9a4
0e06b9a4: movs      r3, #3

; loc_0e06b9a6
0e06b9a6: strb      r3, [r4, #6]
0e06b9a8: b         #0xe06ba32    ; -> 0xe06ba32

; loc_0e06b9aa
0e06b9aa: movs      r3, #0
0e06b9ac: b         #0xe06b984    ; -> 0xe06b984

; loc_0e06b9ae
0e06b9ae: cmp       r0, #1
0e06b9b0: bne       #0xe06b9a6    ; -> 0xe06b9a6

; loc_0e06b9b2
0e06b9b2: movs      r3, #2
0e06b9b4: b         #0xe06b9a6    ; -> 0xe06b9a6

; loc_0e06b9b6
0e06b9b6: cmp       r2, #4
0e06b9b8: bne       #0xe06ba3a    ; -> 0xe06ba3a
0e06b9ba: movs      r2, #0xe9
0e06b9bc: ldr       r1, [pc, #0x118]
0e06b9be: ldrb.w    ip, [r1, #4]
0e06b9c2: mla       r2, r2, ip, r1
0e06b9c6: ldrb.w    r0, [r2, #0x5b]
0e06b9ca: cmp       r0, #0x87
0e06b9cc: bne       #0xe06b9d4    ; -> 0xe06b9d4

; loc_0e06b9ce
0e06b9ce: strb.w    r3, [r2, #0x5b]
0e06b9d2: b         #0xe06b9e2    ; -> 0xe06b9e2

; loc_0e06b9d4
0e06b9d4: cmp       r0, #0x15
0e06b9d6: beq       #0xe06ba1e    ; -> 0xe06ba1e
0e06b9d8: bhi       #0xe06ba04    ; -> 0xe06ba04
0e06b9da: cmp       r0, #1
0e06b9dc: beq       #0xe06ba0c    ; -> 0xe06ba0c
0e06b9de: cmp       r0, #0x13
0e06b9e0: beq       #0xe06ba10    ; -> 0xe06ba10

; loc_0e06b9e2
0e06b9e2: movs      r2, #0
0e06b9e4: movs      r3, #1
0e06b9e6: strb      r3, [r4, #9]
0e06b9e8: str       r2, [r4]
0e06b9ea: strh      r2, [r4, #4]
0e06b9ec: movs      r2, #0xe9
0e06b9ee: mla       r1, r2, ip, r1
0e06b9f2: ldrb.w    r0, [r1, #0x5b]
0e06b9f6: strb      r3, [r4, #7]
0e06b9f8: cmp       r0, #0x17
0e06b9fa: beq       #0xe06b9a4    ; -> 0xe06b9a4
0e06b9fc: cmp       r0, #0x15
0e06b9fe: bne       #0xe06ba22    ; -> 0xe06ba22
0e06ba00: movs      r3, #5
0e06ba02: b         #0xe06b9a6    ; -> 0xe06b9a6

; loc_0e06ba04
0e06ba04: cmp       r0, #0x17
0e06ba06: bne       #0xe06b9e2    ; -> 0xe06b9e2
0e06ba08: movs      r3, #0x87
0e06ba0a: b         #0xe06b9ce    ; -> 0xe06b9ce

; loc_0e06ba0c
0e06ba0c: movs      r3, #0x13
0e06ba0e: b         #0xe06b9ce    ; -> 0xe06b9ce

; loc_0e06ba10
0e06ba10: movs      r3, #0xe9
0e06ba12: movs      r2, #0x15
0e06ba14: mla       r3, r3, ip, r1
0e06ba18: strb.w    r2, [r3, #0x5b]
0e06ba1c: b         #0xe06b9e2    ; -> 0xe06b9e2

; loc_0e06ba1e
0e06ba1e: movs      r3, #0x17
0e06ba20: b         #0xe06b9ce    ; -> 0xe06b9ce

; loc_0e06ba22
0e06ba22: cmp       r0, #0x13
0e06ba24: bne       #0xe06ba2a    ; -> 0xe06ba2a
0e06ba26: movs      r3, #4
0e06ba28: b         #0xe06b9a6    ; -> 0xe06b9a6

; loc_0e06ba2a
0e06ba2a: cmp       r0, #1
0e06ba2c: beq       #0xe06b9b2    ; -> 0xe06b9b2
0e06ba2e: cmp       r0, #0x87
0e06ba30: beq       #0xe06b9a6    ; -> 0xe06b9a6

; loc_0e06ba32
0e06ba32: ldr.w     r3, [r7, #0x1b]
0e06ba36: cbz       r3, #0xe06ba3a    ; -> 0xe06ba3a
0e06ba38: blx       r3

; loc_0e06ba3a
0e06ba3a: movs      r0, #8
0e06ba3c: movs      r1, #0xff
0e06ba3e: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e06ba42: movs      r0, #7
0e06ba44: bl        #0xe07022c    ; -> 0xe07022c

; loc_0e06ba48
0e06ba48: movs      r3, #1
0e06ba4a: movs      r2, #0
0e06ba4c: strb      r3, [r4, #9]
0e06ba4e: str       r2, [r4]
0e06ba50: strh      r2, [r4, #4]
0e06ba52: strb      r3, [r4, #7]
0e06ba54: b         #0xe06b314    ; -> 0xe06b314

; loc_0e06ba56
0e06ba56: ldrb.w    r3, [sp, #0xc]
0e06ba5a: cmp       r3, #1
0e06ba5c: bne.w     #0xe06b314    ; -> 0xe06b314
0e06ba60: ldr.w     ip, [pc, #0x70]
0e06ba64: ldr.w     r4, [ip, #4]
0e06ba68: cmp       r4, #0
0e06ba6a: beq.w     #0xe06b92e    ; -> 0xe06b92e
0e06ba6e: movs      r2, #0xe9
0e06ba70: ldr       r1, [pc, #0x64]
0e06ba72: ldr.w     lr, [pc, #0x68]
0e06ba76: ldrb      r7, [r1, #4]
0e06ba78: mla       r2, r2, r7, r1
0e06ba7c: ldrb.w    r0, [r2, #0x5b]
0e06ba80: ldrb.w    r2, [lr]
0e06ba84: cmp       r2, r0
0e06ba86: ldrb.w    r2, [ip]
0e06ba8a: bne       #0xe06ba9e    ; -> 0xe06ba9e
0e06ba8c: mov       r3, r2

; loc_0e06ba8e
0e06ba8e: cmp       r3, #1
0e06ba90: beq.w     #0xe06b898    ; -> 0xe06b898
0e06ba94: subs      r2, r3, #2
0e06ba96: rsbs      r3, r2, #0
0e06ba98: adcs      r3, r2
0e06ba9a: lsls      r3, r3, #1
0e06ba9c: b         #0xe06b898    ; -> 0xe06b898

; loc_0e06ba9e
0e06ba9e: ldrb.w    ip, [lr, #1]
0e06baa2: cmp       ip, r0
0e06baa4: bne       #0xe06bab6    ; -> 0xe06bab6
0e06baa6: cmp       r2, #1
0e06baa8: mov       r0, r2
0e06baaa: beq       #0xe06bace    ; -> 0xe06bace
0e06baac: cmp       r2, #2
0e06baae: bne.w     #0xe06b898    ; -> 0xe06b898

; loc_0e06bab2
0e06bab2: subs      r3, #1
0e06bab4: b         #0xe06b8ca    ; -> 0xe06b8ca

; loc_0e06bab6
0e06bab6: ldrb.w    r3, [lr, #2]
0e06baba: cmp       r3, r0
0e06babc: mov       r3, r2
0e06babe: bne       #0xe06ba8e    ; -> 0xe06ba8e
0e06bac0: cmp       r2, #1
0e06bac2: beq       #0xe06bacc    ; -> 0xe06bacc
0e06bac4: cmp       r2, #2
0e06bac6: bne.w     #0xe06b8b4    ; -> 0xe06b8b4
0e06baca: b         #0xe06bab2    ; -> 0xe06bab2

; loc_0e06bacc
0e06bacc: movs      r0, #2

; loc_0e06bace
0e06bace: subs      r0, #1
0e06bad0: uxtb      r3, r0
0e06bad2: b         #0xe06b898    ; -> 0xe06b898

; loc_0e06bae4
0e06bae4: ldrb.w    r4, [sp, #0xc]
0e06bae8: cmp       r4, #1
0e06baea: bne.w     #0xe06b196    ; -> 0xe06b196
0e06baee: mov       r1, r4
0e06baf0: ldrb.w    r0, [sp, #0xe]
0e06baf4: bl        #0xe06f084    ; -> 0xe06f084
0e06baf8: cmp       r0, #0
0e06bafa: bne.w     #0xe06b196    ; -> 0xe06b196
0e06bafe: ldrh.w    r3, [sp, #0xe]
0e06bb02: strb.w    r4, [sp, #0x18]
0e06bb06: strb.w    r3, [sp, #0x19]
0e06bb0a: strb.w    r4, [sp, #0x1a]

; loc_0e06bb0e
0e06bb0e: ldrb.w    r3, [sp, #0x12]
0e06bb12: strh.w    r0, [sp, #0x1e]
0e06bb16: strb.w    r3, [sp, #0x1b]
0e06bb1a: ldrh.w    r3, [sp, #0x10]
0e06bb1e: strh.w    r0, [sp, #0x20]
0e06bb22: rev16     r3, r3
0e06bb24: strh.w    r0, [sp, #0x22]
0e06bb28: strh.w    r0, [sp, #0x24]
0e06bb2c: strh.w    r3, [sp, #0x1c]
0e06bb30: add       r1, sp, #0x34
0e06bb32: uxth      r0, r3
0e06bb34: b         #0xe06bb78    ; -> 0xe06bb78

; loc_0e06bb36
0e06bb36: ldrb.w    r3, [sp, #0x12]
0e06bb3a: strb.w    r3, [sp, #0x1b]
0e06bb3e: ldrh.w    r3, [sp, #0x10]
0e06bb42: rev16     r3, r3
0e06bb44: uxth      r0, r3
0e06bb46: strh.w    r3, [sp, #0x1c]
0e06bb4a: ldrb.w    r3, [sp, #0xc]
0e06bb4e: cmp       r3, #1
0e06bb50: bne       #0xe06bb9e    ; -> 0xe06bb9e
0e06bb52: strb.w    r3, [sp, #0x18]
0e06bb56: ldrh.w    r3, [sp, #0xe]
0e06bb5a: add       r1, sp, #0x34
0e06bb5c: strb.w    r3, [sp, #0x19]
0e06bb60: movs      r3, #2
0e06bb62: strb.w    r3, [sp, #0x1a]
0e06bb66: movs      r3, #0
0e06bb68: strh.w    r3, [sp, #0x1e]
0e06bb6c: strh.w    r3, [sp, #0x20]
0e06bb70: strh.w    r3, [sp, #0x22]
0e06bb74: strh.w    r3, [sp, #0x24]

; loc_0e06bb78
0e06bb78: bl        #0xe0804bc    ; -> 0xe0804bc
0e06bb7c: cmp       r0, #0
0e06bb7e: beq.w     #0xe06b196    ; -> 0xe06b196
0e06bb82: ldr.w     r3, [sp, #0x36]
0e06bb86: add       r0, sp, #0x18
0e06bb88: str.w     r3, [sp, #0x2e]
0e06bb8c: ldr.w     r3, [sp, #0x72]
0e06bb90: adds      r3, #6
0e06bb92: str.w     r3, [sp, #0x2a]
0e06bb96: bl        #0xe06f0b8    ; -> 0xe06f0b8
0e06bb9a: b.w       #0xe06b196    ; -> 0xe06b196

; loc_0e06bb9e
0e06bb9e: cmp       r3, #0
0e06bba0: bne.w     #0xe06b196    ; -> 0xe06b196
0e06bba4: movs      r1, #2

; loc_0e06bba6
0e06bba6: ldrb.w    r0, [sp, #0xe]
0e06bbaa: bl        #0xe06f1a8    ; -> 0xe06f1a8
0e06bbae: b.w       #0xe06b196    ; -> 0xe06b196

; loc_0e06bbb2
0e06bbb2: ldrb.w    r4, [sp, #0xc]
0e06bbb6: cmp       r4, #1
0e06bbb8: bne.w     #0xe06b196    ; -> 0xe06b196
0e06bbbc: ldrb.w    r3, [sp, #0x12]
0e06bbc0: movs      r1, #3
0e06bbc2: strb.w    r3, [sp, #0x1b]
0e06bbc6: ldrh.w    r3, [sp, #0x10]
0e06bbca: ldrb.w    r0, [sp, #0xe]
0e06bbce: rev16     r3, r3
0e06bbd0: strh.w    r3, [sp, #0x1c]
0e06bbd4: bl        #0xe06f084    ; -> 0xe06f084
0e06bbd8: cbz       r0, #0xe06bbde    ; -> 0xe06bbde
0e06bbda: movs      r1, #3
0e06bbdc: b         #0xe06bba6    ; -> 0xe06bba6

; loc_0e06bbde
0e06bbde: ldrh.w    r3, [sp, #0xe]
0e06bbe2: strb.w    r4, [sp, #0x18]
0e06bbe6: strb.w    r3, [sp, #0x19]
0e06bbea: movs      r3, #3
0e06bbec: strb.w    r3, [sp, #0x1a]
0e06bbf0: b         #0xe06bb0e    ; -> 0xe06bb0e

; loc_0e06bbf2
0e06bbf2: ldrb.w    r4, [sp, #0xc]
0e06bbf6: cmp       r4, #1
0e06bbf8: bne       #0xe06bc52    ; -> 0xe06bc52
0e06bbfa: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06bbfe: cbnz      r0, #0xe06bc1c    ; -> 0xe06bc1c
0e06bc00: ldrb.w    r3, [sp, #0x11]
0e06bc04: strb.w    r4, [sp, #0x34]
0e06bc08: strb.w    r3, [sp, #0x35]
0e06bc0c: ldrb.w    r3, [sp, #0x10]
0e06bc10: strb.w    r3, [sp, #0x36]

; loc_0e06bc14
0e06bc14: movs      r2, #3

; loc_0e06bc16
0e06bc16: movs      r0, #9
0e06bc18: add       r1, sp, #0x34
0e06bc1a: b         #0xe06b53a    ; -> 0xe06b53a

; loc_0e06bc1c
0e06bc1c: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06bc20: cmp       r0, #1
0e06bc22: mov       r4, r0
0e06bc24: bne.w     #0xe06b196    ; -> 0xe06b196
0e06bc28: bl        #0xe088848    ; -> 0xe088848
0e06bc2c: cmp       r0, #7
0e06bc2e: beq.w     #0xe06b442    ; -> 0xe06b442
0e06bc32: ldrb.w    r3, [sp, #0x11]
0e06bc36: strb.w    r4, [sp, #0x36]
0e06bc3a: strb.w    r3, [sp, #0x37]
0e06bc3e: ldrb.w    r3, [sp, #0x10]

; loc_0e06bc42
0e06bc42: strb.w    r3, [sp, #0x38]
0e06bc46: movs      r3, #3

; loc_0e06bc48
0e06bc48: movs      r0, #6
0e06bc4a: strb.w    r3, [sp, #0x34]
0e06bc4e: add       r1, sp, #0x34
0e06bc50: b         #0xe06b5a2    ; -> 0xe06b5a2

; loc_0e06bc52
0e06bc52: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06bc56: cbnz      r0, #0xe06bc64    ; -> 0xe06bc64
0e06bc58: movs      r3, #1
0e06bc5a: strb.w    r0, [sp, #0x36]
0e06bc5e: strh.w    r3, [sp, #0x34]
0e06bc62: b         #0xe06bc14    ; -> 0xe06bc14

; loc_0e06bc64
0e06bc64: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06bc68: cmp       r0, #1
0e06bc6a: mov       r4, r0
0e06bc6c: bne.w     #0xe06b196    ; -> 0xe06b196
0e06bc70: bl        #0xe088848    ; -> 0xe088848
0e06bc74: cmp       r0, #7
0e06bc76: beq.w     #0xe06b442    ; -> 0xe06b442
0e06bc7a: movs      r3, #0
0e06bc7c: strh.w    r4, [sp, #0x36]
0e06bc80: b         #0xe06bc42    ; -> 0xe06bc42

; loc_0e06bc82
0e06bc82: ldrb.w    r3, [sp, #0xc]
0e06bc86: cmp       r3, #1
0e06bc88: bne       #0xe06bcc4    ; -> 0xe06bcc4
0e06bc8a: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06bc8e: cbnz      r0, #0xe06bca0    ; -> 0xe06bca0
0e06bc90: movs      r2, #2
0e06bc92: ldrb.w    r3, [sp, #0x10]
0e06bc96: strb.w    r2, [sp, #0x34]
0e06bc9a: strb.w    r3, [sp, #0x35]
0e06bc9e: b         #0xe06bc16    ; -> 0xe06bc16

; loc_0e06bca0
0e06bca0: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06bca4: cmp       r0, #1
0e06bca6: bne.w     #0xe06b196    ; -> 0xe06b196
0e06bcaa: bl        #0xe088848    ; -> 0xe088848
0e06bcae: cmp       r0, #7
0e06bcb0: beq.w     #0xe06b442    ; -> 0xe06b442
0e06bcb4: movs      r3, #2
0e06bcb6: ldrb.w    r2, [sp, #0x10]
0e06bcba: strb.w    r3, [sp, #0x36]
0e06bcbe: strb.w    r2, [sp, #0x37]
0e06bcc2: b         #0xe06bc48    ; -> 0xe06bc48

; loc_0e06bcc4
0e06bcc4: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06bcc8: cbnz      r0, #0xe06bcd2    ; -> 0xe06bcd2
0e06bcca: movs      r2, #2
0e06bccc: strh.w    r2, [sp, #0x34]
0e06bcd0: b         #0xe06bc16    ; -> 0xe06bc16

; loc_0e06bcd2
0e06bcd2: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06bcd6: cmp       r0, #1
0e06bcd8: bne.w     #0xe06b196    ; -> 0xe06b196
0e06bcdc: bl        #0xe088848    ; -> 0xe088848
0e06bce0: cmp       r0, #7
0e06bce2: beq.w     #0xe06b442    ; -> 0xe06b442
0e06bce6: movs      r3, #2
0e06bce8: strh.w    r3, [sp, #0x36]
0e06bcec: b         #0xe06bc48    ; -> 0xe06bc48

; loc_0e06bcee
0e06bcee: movs      r2, #0xc
0e06bcf0: ldrh.w    r3, [sp, #0xe]
0e06bcf4: ldrb.w    r0, [sp, #0xc]
0e06bcf8: muls      r3, r2, r3
0e06bcfa: ldr       r1, [pc, #0x84]
0e06bcfc: cmp       r0, #1
0e06bcfe: add.w     r2, r1, r3
0e06bd02: bne       #0xe06bd6a    ; -> 0xe06bd6a
0e06bd04: strb      r0, [r1, r3]
0e06bd06: ldrb.w    r3, [sp, #0x12]
0e06bd0a: ldrb.w    r0, [sp, #0x10]
0e06bd0e: strb      r3, [r2, #2]
0e06bd10: ldrh.w    r3, [sp, #0x13]
0e06bd14: cmp       r0, #1
0e06bd16: rev16     r3, r3
0e06bd18: uxth      r4, r3
0e06bd1a: strh.w    r3, [r2, #5]
0e06bd1e: sub.w     r3, r4, #2
0e06bd22: strb      r0, [r2, #1]
0e06bd24: strh.w    r3, [r2, #3]
0e06bd28: bne       #0xe06bd32    ; -> 0xe06bd32

; loc_0e06bd2a
0e06bd2a: ldrb.w    r3, [sp, #0x11]
0e06bd2e: strb      r3, [r2, #7]
0e06bd30: b         #0xe06bd36    ; -> 0xe06bd36

; loc_0e06bd32
0e06bd32: cmp       r0, #4
0e06bd34: beq       #0xe06bd2a    ; -> 0xe06bd2a

; loc_0e06bd36
0e06bd36: movs      r2, #0
0e06bd38: movs      r0, #0xc
0e06bd3a: mov       r3, r2

; loc_0e06bd3c
0e06bd3c: mul       r4, r0, r2
0e06bd40: ldrb      r4, [r1, r4]
0e06bd42: cbz       r4, #0xe06bd48    ; -> 0xe06bd48
0e06bd44: adds      r3, #1
0e06bd46: uxtb      r3, r3

; loc_0e06bd48
0e06bd48: adds      r2, #1
0e06bd4a: cmp       r2, #8
0e06bd4c: bne       #0xe06bd3c    ; -> 0xe06bd3c
0e06bd4e: cmp       r3, #1
0e06bd50: bne.w     #0xe06b314    ; -> 0xe06b314
0e06bd54: movs      r2, #0
0e06bd56: movs      r3, #0
0e06bd58: ldr       r0, [pc, #0x28]
0e06bd5a: strd      r2, r3, [sp]
0e06bd5e: movs      r2, #0x20
0e06bd60: movs      r3, #0
0e06bd62: bl        #0xe07e960    ; -> 0xe07e960
0e06bd66: b.w       #0xe06b314    ; -> 0xe06b314

; loc_0e06bd6a
0e06bd6a: ldrb      r0, [r2, #2]
0e06bd6c: cmp       r0, #0xff
0e06bd6e: bne.w     #0xe06b314    ; -> 0xe06b314
0e06bd72: movs      r0, #0
0e06bd74: str       r0, [r1, r3]
0e06bd76: str       r0, [r2, #4]
0e06bd78: str       r0, [r2, #8]
0e06bd7a: b.w       #0xe06b314    ; -> 0xe06b314
```

## `0xe06c108` — known_ordinary_delay_cache_copy

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06c108`–`0xe06c138`（48 B）；search_limit=`0xe06c138`；指令 18 条 / 38 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_button_delay_profile_cache`、`ordinary_delay_cache_copy`、`known_ordinary_delay_cache_copy`

```asm
; ENTRY
0e06c108: movs      r0, #0xe9
0e06c10a: ldr       r3, [pc, #0x24]
0e06c10c: ldr       r2, [pc, #0x24]
0e06c10e: ldrb      r1, [r3, #4]
0e06c110: mla       r3, r0, r1, r3
0e06c114: ldrb      r1, [r3, #7]
0e06c116: strb      r1, [r2, #1]
0e06c118: ldrb      r1, [r3, #8]
0e06c11a: strb      r1, [r2, #2]
0e06c11c: ldrb      r1, [r3, #9]
0e06c11e: strb      r1, [r2, #3]
0e06c120: ldrb      r1, [r3, #0xa]
0e06c122: strb      r1, [r2, #4]
0e06c124: ldrb      r1, [r3, #0xb]
0e06c126: ldrb      r3, [r3, #0xc]
0e06c128: strb      r1, [r2, #5]
0e06c12a: strb      r3, [r2, #6]
0e06c12c: bx        lr
```

## `0xe06c138` — ordinary_pre_press_delay_get

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06c138`–`0xe06c144`（12 B）；search_limit=`0xe06c150`；指令 3 条 / 6 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06c138: ldr       r3, [pc, #4]
0e06c13a: ldrb      r0, [r3, #1]
0e06c13c: bx        lr
```

## `0xe06c150` — ordinary_pre_release_delay_get

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06c150`–`0xe06c15c`（12 B）；search_limit=`0xe06c15c`；指令 3 条 / 6 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_button_delay_getter_a`、`ordinary_pre_release_delay_get`

```asm
; ENTRY
0e06c150: ldr       r3, [pc, #4]
0e06c152: ldrb      r0, [r3, #2]
0e06c154: bx        lr
```

## `0xe06c15c` — ordinary_post_press_delay_get

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06c15c`–`0xe06c168`（12 B）；search_limit=`0xe06c168`；指令 3 条 / 6 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_button_delay_getter_b`、`ordinary_post_press_delay_get`

```asm
; ENTRY
0e06c15c: ldr       r3, [pc, #4]
0e06c15e: ldrb      r0, [r3, #3]
0e06c160: bx        lr
```

## `0xe06c168` — ordinary_post_release_delay_get

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06c168`–`0xe06c174`（12 B）；search_limit=`0xe06c174`；指令 3 条 / 6 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_button_delay_getter_c`、`ordinary_post_release_delay_get`

```asm
; ENTRY
0e06c168: ldr       r3, [pc, #4]
0e06c16a: ldrb      r0, [r3, #4]
0e06c16c: bx        lr
```

## `0xe06c174` — button_wheel_thread_create

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06c174`–`0xe06c1d8`（100 B）；search_limit=`0xe06c2c8`；指令 28 条 / 74 B
- 调用 3 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e06c174: push      {r4, lr}
0e06c176: movs      r3, #8
0e06c178: sub       sp, #0x20
0e06c17a: movs      r2, #0xa
0e06c17c: ldr       r1, [pc, #0x40]
0e06c17e: ldr       r0, [pc, #0x44]
0e06c180: bl        #0xe0855fc    ; -> msgq_init
0e06c184: movs      r2, #0
0e06c186: movs      r3, #0
0e06c188: strd      r2, r3, [sp, #0x18]
0e06c18c: movs      r3, #0
0e06c18e: movs      r2, #2
0e06c190: ldr       r4, [pc, #0x34]
0e06c192: strd      r2, r3, [sp, #0xc]
0e06c196: strd      r3, r3, [sp, #4]
0e06c19a: str       r3, [sp]
0e06c19c: mov.w     r2, #0x400
0e06c1a0: mov       r0, r4
0e06c1a2: ldr       r3, [pc, #0x28]
0e06c1a4: ldr       r1, [pc, #0x28]
0e06c1a6: bl        #0xe07dc50    ; -> 0xe07dc50
0e06c1aa: ldr       r1, [pc, #0x28]
0e06c1ac: mov       r0, r4
0e06c1ae: bl        #0xe0859ec    ; -> 0xe0859ec
0e06c1b2: mov       r0, r4
0e06c1b4: add       sp, #0x20
0e06c1b6: pop.w     {r4, lr}
0e06c1ba: b.w       #0xe07e31c    ; -> 0xe07e31c
```

## `0xe06c2c8` — ordinary_wheel_scan_complete

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06c2c8`–`0xe06c494`（460 B）；search_limit=`0xe06d1a0`；指令 176 条 / 414 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`wheel_scan`、`ordinary_wheel_scan_complete`

```asm
; ENTRY
0e06c2c8: movs      r2, #0xe9
0e06c2ca: push.w    {r4, r5, r6, r7, r8, lr}
0e06c2ce: ldr       r1, [pc, #0x198]
0e06c2d0: ldr       r5, [pc, #0x198]
0e06c2d2: ldrb      r3, [r1, #4]
0e06c2d4: ldrb      r6, [r5]
0e06c2d6: mla       r1, r2, r3, r1
0e06c2da: ldr       r2, [pc, #0x194]
0e06c2dc: ldrb      r0, [r1, #0x14]
0e06c2de: ldr       r3, [r2, #0xc]
0e06c2e0: ldr       r2, [r2, #0xc]
0e06c2e2: lsrs      r3, r3, #4
0e06c2e4: ldr       r4, [pc, #0x18c]
0e06c2e6: and       r3, r3, #2
0e06c2ea: ubfx      r2, r2, #1, #1
0e06c2ee: cmp       r0, #0
0e06c2f0: bne       #0xe06c366    ; -> 0xe06c366
0e06c2f2: orrs      r3, r2
0e06c2f4: cmp       r3, r6
0e06c2f6: strb      r3, [r4]
0e06c2f8: beq       #0xe06c31a    ; -> 0xe06c31a
0e06c2fa: ldr       r2, [pc, #0x17c]
0e06c2fc: strb      r3, [r5]
0e06c2fe: ldrb      r1, [r2]
0e06c300: orr.w     r3, r3, r1, lsl #2
0e06c304: uxtb      r3, r3
0e06c306: strb      r3, [r2]
0e06c308: and       r3, r3, #0x3f
0e06c30c: cmp       r3, #0x34
0e06c30e: beq       #0xe06c352    ; -> 0xe06c352
0e06c310: bhi       #0xe06c31e    ; -> 0xe06c31e
0e06c312: cmp       r3, #7
0e06c314: beq       #0xe06c322    ; -> 0xe06c322
0e06c316: cmp       r3, #0xb
0e06c318: beq       #0xe06c352    ; -> 0xe06c352

; loc_0e06c31a
0e06c31a: pop.w     {r4, r5, r6, r7, r8, pc}

; loc_0e06c31e
0e06c31e: cmp       r3, #0x38
0e06c320: bne       #0xe06c31a    ; -> 0xe06c31a

; loc_0e06c322
0e06c322: ldr       r3, [pc, #0x158]
0e06c324: ldrb.w    r2, [r3, #0x4c]
0e06c328: ldr       r3, [pc, #0x154]
0e06c32a: ldrb      r1, [r3]
0e06c32c: rsb       r3, r1, r1, lsl #3
0e06c330: add.w     r3, r3, r2, lsl #4

; loc_0e06c334
0e06c334: ldr       r4, [pc, #0x14c]
0e06c336: rsb       r1, r1, r1, lsl #3
0e06c33a: add.w     r0, r1, r2, lsl #4
0e06c33e: adds      r3, #4
0e06c340: add       r0, r4
0e06c342: add       r3, r4
0e06c344: ldr       r4, [pc, #0x140]
0e06c346: movs      r1, #1
0e06c348: mov       ip, r4
0e06c34a: pop.w     {r4, r5, r6, r7, r8, lr}
0e06c34e: ldrb      r0, [r0, #2]
0e06c350: bx        ip

; loc_0e06c352
0e06c352: ldr       r3, [pc, #0x128]
0e06c354: ldr       r1, [pc, #0x128]
0e06c356: ldrb.w    r2, [r3, #0x45]
0e06c35a: movs      r3, #7
0e06c35c: ldrb      r1, [r1]
0e06c35e: lsls      r0, r2, #4
0e06c360: smlabb    r3, r3, r1, r0
0e06c364: b         #0xe06c334    ; -> 0xe06c334

; loc_0e06c366
0e06c366: orr.w     r7, r3, r2
0e06c36a: ldr       r2, [pc, #0x120]
0e06c36c: mov       r3, r7
0e06c36e: ldrb.w    ip, [r2]
0e06c372: strb      r7, [r4]
0e06c374: cmp.w     ip, #0
0e06c378: beq       #0xe06c392    ; -> 0xe06c392
0e06c37a: ldr.w     ip, [pc, #0x114]
0e06c37e: ldrh.w    lr, [r1, #0x15]
0e06c382: ldrh.w    r1, [ip]
0e06c386: cmp       lr, r1
0e06c388: ittt      ls
0e06c38a: movs      r1, #0
0e06c38c: strb      r1, [r2]
0e06c38e: strh.w    r1, [ip]

; loc_0e06c392
0e06c392: cmp       r3, r6
0e06c394: beq       #0xe06c31a    ; -> 0xe06c31a
0e06c396: strb      r3, [r5]
0e06c398: ldr       r5, [pc, #0xdc]
0e06c39a: ldrb      r1, [r5]
0e06c39c: orr.w     r3, r3, r1, lsl #2
0e06c3a0: movs      r1, #9
0e06c3a2: lsrs      r1, r7
0e06c3a4: uxtb      r3, r3
0e06c3a6: lsls      r1, r1, #0x1f
0e06c3a8: strb      r3, [r5]
0e06c3aa: bpl       #0xe06c31a    ; -> 0xe06c31a
0e06c3ac: cmp       r0, #1
0e06c3ae: and       r3, r3, #0x3f
0e06c3b2: bne       #0xe06c424    ; -> 0xe06c424
0e06c3b4: cmp       r3, #0x38
0e06c3b6: bne       #0xe06c3ee    ; -> 0xe06c3ee

; loc_0e06c3b8
0e06c3b8: ldrb      r3, [r2]
0e06c3ba: cbz       r3, #0xe06c418    ; -> 0xe06c418
0e06c3bc: movs      r2, #0
0e06c3be: ldr       r3, [pc, #0xd0]
0e06c3c0: strh      r2, [r3]

; loc_0e06c3c2
0e06c3c2: ldr       r3, [pc, #0xb8]
0e06c3c4: ldrb.w    r2, [r3, #0x4c]
0e06c3c8: ldr       r3, [pc, #0xb4]
0e06c3ca: ldrb      r1, [r3]
0e06c3cc: rsb       r3, r1, r1, lsl #3
0e06c3d0: add.w     r3, r3, r2, lsl #4

; loc_0e06c3d4
0e06c3d4: ldr       r6, [pc, #0xac]
0e06c3d6: rsb       r1, r1, r1, lsl #3
0e06c3da: add.w     r0, r1, r2, lsl #4
0e06c3de: add       r0, r6
0e06c3e0: adds      r3, #4
0e06c3e2: add       r3, r6
0e06c3e4: movs      r1, #1
0e06c3e6: ldrb      r0, [r0, #2]
0e06c3e8: ldr       r6, [pc, #0x9c]
0e06c3ea: blx       r6
0e06c3ec: b         #0xe06c436    ; -> 0xe06c436

; loc_0e06c3ee
0e06c3ee: cmp       r3, #7
0e06c3f0: beq       #0xe06c3b8    ; -> 0xe06c3b8
0e06c3f2: cmp       r3, #0x34
0e06c3f4: beq       #0xe06c3fa    ; -> 0xe06c3fa
0e06c3f6: cmp       r3, #0xb
0e06c3f8: bne       #0xe06c436    ; -> 0xe06c436

; loc_0e06c3fa
0e06c3fa: ldrb      r3, [r2]
0e06c3fc: cbz       r3, #0xe06c418    ; -> 0xe06c418
0e06c3fe: movs      r2, #0
0e06c400: ldr       r3, [pc, #0x8c]
0e06c402: strh      r2, [r3]

; loc_0e06c404
0e06c404: ldr       r3, [pc, #0x74]
0e06c406: ldr       r1, [pc, #0x78]
0e06c408: ldrb.w    r2, [r3, #0x45]
0e06c40c: movs      r3, #7
0e06c40e: ldrb      r1, [r1]
0e06c410: lsls      r0, r2, #4
0e06c412: smlabb    r3, r3, r1, r0
0e06c416: b         #0xe06c3d4    ; -> 0xe06c3d4

; loc_0e06c418
0e06c418: movs      r1, #0
0e06c41a: ldr       r3, [pc, #0x74]
0e06c41c: strh      r1, [r3]
0e06c41e: movs      r3, #1
0e06c420: strb      r3, [r2]
0e06c422: b         #0xe06c31a    ; -> 0xe06c31a

; loc_0e06c424
0e06c424: cmp       r0, #2
0e06c426: bne       #0xe06c43c    ; -> 0xe06c43c
0e06c428: cmp       r3, #0x38
0e06c42a: beq       #0xe06c3b8    ; -> 0xe06c3b8
0e06c42c: cmp       r3, #7
0e06c42e: beq       #0xe06c3b8    ; -> 0xe06c3b8
0e06c430: cmp       r3, #0x34
0e06c432: beq       #0xe06c404    ; -> 0xe06c404
0e06c434: bls       #0xe06c45c    ; -> 0xe06c45c

; loc_0e06c436
0e06c436: ldrb      r3, [r4]
0e06c438: strb      r3, [r5]
0e06c43a: b         #0xe06c31a    ; -> 0xe06c31a

; loc_0e06c43c
0e06c43c: cmp       r0, #3
0e06c43e: bne       #0xe06c452    ; -> 0xe06c452
0e06c440: cmp       r3, #0x34
0e06c442: beq       #0xe06c3fa    ; -> 0xe06c3fa
0e06c444: cmp       r3, #0xb
0e06c446: beq       #0xe06c3fa    ; -> 0xe06c3fa
0e06c448: cmp       r3, #0x34
0e06c44a: bhi       #0xe06c462    ; -> 0xe06c462
0e06c44c: cmp       r3, #7

; loc_0e06c44e
0e06c44e: bne       #0xe06c436    ; -> 0xe06c436
0e06c450: b         #0xe06c3c2    ; -> 0xe06c3c2

; loc_0e06c452
0e06c452: cmp       r3, #0x34
0e06c454: beq       #0xe06c404    ; -> 0xe06c404
0e06c456: bhi       #0xe06c462    ; -> 0xe06c462
0e06c458: cmp       r3, #7
0e06c45a: beq       #0xe06c3c2    ; -> 0xe06c3c2

; loc_0e06c45c
0e06c45c: cmp       r3, #0xb
0e06c45e: beq       #0xe06c404    ; -> 0xe06c404
0e06c460: b         #0xe06c436    ; -> 0xe06c436

; loc_0e06c462
0e06c462: cmp       r3, #0x38
0e06c464: b         #0xe06c44e    ; -> 0xe06c44e
```

## `0xe06d1a0` — ordinary_idle_timeout_conversion

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d1a0`–`0xe06d1d8`（56 B）；search_limit=`0xe06d23c`；指令 16 条 / 52 B
- 调用 1 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`ordinary_sleep_seconds_to_ticks`、`ordinary_idle_timeout_conversion`

```asm
; ENTRY
0e06d1a0: mov.w     r3, #0x3e8
0e06d1a4: push      {r4, r5, r6, lr}
0e06d1a6: movs      r1, #0
0e06d1a8: mul       r4, r3, r0
0e06d1ac: movw      r5, #0x7a12
0e06d1b0: movw      r0, #0x3e7
0e06d1b4: mov.w     r2, #0x3e8
0e06d1b8: movs      r3, #0
0e06d1ba: umlal     r0, r1, r4, r5
0e06d1be: bl        #0xe0682a8    ; -> ordinary_unsigned_divide_helper
0e06d1c2: pop.w     {r4, r5, r6, lr}
0e06d1c6: mov       r3, r1
0e06d1c8: ldr       r1, [pc, #8]
0e06d1ca: mov       r2, r0
0e06d1cc: sub.w     r0, r1, #0xb0
0e06d1d0: b.w       #0xe07db68    ; -> ordinary_delayable_work_reschedule
```

## `0xe06d23c` — resume_thread_create

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d23c`–`0xe06d28c`（80 B）；search_limit=`0xe06d28c`；指令 23 条 / 62 B
- 调用 2 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e06d23c: push      {r4, lr}
0e06d23e: sub       sp, #0x20
0e06d240: movs      r2, #0
0e06d242: movs      r3, #0
0e06d244: strd      r2, r3, [sp, #0x18]
0e06d248: movs      r3, #0
0e06d24a: movs      r2, #0xa
0e06d24c: ldr       r4, [pc, #0x2c]
0e06d24e: strd      r2, r3, [sp, #0xc]
0e06d252: strd      r3, r3, [sp, #4]
0e06d256: str       r3, [sp]
0e06d258: mov.w     r2, #0x400
0e06d25c: mov       r0, r4
0e06d25e: ldr       r3, [pc, #0x20]
0e06d260: ldr       r1, [pc, #0x20]
0e06d262: bl        #0xe07dc50    ; -> 0xe07dc50
0e06d266: ldr       r1, [pc, #0x20]
0e06d268: mov       r0, r4
0e06d26a: bl        #0xe0859ec    ; -> 0xe0859ec
0e06d26e: mov       r0, r4
0e06d270: add       sp, #0x20
0e06d272: pop.w     {r4, lr}
0e06d276: b.w       #0xe07de80    ; -> ordinary_thread_self_suspend_marker_prefix
```

## `0xe06d28c` — ordinary_resume_self_suspend_wrapper

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d28c`–`0xe06d298`（12 B）；search_limit=`0xe06d298`；指令 2 条 / 6 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e06d28c: ldr       r0, [pc, #4]
0e06d28e: b.w       #0xe07de80    ; -> ordinary_thread_self_suspend_marker_prefix
```

## `0xe06d298` — resume_worker_boundary

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d298`–`0xe06d4a8`（528 B）；search_limit=`0xe06d4a8`；指令 167 条 / 472 B
- 调用 57 条；返回点 0 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06d298: push      {r3, r4, r5, r6, r7, lr}
0e06d29a: ldr       r6, [pc, #0x1d4]
0e06d29c: ldr       r7, [pc, #0x1d4]
0e06d29e: ldr       r5, [pc, #0x1d8]

; loc_0e06d2a0
0e06d2a0: bl        #0xe06e6e0    ; -> 0xe06e6e0
0e06d2a4: ldrb      r3, [r6]
0e06d2a6: cbnz      r3, #0xe06d2d6    ; -> 0xe06d2d6
0e06d2a8: bl        #0xe06a870    ; -> 0xe06a870
0e06d2ac: ldr       r3, [r7]
0e06d2ae: cbnz      r3, #0xe06d2f6    ; -> 0xe06d2f6
0e06d2b0: ldr       r1, [pc, #0x1c8]
0e06d2b2: ldrh.w    r0, [r1, #0x42]
0e06d2b6: bl        #0xe06d210    ; -> 0xe06d210
0e06d2ba: cmp       r0, #1
0e06d2bc: bne       #0xe06d33c    ; -> 0xe06d33c

; loc_0e06d2be
0e06d2be: movs      r1, #1
0e06d2c0: mov       r0, r5
0e06d2c2: bl        #0xe080404    ; -> 0xe080404

; loc_0e06d2c6
0e06d2c6: movs      r0, #8
0e06d2c8: bl        #0xe06d210    ; -> 0xe06d210
0e06d2cc: cbnz      r0, #0xe06d2d6    ; -> 0xe06d2d6
0e06d2ce: movs      r1, #1
0e06d2d0: mov       r0, r5
0e06d2d2: bl        #0xe080404    ; -> 0xe080404

; loc_0e06d2d6
0e06d2d6: mov       r0, r5
0e06d2d8: bl        #0xe0803fe    ; -> 0xe0803fe
0e06d2dc: cmp       r0, #1
0e06d2de: bne       #0xe06d34a    ; -> 0xe06d34a

; loc_0e06d2e0
0e06d2e0: bl        #0xe06e6e0    ; -> 0xe06e6e0
0e06d2e4: ldr       r0, [pc, #0x198]
0e06d2e6: bl        #0xe0803fe    ; -> 0xe0803fe
0e06d2ea: cmp       r0, #1
0e06d2ec: bne       #0xe06d388    ; -> 0xe06d388
0e06d2ee: bl        #0xe06ed5c    ; -> 0xe06ed5c

; loc_0e06d2f2
0e06d2f2: bl        #0xe06d17c    ; -> 0xe06d17c

; loc_0e06d2f6
0e06d2f6: cmp       r3, #0x11
0e06d2f8: bne       #0xe06d316    ; -> 0xe06d316
0e06d2fa: ldr       r1, [pc, #0x180]
0e06d2fc: ldrh.w    r0, [r1, #0x42]
0e06d300: bl        #0xe06d210    ; -> 0xe06d210
0e06d304: cmp       r0, #0
0e06d306: beq       #0xe06d2be    ; -> 0xe06d2be

; loc_0e06d308
0e06d308: ldrh.w    r0, [r1, #0x49]
0e06d30c: bl        #0xe06d210    ; -> 0xe06d210
0e06d310: cmp       r0, #0
0e06d312: beq       #0xe06d2be    ; -> 0xe06d2be
0e06d314: b         #0xe06d2c6    ; -> 0xe06d2c6

; loc_0e06d316
0e06d316: cmp       r3, #0x10
0e06d318: bne       #0xe06d32a    ; -> 0xe06d32a
0e06d31a: ldr       r1, [pc, #0x160]
0e06d31c: ldrh.w    r0, [r1, #0x42]
0e06d320: bl        #0xe06d210    ; -> 0xe06d210
0e06d324: cmp       r0, #1
0e06d326: bne       #0xe06d308    ; -> 0xe06d308
0e06d328: b         #0xe06d2be    ; -> 0xe06d2be

; loc_0e06d32a
0e06d32a: cmp       r3, #1
0e06d32c: bne       #0xe06d2c6    ; -> 0xe06d2c6
0e06d32e: ldr       r1, [pc, #0x14c]
0e06d330: ldrh.w    r0, [r1, #0x42]
0e06d334: bl        #0xe06d210    ; -> 0xe06d210
0e06d338: cmp       r0, #0
0e06d33a: beq       #0xe06d2be    ; -> 0xe06d2be

; loc_0e06d33c
0e06d33c: ldrh.w    r0, [r1, #0x49]
0e06d340: bl        #0xe06d210    ; -> 0xe06d210
0e06d344: cmp       r0, #1
0e06d346: bne       #0xe06d2c6    ; -> 0xe06d2c6
0e06d348: b         #0xe06d2be    ; -> 0xe06d2be

; loc_0e06d34a
0e06d34a: ldr       r0, [pc, #0x138]
0e06d34c: bl        #0xe0803fe    ; -> 0xe0803fe
0e06d350: cmp       r0, #1
0e06d352: beq       #0xe06d2e0    ; -> 0xe06d2e0
0e06d354: ldr       r0, [pc, #0x130]
0e06d356: bl        #0xe0803fe    ; -> 0xe0803fe
0e06d35a: cmp       r0, #1
0e06d35c: beq       #0xe06d2e0    ; -> 0xe06d2e0
0e06d35e: ldr       r0, [pc, #0x12c]

; loc_0e06d360
0e06d360: ldaex     r3, [r0]
0e06d364: subs      r3, #1
0e06d366: stlex     r2, r3, [r0]
0e06d36a: cmp       r2, #0
0e06d36c: bne       #0xe06d360    ; -> 0xe06d360
0e06d36e: bl        #0xe0803fe    ; -> 0xe0803fe
0e06d372: cmp       r0, #0
0e06d374: bne       #0xe06d464    ; -> 0xe06d464
0e06d376: movs      r0, #3
0e06d378: bl        #0xe06ed5c    ; -> 0xe06ed5c
0e06d37c: ldr       r3, [pc, #0x110]
0e06d37e: ldr       r2, [pc, #0x114]
0e06d380: str.w     r2, [r3, #0xff4]
0e06d384: cpsid     i
0e06d386: b         #0xe06d2f2    ; -> 0xe06d2f2

; loc_0e06d388
0e06d388: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06d38c: cmp       r0, #1
0e06d38e: bne       #0xe06d3a8    ; -> 0xe06d3a8
0e06d390: movs      r0, #2
0e06d392: bl        #0xe06ed5c    ; -> 0xe06ed5c
0e06d396: ldr       r3, [pc, #0xf8]
0e06d398: ldr       r2, [pc, #0xfc]
0e06d39a: str.w     r2, [r3, #0xff0]
0e06d39e: mov.w     r0, #0x3e8
0e06d3a2: bl        #0xe085394    ; -> 0xe085394
0e06d3a6: b         #0xe06d2f2    ; -> 0xe06d2f2

; loc_0e06d3a8
0e06d3a8: bl        #0xe06e610    ; -> 0xe06e610
0e06d3ac: bl        #0xe06e6e0    ; -> 0xe06e6e0
0e06d3b0: bl        #0xe06dd7c    ; -> 0xe06dd7c
0e06d3b4: bl        #0xe06c5e4    ; -> 0xe06c5e4
0e06d3b8: bl        #0xe06e6e0    ; -> 0xe06e6e0
0e06d3bc: bl        #0xe06acd8    ; -> 0xe06acd8
0e06d3c0: bl        #0xe06d820    ; -> spi_init
0e06d3c4: bl        #0xe06e6e0    ; -> 0xe06e6e0
0e06d3c8: bl        #0xe0729b0    ; -> 0xe0729b0
0e06d3cc: mov       r4, r0
0e06d3ce: cbz       r0, #0xe06d3e8    ; -> 0xe06d3e8
0e06d3d0: bl        #0xe06e6e0    ; -> 0xe06e6e0
0e06d3d4: mov       r0, r4
0e06d3d6: bl        #0xe072a64    ; -> 0xe072a64
0e06d3da: cmp       r0, #1
0e06d3dc: bne       #0xe06d442    ; -> 0xe06d442
0e06d3de: mov       r0, r4
0e06d3e0: bl        #0xe0728c4    ; -> ordinary_mode_initializer_selection_prefix

; loc_0e06d3e4
0e06d3e4: bl        #0xe06e6e0    ; -> 0xe06e6e0

; loc_0e06d3e8
0e06d3e8: bl        #0xe06e6e0    ; -> 0xe06e6e0
0e06d3ec: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06d3f0: mov       r4, r0
0e06d3f2: cbnz      r0, #0xe06d44e    ; -> 0xe06d44e
0e06d3f4: bl        #0xe070754    ; -> 0xe070754
0e06d3f8: mov       r0, r4
0e06d3fa: bl        #0xe06ff90    ; -> ordinary_rate_delayed_work_wrapper

; loc_0e06d3fe
0e06d3fe: bl        #0xe06e6e0    ; -> 0xe06e6e0
0e06d402: bl        #0xe06defc    ; -> Resume ordinary USB input owner
0e06d406: bl        #0xe0803fa    ; -> 0xe0803fa
0e06d40a: bl        #0xe069a94    ; -> 0xe069a94
0e06d40e: movs      r1, #0
0e06d410: mov       r0, r5
0e06d412: bl        #0xe080404    ; -> 0xe080404
0e06d416: ldr       r0, [pc, #0x84]
0e06d418: bl        #0xe080404    ; -> 0xe080404
0e06d41c: ldr       r3, [pc, #0x80]
0e06d41e: ldrb      r2, [r3]
0e06d420: cbz       r2, #0xe06d434    ; -> 0xe06d434
0e06d422: strb      r1, [r3]
0e06d424: ldr       r3, [pc, #0x7c]
0e06d426: ldr       r0, [pc, #0x60]
0e06d428: strb      r1, [r3]
0e06d42a: bl        #0xe0803fe    ; -> 0xe0803fe
0e06d42e: cbnz      r0, #0xe06d434    ; -> 0xe06d434
0e06d430: bl        #0xe0734d4    ; -> Normal recovery wrapper

; loc_0e06d434
0e06d434: bl        #0xe06e6e0    ; -> 0xe06e6e0
0e06d438: bl        #0xe06e834    ; -> 0xe06e834
0e06d43c: bl        #0xe06d28c    ; -> ordinary_resume_self_suspend_wrapper
0e06d440: b         #0xe06d2a0    ; -> 0xe06d2a0

; loc_0e06d442
0e06d442: cmp       r0, #0
0e06d444: bne       #0xe06d3e4    ; -> 0xe06d3e4
0e06d446: mov       r0, r4
0e06d448: bl        #0xe072a20    ; -> ordinary_rebind_selection_prefix
0e06d44c: b         #0xe06d3e4    ; -> 0xe06d3e4

; loc_0e06d44e
0e06d44e: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06d452: cmp       r0, #1
0e06d454: bne       #0xe06d3fe    ; -> 0xe06d3fe
0e06d456: bl        #0xe0745b0    ; -> 0xe0745b0
0e06d45a: bl        #0xe06c560    ; -> 0xe06c560
0e06d45e: bl        #0xe06ffd4    ; -> 0xe06ffd4
0e06d462: b         #0xe06d3fe    ; -> 0xe06d3fe

; loc_0e06d464
0e06d464: movs      r1, #0
0e06d466: movw      r0, #0x61b
0e06d46a: bl        #0xe07e2c0    ; -> 0xe07e2c0
0e06d46e: b         #0xe06d2a0    ; -> 0xe06d2a0
```

## `0xe06d4a8` — ordinary_resume_request_wrapper

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d4a8`–`0xe06d4b4`（12 B）；search_limit=`0xe06d4b4`；指令 2 条 / 6 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e06d4a8: ldr       r0, [pc, #4]
0e06d4aa: b.w       #0xe07e0bc    ; -> ordinary_thread_resume_marker_prefix
```

## `0xe06d4b4` — ordinary_sleep_work_init

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d4b4`–`0xe06d4c4`（16 B）；search_limit=`0xe06d4c4`；指令 3 条 / 8 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`shutdown_handler_registration`、`ordinary_sleep_work_init`

```asm
; ENTRY
0e06d4b4: ldr       r1, [pc, #4]
0e06d4b6: ldr       r0, [pc, #8]
0e06d4b8: b.w       #0xe08599e    ; -> ordinary_delayable_work_init
```

## `0xe06d4c4` — ordinary_sleep_schedule_dispatch

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d4c4`–`0xe06d4dc`（24 B）；search_limit=`0xe06d4dc`；指令 7 条 / 20 B
- 调用 0 条；返回点 0 个；尾转移 2 条；跳转表 0 个

```asm
; ENTRY
0e06d4c4: cbnz      r0, #0xe06d4d4    ; -> 0xe06d4d4
0e06d4c6: ldr       r1, [pc, #0x10]
0e06d4c8: movs      r2, #0
0e06d4ca: movs      r3, #0
0e06d4cc: sub.w     r0, r1, #0xb0
0e06d4d0: b.w       #0xe07db68    ; -> ordinary_delayable_work_reschedule

; loc_0e06d4d4
0e06d4d4: b.w       #0xe06d1a0    ; -> ordinary_idle_timeout_conversion
```

## `0xe06d4dc` — shutdown_register

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d4dc`–`0xe06d510`（52 B）；search_limit=`0xe06d538`；指令 15 条 / 42 B
- 调用 3 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e06d4dc: push      {r0, r1, r4, lr}
0e06d4de: ldr       r4, [pc, #0x28]
0e06d4e0: mov       r0, r4
0e06d4e2: bl        #0xe085992    ; -> 0xe085992
0e06d4e6: movs      r3, #0
0e06d4e8: mov.w     r2, #0x400
0e06d4ec: mov       r0, r4
0e06d4ee: ldr       r1, [pc, #0x1c]
0e06d4f0: str       r3, [sp]
0e06d4f2: movs      r3, #5
0e06d4f4: bl        #0xe07da88    ; -> 0xe07da88
0e06d4f8: bl        #0xe06d4b4    ; -> ordinary_sleep_work_init
0e06d4fc: add       sp, #8
0e06d4fe: pop.w     {r4, lr}
0e06d502: b.w       #0xe06d23c    ; -> resume_thread_create
```

## `0xe06d538` — known_ordinary_shutdown_static_control

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d538`–`0xe06d678`（320 B）；search_limit=`0xe06d678`；指令 97 条 / 274 B
- 调用 27 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`shutdown_entry`、`known_ordinary_shutdown_static_control`

```asm
; ENTRY
0e06d538: push      {r3, r4, r5, lr}
0e06d53a: bl        #0xe0708a8    ; -> 0xe0708a8
0e06d53e: mrs       r4, basepri
0e06d542: movs      r3, #0x60
0e06d544: msr       basepri_max, r3
0e06d548: isb       sy
0e06d54c: movs      r1, #1
0e06d54e: ldr       r0, [pc, #0xfc]
0e06d550: bl        #0xe080404    ; -> 0xe080404
0e06d554: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06d558: cmp       r0, #0
0e06d55a: bne       #0xe06d610    ; -> 0xe06d610
0e06d55c: ldr       r3, [pc, #0xf0]
0e06d55e: ldrb      r3, [r3]
0e06d560: cbz       r3, #0xe06d568    ; -> 0xe06d568
0e06d562: movs      r2, #1
0e06d564: ldr       r3, [pc, #0xec]
0e06d566: strb      r2, [r3]

; loc_0e06d568
0e06d568: bl        #0xe06dee8    ; -> Suspend ordinary USB input owner
0e06d56c: bl        #0xe06de10    ; -> timer_stop
0e06d570: bl        #0xe0803e6    ; -> 0xe0803e6
0e06d574: bl        #0xe069a70    ; -> 0xe069a70
0e06d578: bl        #0xe06c630    ; -> 0xe06c630
0e06d57c: bl        #0xe06d984    ; -> spi_stop
0e06d580: movs      r1, #0
0e06d582: ldr       r0, [pc, #0xd4]
0e06d584: bl        #0xe080404    ; -> 0xe080404
0e06d588: msr       basepri, r4
0e06d58c: isb       sy
0e06d590: ldr       r3, [pc, #0xc8]
0e06d592: ldr       r4, [pc, #0xcc]
0e06d594: ldrb      r5, [r3]
0e06d596: ldr       r3, [r4, #4]
0e06d598: cmp       r5, #0
0e06d59a: bne       #0xe06d636    ; -> 0xe06d636
0e06d59c: cbz       r3, #0xe06d5a8    ; -> 0xe06d5a8
0e06d59e: ldr.w     r3, [r3, #0x33]
0e06d5a2: cbz       r3, #0xe06d5a8    ; -> 0xe06d5a8
0e06d5a4: blx       r3
0e06d5a6: str       r5, [r4, #4]

; loc_0e06d5a8
0e06d5a8: movs      r1, #3
0e06d5aa: movs      r0, #8
0e06d5ac: bl        #0xe06c6f0    ; -> 0xe06c6f0
0e06d5b0: movs      r3, #0
0e06d5b2: ldr       r4, [pc, #0xb0]
0e06d5b4: ldr       r5, [pc, #0xb0]
0e06d5b6: str       r3, [r4]
0e06d5b8: ldrh.w    r1, [r5, #0x42]
0e06d5bc: mov       r0, r1
0e06d5be: bl        #0xe06d210    ; -> 0xe06d210
0e06d5c2: cbnz      r0, #0xe06d626    ; -> 0xe06d626

; loc_0e06d5c4
0e06d5c4: mov       r0, r1
0e06d5c6: bl        #0xe06d1d8    ; -> 0xe06d1d8
0e06d5ca: ldrh.w    r1, [r5, #0x49]
0e06d5ce: mov       r0, r1
0e06d5d0: bl        #0xe06d210    ; -> 0xe06d210
0e06d5d4: cbnz      r0, #0xe06d62c    ; -> 0xe06d62c

; loc_0e06d5d6
0e06d5d6: mov       r0, r1
0e06d5d8: bl        #0xe06d1d8    ; -> 0xe06d1d8
0e06d5dc: bl        #0xe06abe8    ; -> ordinary_button_stop_cleanup_prefix

; loc_0e06d5e0
0e06d5e0: bl        #0xe06d9e4    ; -> spi_teardown
0e06d5e4: movs      r3, #1
0e06d5e6: ldr       r2, [pc, #0x84]
0e06d5e8: str       r3, [r2, #0x44]
0e06d5ea: add.w     r2, r2, #0x20000
0e06d5ee: str       r3, [r2, #0x44]
0e06d5f0: bl        #0xe06e65c    ; -> 0xe06e65c
0e06d5f4: bl        #0xe06d510    ; -> 0xe06d510
0e06d5f8: bl        #0xe06e6e0    ; -> 0xe06e6e0
0e06d5fc: bl        #0xe06e824    ; -> 0xe06e824
0e06d600: ldr       r1, [pc, #0x6c]
0e06d602: ldr       r0, [pc, #0x70]
0e06d604: bl        #0xe080404    ; -> 0xe080404
0e06d608: pop.w     {r3, r4, r5, lr}
0e06d60c: b.w       #0xe06d4a8    ; -> ordinary_resume_request_wrapper

; loc_0e06d610
0e06d610: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e06d614: cmp       r0, #1
0e06d616: bne       #0xe06d568    ; -> 0xe06d568
0e06d618: bl        #0xe088820    ; -> 0xe088820
0e06d61c: bl        #0xe06c52c    ; -> 0xe06c52c
0e06d620: bl        #0xe074590    ; -> 0xe074590
0e06d624: b         #0xe06d568    ; -> 0xe06d568

; loc_0e06d626
0e06d626: movs      r3, #1
0e06d628: str       r3, [r4]
0e06d62a: b         #0xe06d5c4    ; -> 0xe06d5c4

; loc_0e06d62c
0e06d62c: ldr       r3, [r4]
0e06d62e: orr       r3, r3, #0x10
0e06d632: str       r3, [r4]
0e06d634: b         #0xe06d5d6    ; -> 0xe06d5d6

; loc_0e06d636
0e06d636: cbz       r3, #0xe06d644    ; -> 0xe06d644
0e06d638: ldr.w     r3, [r3, #0x2f]
0e06d63c: cbz       r3, #0xe06d644    ; -> 0xe06d644
0e06d63e: blx       r3
0e06d640: movs      r3, #0
0e06d642: str       r3, [r4, #4]

; loc_0e06d644
0e06d644: bl        #0xe06ab78    ; -> 0xe06ab78
0e06d648: b         #0xe06d5e0    ; -> 0xe06d5e0
```

## `0xe06d678` — ordinary_sleep_refresh_software_guard

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d678`–`0xe06d6d4`（92 B）；search_limit=`0xe06d6d4`；指令 28 条 / 74 B
- 调用 2 条；返回点 1 个；尾转移 2 条；跳转表 0 个

```asm
; ENTRY
0e06d678: push      {r3, lr}
0e06d67a: ldr       r0, [pc, #0x48]
0e06d67c: bl        #0xe0803fe    ; -> 0xe0803fe
0e06d680: cbnz      r0, #0xe06d6c0    ; -> 0xe06d6c0
0e06d682: ldr       r3, [pc, #0x44]
0e06d684: ldr.w     r2, [r3, #0xff4]
0e06d688: ldr       r3, [pc, #0x40]
0e06d68a: cmp       r2, r3
0e06d68c: bne       #0xe06d698    ; -> 0xe06d698
0e06d68e: movs      r0, #1

; loc_0e06d690
0e06d690: pop.w     {r3, lr}
0e06d694: b.w       #0xe06d1a0    ; -> ordinary_idle_timeout_conversion

; loc_0e06d698
0e06d698: bl        #0xe088848    ; -> 0xe088848
0e06d69c: cmp       r0, #8
0e06d69e: bne       #0xe06d6bc    ; -> 0xe06d6bc
0e06d6a0: movs      r1, #0xe9
0e06d6a2: ldr       r3, [pc, #0x2c]
0e06d6a4: ldrb      r2, [r3, #4]
0e06d6a6: mla       r3, r1, r2, r3
0e06d6aa: ldrh      r0, [r3, #0x10]
0e06d6ac: movw      r3, #0xffff
0e06d6b0: cmp       r0, r3
0e06d6b2: beq       #0xe06d6c0    ; -> 0xe06d6c0
0e06d6b4: pop.w     {r3, lr}
0e06d6b8: b.w       #0xe06d4c4    ; -> ordinary_sleep_schedule_dispatch

; loc_0e06d6bc
0e06d6bc: movs      r0, #0x1e
0e06d6be: b         #0xe06d690    ; -> 0xe06d690

; loc_0e06d6c0
0e06d6c0: pop       {r3, pc}
```

## `0xe06d6d4` — ordinary_single_request_guarded_helper

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d6d4`–`0xe06d6f8`（36 B）；search_limit=`0xe06d6f8`；指令 11 条 / 30 B
- 调用 2 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e06d6d4: push      {r3, lr}
0e06d6d6: ldr       r0, [pc, #0x1c]
0e06d6d8: bl        #0xe0803fe    ; -> 0xe0803fe
0e06d6dc: cbnz      r0, #0xe06d6f0    ; -> 0xe06d6f0
0e06d6de: movs      r1, #1
0e06d6e0: ldr       r0, [pc, #0x10]
0e06d6e2: bl        #0xe080404    ; -> 0xe080404
0e06d6e6: pop.w     {r3, lr}
0e06d6ea: mov       r0, r1
0e06d6ec: b.w       #0xe06d1a0    ; -> ordinary_idle_timeout_conversion

; loc_0e06d6f0
0e06d6f0: pop       {r3, pc}
```

## `0xe06d6f8` — ordinary_1unit_request_existing_boundary

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d6f8`–`0xe06d734`（60 B）；search_limit=`0xe06d7a0`；指令 17 条 / 42 B
- 调用 2 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e06d6f8: push      {r4, lr}
0e06d6fa: ldr       r3, [pc, #0x28]
0e06d6fc: ldrb      r3, [r3]
0e06d6fe: cbz       r3, #0xe06d720    ; -> 0xe06d720
0e06d700: ldr       r0, [pc, #0x24]
0e06d702: bl        #0xe0803fe    ; -> 0xe0803fe
0e06d706: mov       r1, r0
0e06d708: cbnz      r0, #0xe06d720    ; -> 0xe06d720
0e06d70a: movs      r4, #1
0e06d70c: ldr       r3, [pc, #0x1c]
0e06d70e: ldr       r0, [pc, #0x20]
0e06d710: strb      r4, [r3]
0e06d712: bl        #0xe080404    ; -> 0xe080404
0e06d716: mov       r0, r4
0e06d718: pop.w     {r4, lr}
0e06d71c: b.w       #0xe06d1a0    ; -> ordinary_idle_timeout_conversion

; loc_0e06d720
0e06d720: pop       {r4, pc}
```

## `0xe06d7a0` — spi_completion_irq

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d7a0`–`0xe06d820`（128 B）；search_limit=`0xe06d820`；指令 40 条 / 100 B
- 调用 5 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06d7a0: mov       r0, sp
0e06d7a2: bic       r1, r0, #7
0e06d7a6: mov       sp, r1
0e06d7a8: push      {r0, r3, r4, lr}
0e06d7aa: ldr       r3, [pc, #0x58]
0e06d7ac: ldr       r3, [r3]
0e06d7ae: ldr.w     r2, [r3, #0x108]
0e06d7b2: cbz       r2, #0xe06d7ec    ; -> 0xe06d7ec
0e06d7b4: movs      r2, #0
0e06d7b6: ldr       r4, [pc, #0x50]
0e06d7b8: str.w     r2, [r3, #0x108]
0e06d7bc: ldrb      r2, [r4]
0e06d7be: cbz       r2, #0xe06d7fc    ; -> 0xe06d7fc
0e06d7c0: movs      r2, #1
0e06d7c2: movs      r0, #7
0e06d7c4: str       r2, [r3, #4]
0e06d7c6: bl        #0xe080412    ; -> 0xe080412
0e06d7ca: ldr       r3, [pc, #0x40]
0e06d7cc: ldr       r3, [r3, #4]
0e06d7ce: ldr.w     r3, [r3, #0x47]
0e06d7d2: cbz       r3, #0xe06d7e0    ; -> 0xe06d7e0
0e06d7d4: ldr       r2, [pc, #0x38]
0e06d7d6: ldr       r0, [r2]
0e06d7d8: ldr       r2, [pc, #0x38]
0e06d7da: adds      r0, #1
0e06d7dc: ldrb      r1, [r2]
0e06d7de: blx       r3

; loc_0e06d7e0
0e06d7e0: movs      r3, #0
0e06d7e2: movs      r1, #1
0e06d7e4: ldr       r0, [pc, #0x30]
0e06d7e6: strb      r3, [r4]
0e06d7e8: bl        #0xe08046e    ; -> 0xe08046e

; loc_0e06d7ec
0e06d7ec: bl        #0xe075858    ; -> 0xe075858
0e06d7f0: bl        #0xe075398    ; -> irq_schedule_exit
0e06d7f4: pop.w     {r0, r3, r4, lr}
0e06d7f8: mov       sp, r0
0e06d7fa: bx        lr

; loc_0e06d7fc
0e06d7fc: ldr       r0, [pc, #0x1c]
0e06d7fe: bl        #0xe07d750    ; -> ordinary_SPI_completion_sem_give
0e06d802: b         #0xe06d7ec    ; -> 0xe06d7ec
```

## `0xe06d820` — spi_init

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d820`–`0xe06d984`（356 B）；search_limit=`0xe06d984`；指令 118 条 / 308 B
- 调用 15 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06d820: push      {r4, lr}
0e06d822: ldr       r3, [pc, #0x130]
0e06d824: ldr       r2, [pc, #0x130]
0e06d826: ldr       r4, [pc, #0x134]
0e06d828: str       r3, [r2]
0e06d82a: ldr       r2, [pc, #0x134]
0e06d82c: add.w     r1, r3, #0x14
0e06d830: str       r1, [r2]
0e06d832: ldrb      r2, [r4, #2]
0e06d834: cmp       r2, #0x8e
0e06d836: bne       #0xe06d852    ; -> 0xe06d852
0e06d838: ldr       r2, [pc, #0x128]
0e06d83a: and.w     r0, r3, r2
0e06d83e: cmp.w     r0, #0x2f000000
0e06d842: beq       #0xe06d864    ; -> 0xe06d864
0e06d844: ldr       r0, [pc, #0x120]
0e06d846: ands      r0, r3
0e06d848: ldr       r3, [pc, #0x120]
0e06d84a: cmp       r0, r3
0e06d84c: beq       #0xe06d864    ; -> 0xe06d864

; loc_0e06d84e
0e06d84e: movs      r0, #0
0e06d850: b         #0xe06d94e    ; -> 0xe06d94e

; loc_0e06d852
0e06d852: ldr       r2, [pc, #0x11c]
0e06d854: ands      r3, r2
0e06d856: cmp.w     r3, #0x2fc00000
0e06d85a: bne       #0xe06d84e    ; -> 0xe06d84e
0e06d85c: ands      r2, r1
0e06d85e: cmp.w     r2, #0x2fc00000
0e06d862: b         #0xe06d874    ; -> 0xe06d874

; loc_0e06d864
0e06d864: ands      r2, r1
0e06d866: cmp.w     r2, #0x2f000000
0e06d86a: beq       #0xe06d876    ; -> 0xe06d876
0e06d86c: ldr       r3, [pc, #0xf8]
0e06d86e: ldr       r2, [pc, #0xfc]
0e06d870: ands      r3, r1
0e06d872: cmp       r3, r2

; loc_0e06d874
0e06d874: bne       #0xe06d84e    ; -> 0xe06d84e

; loc_0e06d876
0e06d876: movs      r2, #0
0e06d878: movs      r3, #5
0e06d87a: mov       r1, r2
0e06d87c: movs      r0, #6
0e06d87e: bl        #0xe06d76c    ; -> 0xe06d76c
0e06d882: movs      r0, #3
0e06d884: bl        #0xe080412    ; -> 0xe080412
0e06d888: movs      r2, #1
0e06d88a: movs      r3, #5
0e06d88c: mov       r1, r2
0e06d88e: movs      r0, #3
0e06d890: bl        #0xe06d76c    ; -> 0xe06d76c
0e06d894: movs      r0, #5
0e06d896: bl        #0xe08042a    ; -> 0xe08042a
0e06d89a: movs      r3, #5
0e06d89c: movs      r2, #1
0e06d89e: mov       r0, r3
0e06d8a0: mov       r1, r2
0e06d8a2: bl        #0xe06d76c    ; -> 0xe06d76c
0e06d8a6: movs      r1, #1
0e06d8a8: movs      r0, #3
0e06d8aa: bl        #0xe080442    ; -> 0xe080442
0e06d8ae: movs      r1, #1
0e06d8b0: movs      r0, #5
0e06d8b2: bl        #0xe080442    ; -> 0xe080442
0e06d8b6: movs      r2, #1
0e06d8b8: movs      r3, #0
0e06d8ba: mov       r1, r2
0e06d8bc: movs      r0, #7
0e06d8be: bl        #0xe06d76c    ; -> 0xe06d76c
0e06d8c2: movs      r0, #7
0e06d8c4: bl        #0xe080412    ; -> 0xe080412
0e06d8c8: mov.w     r2, #-1
0e06d8cc: ldr       r3, [r4]
0e06d8ce: movs      r1, #0xff
0e06d8d0: str.w     r2, [r3, #0x610]
0e06d8d4: movs      r2, #6
0e06d8d6: str.w     r2, [r3, #0x554]
0e06d8da: str.w     r1, [r3, #0x5c0]
0e06d8de: str.w     r2, [r3, #0x608]
0e06d8e2: movs      r2, #5
0e06d8e4: str.w     r2, [r3, #0x604]
0e06d8e8: movs      r2, #3
0e06d8ea: str.w     r2, [r3, #0x600]
0e06d8ee: ldr       r2, [pc, #0x84]
0e06d8f0: cmp       r3, r2
0e06d8f2: beq       #0xe06d950    ; -> 0xe06d950
0e06d8f4: add.w     r2, r2, #0x1000
0e06d8f8: cmp       r3, r2
0e06d8fa: ite       ne
0e06d8fc: movs      r2, #2
0e06d8fe: movs      r2, #0x28

; loc_0e06d900
0e06d900: str.w     r2, [r3, #0x52c]
0e06d904: movs      r4, #1
0e06d906: movs      r2, #2
0e06d908: str.w     r4, [r3, #0x5ac]
0e06d90c: movs      r1, #4
0e06d90e: str.w     r2, [r3, #0x5b0]
0e06d912: movs      r2, #7
0e06d914: str.w     r1, [r3, #0x304]
0e06d918: ldr       r0, [pc, #0x5c]
0e06d91a: str.w     r2, [r3, #0x500]
0e06d91e: bl        #0xe080468    ; -> 0xe080468
0e06d922: mov       r2, r0
0e06d924: cbnz      r0, #0xe06d936    ; -> 0xe06d936
0e06d926: movw      r0, #0x1a5
0e06d92a: bl        #0xe075828    ; -> 0xe075828
0e06d92e: mov       r1, r4
0e06d930: ldr       r0, [pc, #0x44]
0e06d932: bl        #0xe08046e    ; -> 0xe08046e

; loc_0e06d936
0e06d936: movw      r0, #0x1a5
0e06d93a: bl        #0xe0757e4    ; -> 0xe0757e4
0e06d93e: movs      r1, #1
0e06d940: ldr       r0, [pc, #0x38]
0e06d942: bl        #0xe08046e    ; -> 0xe08046e
0e06d946: ldr       r0, [pc, #0x38]
0e06d948: bl        #0xe08046e    ; -> 0xe08046e
0e06d94c: mov       r0, r1

; loc_0e06d94e
0e06d94e: pop       {r4, pc}

; loc_0e06d950
0e06d950: movs      r2, #0x28
0e06d952: b         #0xe06d900    ; -> 0xe06d900
```

## `0xe06d984` — spi_stop

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d984`–`0xe06d9e4`（96 B）；search_limit=`0xe06d9e4`；指令 31 条 / 80 B
- 调用 5 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06d984: push      {r3, r4, r5, lr}
0e06d986: ldr       r0, [pc, #0x4c]
0e06d988: bl        #0xe080468    ; -> 0xe080468
0e06d98c: cbz       r0, #0xe06d9d2    ; -> 0xe06d9d2
0e06d98e: movs      r2, #0
0e06d990: ldr       r5, [pc, #0x44]
0e06d992: movs      r4, #0x64
0e06d994: ldr       r3, [r5]
0e06d996: str.w     r2, [r3, #0x104]
0e06d99a: movs      r2, #1
0e06d99c: str       r2, [r3, #4]

; loc_0e06d99e
0e06d99e: ldr       r3, [r5]
0e06d9a0: ldr.w     r3, [r3, #0x104]
0e06d9a4: cbnz      r3, #0xe06d9bc    ; -> 0xe06d9bc
0e06d9a6: movs      r0, #1
0e06d9a8: bl        #0xe084e36    ; -> 0xe084e36
0e06d9ac: subs      r4, #1
0e06d9ae: bne       #0xe06d99e    ; -> 0xe06d99e
0e06d9b0: movs      r2, #7
0e06d9b2: ldr       r3, [r5]
0e06d9b4: str.w     r4, [r3, #0x500]
0e06d9b8: str.w     r2, [r3, #0x500]

; loc_0e06d9bc
0e06d9bc: movs      r0, #7
0e06d9be: bl        #0xe080412    ; -> 0xe080412
0e06d9c2: movs      r1, #1
0e06d9c4: ldr       r0, [pc, #0x14]
0e06d9c6: bl        #0xe08046e    ; -> 0xe08046e
0e06d9ca: ldr       r0, [pc, #0x14]
0e06d9cc: bl        #0xe07d804    ; -> 0xe07d804
0e06d9d0: movs      r0, #1

; loc_0e06d9d2
0e06d9d2: pop       {r3, r4, r5, pc}
```

## `0xe06d9e4` — spi_teardown

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06d9e4`–`0xe06da7c`（152 B）；search_limit=`0xe06dc34`；指令 51 条 / 132 B
- 调用 12 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06d9e4: push      {r4, lr}
0e06d9e6: movs      r4, #0
0e06d9e8: movw      r0, #0x1a5
0e06d9ec: bl        #0xe075800    ; -> 0xe075800
0e06d9f0: bl        #0xe06d984    ; -> spi_stop
0e06d9f4: ldr       r3, [pc, #0x70]
0e06d9f6: ldr       r2, [pc, #0x74]
0e06d9f8: ldr       r3, [r3]
0e06d9fa: movs      r0, #3
0e06d9fc: str.w     r4, [r3, #0x500]
0e06da00: str.w     r2, [r3, #0x308]
0e06da04: bl        #0xe080412    ; -> 0xe080412
0e06da08: movs      r2, #1
0e06da0a: mov       r3, r4
0e06da0c: mov       r1, r2
0e06da0e: movs      r0, #3
0e06da10: bl        #0xe06d76c    ; -> 0xe06d76c
0e06da14: movs      r0, #5
0e06da16: bl        #0xe080412    ; -> 0xe080412
0e06da1a: movs      r2, #1
0e06da1c: mov       r3, r4
0e06da1e: mov       r1, r2
0e06da20: movs      r0, #5
0e06da22: bl        #0xe06d76c    ; -> 0xe06d76c
0e06da26: mov       r3, r4
0e06da28: mov       r2, r4
0e06da2a: mov       r1, r4
0e06da2c: movs      r0, #6
0e06da2e: bl        #0xe06d76c    ; -> 0xe06d76c
0e06da32: movs      r0, #7
0e06da34: bl        #0xe080412    ; -> 0xe080412
0e06da38: movs      r2, #1
0e06da3a: mov       r3, r4
0e06da3c: mov       r1, r2
0e06da3e: movs      r0, #7
0e06da40: bl        #0xe06d76c    ; -> 0xe06d76c
0e06da44: mov       r1, r4
0e06da46: movs      r0, #3
0e06da48: bl        #0xe080442    ; -> 0xe080442
0e06da4c: mov       r1, r4
0e06da4e: movs      r0, #5
0e06da50: bl        #0xe080442    ; -> 0xe080442
0e06da54: mov       r1, r4
0e06da56: ldr       r0, [pc, #0x18]
0e06da58: bl        #0xe08046e    ; -> 0xe08046e
0e06da5c: ldr       r3, [pc, #0x14]
0e06da5e: movs      r0, #1
0e06da60: strb      r4, [r3]
0e06da62: ldr       r3, [pc, #0x14]
0e06da64: strb      r4, [r3]
0e06da66: pop       {r4, pc}
```

## `0xe06dc34` — spi_launch

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06dc34`–`0xe06dce8`（180 B）；search_limit=`0xe06dce8`；指令 56 条 / 150 B
- 调用 5 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06dc34: push.w    {r3, r4, r5, r6, r7, r8, sb, lr}
0e06dc38: mov       r6, r0
0e06dc3a: ldr       r0, [pc, #0x90]
0e06dc3c: mov       r4, r1
0e06dc3e: bl        #0xe080468    ; -> 0xe080468
0e06dc42: cbnz      r0, #0xe06dc4a    ; -> 0xe06dc4a

; loc_0e06dc44
0e06dc44: movs      r0, #0

; loc_0e06dc46
0e06dc46: pop.w     {r3, r4, r5, r6, r7, r8, sb, pc}

; loc_0e06dc4a
0e06dc4a: ldr       r7, [pc, #0x84]
0e06dc4c: ldrb      r3, [r7]
0e06dc4e: and       r8, r3, #0xff
0e06dc52: cmp       r3, #0
0e06dc54: bne       #0xe06dc44    ; -> 0xe06dc44
0e06dc56: cmp       r1, #0
0e06dc58: beq       #0xe06dc44    ; -> 0xe06dc44
0e06dc5a: ldr       r0, [pc, #0x78]
0e06dc5c: bl        #0xe080468    ; -> 0xe080468
0e06dc60: cmp       r0, #0
0e06dc62: beq       #0xe06dc44    ; -> 0xe06dc44
0e06dc64: movs      r0, #7
0e06dc66: bl        #0xe08042a    ; -> 0xe08042a
0e06dc6a: mov       r1, r8
0e06dc6c: ldr       r0, [pc, #0x64]
0e06dc6e: bl        #0xe08046e    ; -> 0xe08046e
0e06dc72: mrs       sb, basepri
0e06dc76: movs      r3, #0x60
0e06dc78: msr       basepri_max, r3
0e06dc7c: isb       sy
0e06dc80: movs      r5, #1
0e06dc82: ldr       r3, [pc, #0x54]
0e06dc84: strb      r5, [r7]
0e06dc86: ldr       r7, [pc, #0x54]
0e06dc88: strb      r4, [r3]
0e06dc8a: ldr       r3, [r7]
0e06dc8c: and       r6, r6, #0x7f
0e06dc90: strb      r6, [r3]
0e06dc92: ldr       r0, [r7]
0e06dc94: mov       r2, r4
0e06dc96: add       r0, r5
0e06dc98: bl        #0xe08864a    ; -> ordinary_byte_fill
0e06dc9c: ldr       r3, [pc, #0x40]
0e06dc9e: ldr       r2, [r7]
0e06dca0: ldr       r3, [r3]
0e06dca2: add       r4, r5
0e06dca4: str.w     r2, [r3, #0x73c]
0e06dca8: ldr       r2, [pc, #0x38]
0e06dcaa: str.w     r4, [r3, #0x740]
0e06dcae: ldr       r2, [r2]
0e06dcb0: str.w     r2, [r3, #0x704]
0e06dcb4: str.w     r4, [r3, #0x708]
0e06dcb8: str.w     r8, [r3, #0x108]
0e06dcbc: str       r5, [r3]
0e06dcbe: msr       basepri, sb
0e06dcc2: isb       sy
0e06dcc6: mov       r0, r5
0e06dcc8: b         #0xe06dc46    ; -> 0xe06dc46
```

## `0xe06dce8` — timer_irq

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06dce8`–`0xe06dd7c`（148 B）；search_limit=`0xe06de10`；指令 52 条 / 126 B
- 调用 5 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06dce8: mov       r0, sp
0e06dcea: bic       r1, r0, #7
0e06dcee: mov       sp, r1
0e06dcf0: push      {r0, r4, r5, lr}
0e06dcf2: ldr       r3, [pc, #0x74]
0e06dcf4: ldr.w     r2, [r3, #0x140]
0e06dcf8: cmp       r2, #1
0e06dcfa: bne       #0xe06dd50    ; -> 0xe06dd50
0e06dcfc: movs      r5, #0
0e06dcfe: str.w     r5, [r3, #0x140]
0e06dd02: bl        #0xe072a7c    ; -> ordinary_report_selector_descriptor_gate
0e06dd06: ldr       r2, [pc, #0x64]
0e06dd08: ldr       r1, [pc, #0x64]
0e06dd0a: ldrb      r3, [r2]
0e06dd0c: ldrb      r1, [r1]
0e06dd0e: adds      r3, #1
0e06dd10: uxtb      r3, r3
0e06dd12: cmp       r1, r3
0e06dd14: ldr       r4, [pc, #0x5c]
0e06dd16: strb      r3, [r2]
0e06dd18: bls       #0xe06dd2e    ; -> 0xe06dd2e
0e06dd1a: movs      r2, #0xe9
0e06dd1c: ldrb      r3, [r4, #4]
0e06dd1e: mla       r4, r2, r3, r4
0e06dd22: ldrb      r3, [r4, #0x19]
0e06dd24: cbnz      r3, #0xe06dd50    ; -> 0xe06dd50

; loc_0e06dd26
0e06dd26: movs      r0, #0

; loc_0e06dd28
0e06dd28: bl        #0xe06c2c8    ; -> ordinary_wheel_scan_complete
0e06dd2c: b         #0xe06dd50    ; -> 0xe06dd50

; loc_0e06dd2e
0e06dd2e: strb      r5, [r2]
0e06dd30: bl        #0xe0692dc    ; -> ordinary_inactive_maintenance
0e06dd34: movs      r2, #0xe9
0e06dd36: ldrb      r3, [r4, #4]
0e06dd38: mla       r4, r2, r3, r4
0e06dd3c: ldrb      r1, [r4, #0x19]
0e06dd3e: cmp       r1, #0
0e06dd40: beq       #0xe06dd26    ; -> 0xe06dd26
0e06dd42: ldr       r2, [pc, #0x34]
0e06dd44: ldrb      r3, [r2]
0e06dd46: adds      r3, #1
0e06dd48: uxtb      r3, r3
0e06dd4a: cmp       r3, r1
0e06dd4c: bhs       #0xe06dd60    ; -> 0xe06dd60
0e06dd4e: strb      r3, [r2]

; loc_0e06dd50
0e06dd50: bl        #0xe075858    ; -> 0xe075858
0e06dd54: bl        #0xe075398    ; -> irq_schedule_exit
0e06dd58: pop.w     {r0, r4, r5, lr}
0e06dd5c: mov       sp, r0
0e06dd5e: bx        lr

; loc_0e06dd60
0e06dd60: mov       r0, r5
0e06dd62: strb      r5, [r2]
0e06dd64: b         #0xe06dd28    ; -> 0xe06dd28
```

## `0xe06de10` — timer_stop

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06de10`–`0xe06de64`（84 B）；search_limit=`0xe06de64`；指令 23 条 / 70 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06de10: push      {r4, lr}
0e06de12: movs      r4, #0
0e06de14: ldr       r3, [pc, #0x40]
0e06de16: mov.w     r0, #0x1a2
0e06de1a: strb      r4, [r3]
0e06de1c: bl        #0xe075800    ; -> 0xe075800
0e06de20: movs      r2, #4
0e06de22: movs      r0, #1
0e06de24: mov.w     r1, #-1
0e06de28: ldr       r3, [pc, #0x30]
0e06de2a: str.w     r2, [r3, #0x1b4]
0e06de2e: ldr       r3, [pc, #0x30]
0e06de30: str       r0, [r3, #0xc]
0e06de32: str       r0, [r3, #4]
0e06de34: str.w     r4, [r3, #0x508]
0e06de38: str.w     r4, [r3, #0x200]
0e06de3c: str.w     r1, [r3, #0x308]
0e06de40: str.w     r2, [r3, #0x510]
0e06de44: str.w     r4, [r3, #0x540]
0e06de48: str.w     r4, [r3, #0x544]
0e06de4c: str.w     r4, [r3, #0x548]
0e06de50: str.w     r4, [r3, #0x54c]
0e06de54: pop       {r4, pc}
```

## `0xe06de64` — rate_set

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06de64`–`0xe06de94`（48 B）；search_limit=`0xe06dee8`；指令 16 条 / 40 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06de64: cbz       r0, #0xe06de8a    ; -> 0xe06de8a
0e06de66: movs      r2, #1
0e06de68: ldr       r3, [pc, #0x20]
0e06de6a: cmp       r0, #0x7d
0e06de6c: str       r2, [r3, #0xc]
0e06de6e: iteet     eq
0e06de70: movs      r1, #0x73
0e06de72: str.w     r0, [r3, #0x540]
0e06de76: mov.w     r3, #0x3e8
0e06de7a: str.w     r1, [r3, #0x540]
0e06de7e: ite       ne
0e06de80: udiv      r3, r3, r0
0e06de84: movs      r3, #8
0e06de86: ldr       r2, [pc, #8]
0e06de88: strb      r3, [r2]

; loc_0e06de8a
0e06de8a: bx        lr
```

## `0xe06dee8` — Suspend ordinary USB input owner

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06dee8`–`0xe06defc`（20 B）；search_limit=`0xe06defc`；指令 5 条 / 16 B
- 调用 1 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`usb_suspend`、`Suspend ordinary USB input owner`

```asm
; ENTRY
0e06dee8: push      {r3, lr}
0e06deea: ldr       r0, [pc, #0xc]
0e06deec: bl        #0xe07de80    ; -> ordinary_thread_self_suspend_marker_prefix
0e06def0: pop.w     {r3, lr}
0e06def4: b.w       #0xe07354c    ; -> 0xe07354c
```

## `0xe06defc` — Resume ordinary USB input owner

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06defc`–`0xe06df14`（24 B）；search_limit=`0xe06df14`；指令 6 条 / 20 B
- 调用 2 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`usb_resume`、`Resume ordinary USB input owner`

```asm
; ENTRY
0e06defc: push      {r3, lr}
0e06defe: bl        #0xe08048a    ; -> Original report ring initialization/reset
0e06df02: ldr       r0, [pc, #0xc]
0e06df04: bl        #0xe07e0bc    ; -> ordinary_thread_resume_marker_prefix
0e06df08: pop.w     {r3, lr}
0e06df0c: b.w       #0xe073558    ; -> 0xe073558
```

## `0xe06df14` — Ordinary source gate / software time mark

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06df14`–`0xe06df48`（52 B）；search_limit=`0xe06df48`；指令 14 条 / 44 B
- 调用 3 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06df14: movs      r1, #1
0e06df16: push      {r3, r4, r5, lr}
0e06df18: ldr       r0, [pc, #0x24]
0e06df1a: bl        #0xe08047c    ; -> ordinary_source_gate_atomic_store
0e06df1e: bl        #0xe085ca2    ; -> 0xe085ca2
0e06df22: mov.w     r4, #0x3e8
0e06df26: umull     r0, r5, r0, r4
0e06df2a: movs      r3, #0
0e06df2c: movw      r2, #0x7a12
0e06df30: mla       r1, r4, r1, r5
0e06df34: bl        #0xe0682a8    ; -> ordinary_unsigned_divide_helper
0e06df38: ldr       r3, [pc, #8]
0e06df3a: strd      r0, r1, [r3]
0e06df3e: pop       {r3, r4, r5, pc}
```

## `0xe06df48` — ordinary_lifecycle_clear_source_gate_and_mark

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06df48`–`0xe06df68`（32 B）；search_limit=`0xe06df88`；指令 9 条 / 22 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06df48: movs      r1, #0
0e06df4a: push      {r3, lr}
0e06df4c: ldr       r0, [pc, #0x10]
0e06df4e: bl        #0xe08047c    ; -> ordinary_source_gate_atomic_store
0e06df52: movs      r0, #0
0e06df54: movs      r1, #0
0e06df56: ldr       r3, [pc, #0xc]
0e06df58: strd      r0, r1, [r3]
0e06df5c: pop       {r3, pc}
```

## `0xe06df88` — source_publish

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06df88`–`0xe06e034`（172 B）；search_limit=`0xe06e034`；指令 59 条 / 152 B
- 调用 6 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06df88: push      {r3, r4, r5, r6, r7, lr}
0e06df8a: ldr       r3, [pc, #0x94]
0e06df8c: mov       r7, r0
0e06df8e: ldrb      r3, [r3]
0e06df90: mov       r6, r1
0e06df92: mov       r5, r2
0e06df94: cbnz      r3, #0xe06df9a    ; -> 0xe06df9a

; loc_0e06df96
0e06df96: movs      r0, #0

; loc_0e06df98
0e06df98: pop       {r3, r4, r5, r6, r7, pc}

; loc_0e06df9a
0e06df9a: ldr       r3, [pc, #0x88]
0e06df9c: ldrb      r3, [r3]
0e06df9e: cmp       r3, #2
0e06dfa0: bne       #0xe06df96    ; -> 0xe06df96
0e06dfa2: ldr       r3, [pc, #0x84]
0e06dfa4: lda       r3, [r3]
0e06dfa8: cbz       r3, #0xe06dfec    ; -> 0xe06dfec
0e06dfaa: ldr       r4, [pc, #0x80]
0e06dfac: ldrd      r2, r3, [r4]
0e06dfb0: cmp       r2, #1
0e06dfb2: sbcs      r3, r3, #0
0e06dfb6: blt       #0xe06df96    ; -> 0xe06df96
0e06dfb8: bl        #0xe085ca2    ; -> 0xe085ca2
0e06dfbc: mov.w     ip, #0x3e8
0e06dfc0: umull     r0, lr, r0, ip
0e06dfc4: movw      r2, #0x7a12
0e06dfc8: movs      r3, #0
0e06dfca: mla       r1, ip, r1, lr
0e06dfce: bl        #0xe0682a8    ; -> ordinary_unsigned_divide_helper
0e06dfd2: ldrd      r3, r2, [r4]
0e06dfd6: subs      r0, r0, r3
0e06dfd8: movw      r3, #0xbb9
0e06dfdc: sbc.w     r1, r1, r2
0e06dfe0: cmp       r0, r3
0e06dfe2: sbcs      r1, r1, #0
0e06dfe6: blt       #0xe06df96    ; -> 0xe06df96
0e06dfe8: bl        #0xe06df48    ; -> ordinary_lifecycle_clear_source_gate_and_mark

; loc_0e06dfec
0e06dfec: cmp       r6, #0
0e06dfee: beq       #0xe06df96    ; -> 0xe06df96
0e06dff0: cmp       r5, #0
0e06dff2: beq       #0xe06df96    ; -> 0xe06df96
0e06dff4: movs      r0, #0x18
0e06dff6: bl        #0xe07ea68    ; -> source_alloc
0e06dffa: mov       r4, r0
0e06dffc: cmp       r0, #0
0e06dffe: beq       #0xe06df96    ; -> 0xe06df96
0e06e000: cmp       r5, #0x10
0e06e002: mov       r2, r5
0e06e004: it        hs
0e06e006: movs      r2, #0x10
0e06e008: mov       r1, r6
0e06e00a: strb      r2, [r0, #4]
0e06e00c: strb      r7, [r0, #5]
0e06e00e: adds      r0, #6
0e06e010: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e06e014: ldr       r0, [pc, #0x18]
0e06e016: mov       r1, r4
0e06e018: bl        #0xe0857d0    ; -> source_queue_append
0e06e01c: movs      r0, #1
0e06e01e: b         #0xe06df98    ; -> 0xe06df98
```

## `0xe06e034` — ordinary_aux_IN_completion_direct_target_boundary

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe06e034`–`0xe06e0d8`（164 B）；search_limit=`0xe06e0d8`；指令 64 条 / 156 B
- 调用 6 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06e034: push      {r4, r5, lr}
0e06e036: sub       sp, #0x24
0e06e038: ldr       r3, [pc, #0x94]
0e06e03a: lda       r3, [r3]
0e06e03e: cmp       r3, #1
0e06e040: bne       #0xe06e0cc    ; -> 0xe06e0cc
0e06e042: movs      r0, #5
0e06e044: bl        #0xe06ea3c    ; -> 0xe06ea3c
0e06e048: cbz       r0, #0xe06e050    ; -> 0xe06e050
0e06e04a: movs      r0, #5
0e06e04c: bl        #0xe088810    ; -> 0xe088810

; loc_0e06e050
0e06e050: add       r1, sp, #4
0e06e052: movs      r0, #5
0e06e054: bl        #0xe0887f0    ; -> 0xe0887f0
0e06e058: mov       r1, r0
0e06e05a: cbz       r0, #0xe06e0c4    ; -> 0xe06e0c4
0e06e05c: add       r3, sp, #8
0e06e05e: ldm       r3!, {r0, r1}
0e06e060: ldrb.w    r3, [sp, #6]
0e06e064: ldr       r4, [pc, #0x6c]
0e06e066: and       r3, r3, #0x3f
0e06e06a: cmp       r3, #5
0e06e06c: str       r0, [r4]
0e06e06e: str       r1, [r4, #4]
0e06e070: beq       #0xe06e088    ; -> 0xe06e088
0e06e072: cmp       r3, #6
0e06e074: beq       #0xe06e0b0    ; -> 0xe06e0b0
0e06e076: cmp       r3, #4
0e06e078: bne       #0xe06e0aa    ; -> 0xe06e0aa
0e06e07a: add       r2, sp, #8
0e06e07c: ldm       r2!, {r0, r1}
0e06e07e: str.w     r0, [r4, #1]
0e06e082: str.w     r1, [r4, #5]
0e06e086: b         #0xe06e096    ; -> 0xe06e096

; loc_0e06e088
0e06e088: add       r3, sp, #8
0e06e08a: ldm       r3!, {r0, r1}
0e06e08c: movs      r3, #3
0e06e08e: str.w     r0, [r4, #1]
0e06e092: str.w     r1, [r4, #5]

; loc_0e06e096
0e06e096: movs      r5, #9

; loc_0e06e098
0e06e098: movs      r1, #0
0e06e09a: ldr       r0, [pc, #0x34]
0e06e09c: strb      r3, [r4]
0e06e09e: bl        #0xe08047c    ; -> ordinary_source_gate_atomic_store
0e06e0a2: mov       r1, r5
0e06e0a4: ldr       r0, [pc, #0x2c]
0e06e0a6: bl        #0xe06eae8    ; -> 0xe06eae8

; loc_0e06e0aa
0e06e0aa: movs      r0, #1

; loc_0e06e0ac
0e06e0ac: add       sp, #0x24
0e06e0ae: pop       {r4, r5, pc}

; loc_0e06e0b0
0e06e0b0: ldrb.w    r3, [sp, #8]
0e06e0b4: cmp       r3, #1
0e06e0b6: beq       #0xe06e0c0    ; -> 0xe06e0c0
0e06e0b8: cmp       r3, #2
0e06e0ba: bne       #0xe06e0aa    ; -> 0xe06e0aa
0e06e0bc: mov       r5, r3
0e06e0be: b         #0xe06e098    ; -> 0xe06e098

; loc_0e06e0c0
0e06e0c0: movs      r5, #3
0e06e0c2: b         #0xe06e098    ; -> 0xe06e098

; loc_0e06e0c4
0e06e0c4: ldr       r0, [pc, #8]
0e06e0c6: bl        #0xe08047c    ; -> ordinary_source_gate_atomic_store
0e06e0ca: b         #0xe06e0aa    ; -> 0xe06e0aa

; loc_0e06e0cc
0e06e0cc: movs      r0, #0
0e06e0ce: b         #0xe06e0ac    ; -> 0xe06e0ac
```

## `0xe06e0d8` — first_submit

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06e0d8`–`0xe06e110`（56 B）；search_limit=`0xe06e9a8`；指令 19 条 / 46 B
- 调用 2 条；返回点 0 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06e0d8: push      {lr}
0e06e0da: sub       sp, #0x24
0e06e0dc: movs      r0, #1
0e06e0de: add       r1, sp, #4
0e06e0e0: bl        #0xe0887f0    ; -> 0xe0887f0
0e06e0e4: cbz       r0, #0xe06e100    ; -> 0xe06e100
0e06e0e6: ldr       r3, [pc, #0x20]
0e06e0e8: lda       r3, [r3]
0e06e0ec: cbnz      r3, #0xe06e100    ; -> 0xe06e100
0e06e0ee: ldr       r2, [pc, #0x1c]
0e06e0f0: add       r3, sp, #8
0e06e0f2: ldm       r3!, {r0, r1}
0e06e0f4: str       r0, [r2]
0e06e0f6: str       r1, [r2, #4]
0e06e0f8: mov       r0, r2
0e06e0fa: movs      r1, #8
0e06e0fc: bl        #0xe06ea84    ; -> usb_submit

; loc_0e06e100
0e06e100: add       sp, #0x24
0e06e102: ldr       pc, [sp], #4
```

## `0xe06e9a8` — ring_push

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06e9a8`–`0xe06ea3c`（148 B）；search_limit=`0xe06ea84`；指令 52 条 / 142 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06e9a8: push.w    {r3, r4, r5, r6, r7, r8, sb, sl, fp, lr}
0e06e9ac: mov       r7, r0
0e06e9ae: mov       r5, r2
0e06e9b0: mov       r0, r1
0e06e9b2: cmp       r1, #0
0e06e9b4: beq       #0xe06ea2e    ; -> 0xe06ea2e
0e06e9b6: cmp       r2, #0
0e06e9b8: beq       #0xe06ea32    ; -> 0xe06ea32
0e06e9ba: mov.w     sb, #0x280
0e06e9be: mul       r8, sb, r7
0e06e9c2: ldr       r4, [pc, #0x74]
0e06e9c4: ldrb.w    r0, [r4, r8]
0e06e9c8: add.w     r6, r4, r8
0e06e9cc: cbnz      r0, #0xe06ea32    ; -> 0xe06ea32
0e06e9ce: ldrb      r3, [r6, #5]
0e06e9d0: cmp       r3, r2
0e06e9d2: bls       #0xe06ea2e    ; -> 0xe06ea2e
0e06e9d4: mrs       sl, basepri
0e06e9d8: movs      r3, #0x60
0e06e9da: msr       basepri_max, r3
0e06e9de: isb       sy
0e06e9e2: mov.w     fp, #0x19
0e06e9e6: ldrb      r0, [r6, #2]
0e06e9e8: add.w     r3, r8, #0xe
0e06e9ec: smlabb    r0, fp, r0, r3
0e06e9f0: add       r0, r4
0e06e9f2: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e06e9f6: ldrb      r3, [r6, #2]
0e06e9f8: ldrb      r2, [r6, #4]
0e06e9fa: mla       fp, fp, r3, r8
0e06e9fe: adds      r3, #1
0e06ea00: uxtb      r3, r3
0e06ea02: cmp       r2, r3
0e06ea04: it        ls
0e06ea06: movs      r3, #0
0e06ea08: ldrb      r2, [r6, #3]
0e06ea0a: strb      r3, [r6, #2]
0e06ea0c: cmp       r2, r3
0e06ea0e: itt       eq
0e06ea10: movs      r3, #1
0e06ea12: strb.w    r3, [r4, r8]
0e06ea16: movs      r3, #0
0e06ea18: add       fp, r4
0e06ea1a: mla       r4, sb, r7, r4
0e06ea1e: strb.w    r5, [fp, #0xc]
0e06ea22: strb      r3, [r4, #1]
0e06ea24: msr       basepri, sl
0e06ea28: isb       sy
0e06ea2c: movs      r0, #1

; loc_0e06ea2e
0e06ea2e: pop.w     {r3, r4, r5, r6, r7, r8, sb, sl, fp, pc}

; loc_0e06ea32
0e06ea32: movs      r0, #0
0e06ea34: b         #0xe06ea2e    ; -> 0xe06ea2e
```

## `0xe06ea84` — usb_submit

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06ea84`–`0xe06eae8`（100 B）；search_limit=`0xe06ff10`；指令 34 条 / 82 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06ea84: push      {r3, r4, r5, lr}
0e06ea86: mov       r5, r1
0e06ea88: ldr       r4, [pc, #0x4c]
0e06ea8a: lda       r3, [r4]
0e06ea8e: cmp       r3, #1
0e06ea90: beq       #0xe06ead2    ; -> 0xe06ead2
0e06ea92: ldr       r3, [pc, #0x48]
0e06ea94: ldrb      r3, [r3]
0e06ea96: cmp       r3, #2
0e06ea98: bne       #0xe06ead2    ; -> 0xe06ead2
0e06ea9a: cbz       r0, #0xe06ead2    ; -> 0xe06ead2
0e06ea9c: movs      r3, #1

; loc_0e06ea9e
0e06ea9e: ldaex     r2, [r4]
0e06eaa2: stlex     r1, r3, [r4]
0e06eaa6: cmp       r1, #0
0e06eaa8: bne       #0xe06ea9e    ; -> 0xe06ea9e
0e06eaaa: mov       r1, r0
0e06eaac: mov       r2, r5
0e06eaae: ldr       r0, [pc, #0x30]
0e06eab0: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e06eab4: ldr       r3, [pc, #0x2c]
0e06eab6: ldr       r2, [pc, #0x28]
0e06eab8: ldr       r0, [r3]
0e06eaba: uxth      r1, r5
0e06eabc: bl        #0xe082718    ; -> hid_submit
0e06eac0: cbz       r0, #0xe06ead0    ; -> 0xe06ead0
0e06eac2: movs      r3, #0

; loc_0e06eac4
0e06eac4: ldaex     r2, [r4]
0e06eac8: stlex     r1, r3, [r4]
0e06eacc: cmp       r1, #0
0e06eace: bne       #0xe06eac4    ; -> 0xe06eac4

; loc_0e06ead0
0e06ead0: pop       {r3, r4, r5, pc}

; loc_0e06ead2
0e06ead2: movs      r0, #0xff
0e06ead4: b         #0xe06ead0    ; -> 0xe06ead0
```

## `0xe06ff10` — ordinary_rate_timeout_conversion

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06ff10`–`0xe06ff40`（48 B）；search_limit=`0xe06ff90`；指令 14 条 / 42 B
- 调用 1 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`ordinary_rate_positive_timeout_conversion`、`ordinary_rate_timeout_conversion`

```asm
; ENTRY
0e06ff10: movw      r3, #0x7a12
0e06ff14: muls      r0, r3, r0
0e06ff16: mov.w     r2, #0x3e8
0e06ff1a: movs      r3, #0
0e06ff1c: push      {r4, lr}
0e06ff1e: movs      r1, #0
0e06ff20: addw      r0, r0, #0x3e7
0e06ff24: bl        #0xe0682a8    ; -> ordinary_unsigned_divide_helper
0e06ff28: pop.w     {r4, lr}
0e06ff2c: mov       r3, r1
0e06ff2e: ldr       r1, [pc, #0xc]
0e06ff30: mov       r2, r0
0e06ff32: sub.w     r0, r1, #0xb0
0e06ff36: b.w       #0xe07db68    ; -> ordinary_delayable_work_reschedule
```

## `0xe06ff90` — ordinary_rate_delayed_work_wrapper

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06ff90`–`0xe06ffa8`（24 B）；search_limit=`0xe06ffa8`；指令 7 条 / 20 B
- 调用 0 条；返回点 0 个；尾转移 2 条；跳转表 0 个

```asm
; ENTRY
0e06ff90: cbnz      r0, #0xe06ffa0    ; -> 0xe06ffa0
0e06ff92: ldr       r1, [pc, #0x10]
0e06ff94: movs      r2, #0
0e06ff96: movs      r3, #0
0e06ff98: sub.w     r0, r1, #0xb0
0e06ff9c: b.w       #0xe07db68    ; -> ordinary_delayable_work_reschedule

; loc_0e06ffa0
0e06ffa0: b.w       #0xe06ff10    ; -> ordinary_rate_timeout_conversion
```

## `0xe06ffa8` — ordinary_rate_enum_lookup

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06ffa8`–`0xe06ffc8`（32 B）；search_limit=`0xe06ffc8`；指令 12 条 / 26 B
- 调用 0 条；返回点 2 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e06ffa8: movs      r3, #0
0e06ffaa: ldr       r2, [pc, #0x18]

; loc_0e06ffac
0e06ffac: ldrb      r1, [r2], #1
0e06ffb0: cmp       r1, r0
0e06ffb2: beq       #0xe06ffbe    ; -> 0xe06ffbe
0e06ffb4: adds      r3, #1
0e06ffb6: cmp       r3, #7
0e06ffb8: bne       #0xe06ffac    ; -> 0xe06ffac
0e06ffba: movs      r0, #1
0e06ffbc: bx        lr

; loc_0e06ffbe
0e06ffbe: uxtb      r0, r3
0e06ffc0: bx        lr
```

## `0xe06ffc8` — ordinary_transport_selector_getter

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe06ffc8`–`0xe06ffd4`（12 B）；search_limit=`0xe0704d8`；指令 3 条 / 6 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`transport_selector`、`ordinary_transport_selector_getter`

```asm
; ENTRY
0e06ffc8: ldr       r3, [pc, #4]
0e06ffca: ldrb      r0, [r3]
0e06ffcc: bx        lr
```

## `0xe0704d8` — profile_apply

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0704d8`–`0xe0706f8`（544 B）；search_limit=`0xe0708e8`；指令 208 条 / 518 B
- 调用 11 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0704d8: push      {r4, r5, r6, lr}
0e0704da: ldr       r3, [pc, #0x204]
0e0704dc: ldr       r5, [pc, #0x204]
0e0704de: ldrb      r3, [r3]
0e0704e0: cmp       r3, #0
0e0704e2: beq       #0xe070576    ; -> 0xe070576
0e0704e4: movs      r0, #4
0e0704e6: bl        #0xe080314    ; -> 0xe080314
0e0704ea: movs      r1, #0xe9
0e0704ec: ldr       r3, [pc, #0x1f8]
0e0704ee: ldrb      r2, [r3, #4]
0e0704f0: mla       r3, r1, r2, r3
0e0704f4: ldrb.w    r3, [r3, #0x55]
0e0704f8: strb      r3, [r5]

; loc_0e0704fa
0e0704fa: movs      r0, #8
0e0704fc: bl        #0xe07022c    ; -> 0xe07022c

; loc_0e070500
0e070500: ldr       r4, [pc, #0x1e8]
0e070502: ldr       r3, [r4, #4]
0e070504: cbz       r3, #0xe070510    ; -> 0xe070510
0e070506: ldr.w     r3, [r3, #0x3b]
0e07050a: cbz       r3, #0xe070510    ; -> 0xe070510
0e07050c: ldrb      r0, [r5]
0e07050e: blx       r3

; loc_0e070510
0e070510: ldrb      r3, [r5]
0e070512: cmp       r3, #0x10
0e070514: bhi       #0xe0705aa    ; -> 0xe0705aa
0e070516: it        eq
0e070518: movs      r3, #1
0e07051a: ldr       r2, [pc, #0x1d4]
0e07051c: mov.w     r0, #0x3e8
0e070520: strb      r3, [r2]
0e070522: bl        #0xe06de64    ; -> rate_set
0e070526: movs      r0, #1
0e070528: bl        #0xe080314    ; -> 0xe080314
0e07052c: movs      r1, #0xe9
0e07052e: ldr       r3, [pc, #0x1b8]
0e070530: ldrb      r2, [r3, #4]
0e070532: mla       r3, r1, r2, r3
0e070536: ldrb.w    r2, [r3, #0x59]
0e07053a: cbz       r2, #0xe070594    ; -> 0xe070594

; loc_0e07053c
0e07053c: ldrb      r0, [r4]
0e07053e: ldrb.w    r2, [r3, #0x5d]
0e070542: cmp       r0, #4
0e070544: ldr       r3, [r4, #4]
0e070546: bne.w     #0xe0706ac    ; -> 0xe0706ac
0e07054a: cmp       r2, #0
0e07054c: beq.w     #0xe07069c    ; -> 0xe07069c
0e070550: cmp       r3, #0
0e070552: beq.w     #0xe07069a    ; -> 0xe07069a
0e070556: ldr.w     r2, [r3, #0xf]
0e07055a: cmp       r2, #0
0e07055c: beq.w     #0xe07069a    ; -> 0xe07069a
0e070560: ldr.w     r3, [r3, #7]
0e070564: blx       r3
0e070566: cmp       r0, #4
0e070568: beq.w     #0xe07068a    ; -> 0xe07068a

; loc_0e07056c
0e07056c: ldr       r3, [r4, #4]
0e07056e: ldr.w     r3, [r3, #0xf]

; loc_0e070572
0e070572: movs      r0, #4
0e070574: b         #0xe0705a4    ; -> 0xe0705a4

; loc_0e070576
0e070576: ldr       r3, [pc, #0x17c]
0e070578: ldrb      r3, [r3]
0e07057a: cmp       r3, #1
0e07057c: bne       #0xe070500    ; -> 0xe070500
0e07057e: movs      r1, #0xe9
0e070580: ldr       r3, [pc, #0x164]
0e070582: ldrb      r2, [r3, #4]
0e070584: mla       r3, r1, r2, r3
0e070588: ldrb.w    r0, [r3, #0x55]
0e07058c: strb      r0, [r5]
0e07058e: bl        #0xe088830    ; -> 0xe088830
0e070592: b         #0xe0704fa    ; -> 0xe0704fa

; loc_0e070594
0e070594: ldr       r3, [r4, #4]
0e070596: cmp       r3, #0
0e070598: beq       #0xe07069a    ; -> 0xe07069a
0e07059a: ldr.w     r3, [r3, #0xf]
0e07059e: cmp       r3, #0
0e0705a0: beq       #0xe07069a    ; -> 0xe07069a
0e0705a2: movs      r0, #2

; loc_0e0705a4
0e0705a4: pop.w     {r4, r5, r6, lr}
0e0705a8: bx        r3

; loc_0e0705aa
0e0705aa: cmp       r3, #0x20
0e0705ac: bne       #0xe0705fc    ; -> 0xe0705fc
0e0705ae: movs      r2, #1
0e0705b0: ldr       r3, [pc, #0x13c]
0e0705b2: mov.w     r0, #0x1f4
0e0705b6: strb      r2, [r3]
0e0705b8: bl        #0xe06de64    ; -> rate_set
0e0705bc: movs      r0, #2
0e0705be: bl        #0xe080314    ; -> 0xe080314
0e0705c2: movs      r1, #0xe9
0e0705c4: ldr       r3, [pc, #0x120]
0e0705c6: ldrb      r2, [r3, #4]
0e0705c8: mla       r3, r1, r2, r3
0e0705cc: ldrb.w    r2, [r3, #0x59]
0e0705d0: cmp       r2, #0
0e0705d2: bne       #0xe07053c    ; -> 0xe07053c
0e0705d4: ldrb      r3, [r4]
0e0705d6: cmp       r3, #4
0e0705d8: bne       #0xe070648    ; -> 0xe070648
0e0705da: ldr       r3, [r4, #4]
0e0705dc: cmp       r3, #0
0e0705de: beq       #0xe07069a    ; -> 0xe07069a
0e0705e0: ldr.w     r3, [r3, #7]
0e0705e4: cmp       r3, #0
0e0705e6: beq       #0xe07069a    ; -> 0xe07069a
0e0705e8: blx       r3
0e0705ea: cmp       r0, #6
0e0705ec: beq       #0xe07069a    ; -> 0xe07069a
0e0705ee: ldr       r3, [r4, #4]
0e0705f0: ldr.w     r3, [r3, #0xf]
0e0705f4: cmp       r3, #0
0e0705f6: beq       #0xe07069a    ; -> 0xe07069a
0e0705f8: movs      r0, #6
0e0705fa: b         #0xe0705a4    ; -> 0xe0705a4

; loc_0e0705fc
0e0705fc: cmp       r3, #0x40
0e0705fe: bne       #0xe070660    ; -> 0xe070660
0e070600: movs      r2, #1
0e070602: ldr       r3, [pc, #0xec]
0e070604: movs      r0, #0xfa
0e070606: strb      r2, [r3]
0e070608: bl        #0xe06de64    ; -> rate_set
0e07060c: movs      r0, #3
0e07060e: bl        #0xe080314    ; -> 0xe080314
0e070612: movs      r1, #0xe9
0e070614: ldr       r3, [pc, #0xd0]
0e070616: ldrb      r2, [r3, #4]
0e070618: mla       r3, r1, r2, r3
0e07061c: ldrb.w    r2, [r3, #0x59]
0e070620: cmp       r2, #0
0e070622: bne       #0xe07053c    ; -> 0xe07053c
0e070624: ldrb      r3, [r4]
0e070626: cmp       r3, #4
0e070628: bne       #0xe070648    ; -> 0xe070648
0e07062a: ldr       r3, [r4, #4]
0e07062c: cmp       r3, #0
0e07062e: beq       #0xe07069a    ; -> 0xe07069a
0e070630: ldr.w     r3, [r3, #7]
0e070634: cbz       r3, #0xe07069a    ; -> 0xe07069a
0e070636: blx       r3
0e070638: cmp       r0, #7
0e07063a: beq       #0xe07069a    ; -> 0xe07069a
0e07063c: ldr       r3, [r4, #4]
0e07063e: ldr.w     r3, [r3, #0xf]
0e070642: cbz       r3, #0xe07069a    ; -> 0xe07069a
0e070644: movs      r0, #7
0e070646: b         #0xe0705a4    ; -> 0xe0705a4

; loc_0e070648
0e070648: cmp       r3, #2
0e07064a: bne       #0xe07069a    ; -> 0xe07069a

; loc_0e07064c
0e07064c: ldr       r3, [r4, #4]
0e07064e: cbz       r3, #0xe07069a    ; -> 0xe07069a
0e070650: ldr.w     r3, [r3, #7]
0e070654: cbz       r3, #0xe07069a    ; -> 0xe07069a
0e070656: blx       r3
0e070658: cmp       r0, #4
0e07065a: beq       #0xe07069a    ; -> 0xe07069a
0e07065c: ldr       r3, [r4, #4]
0e07065e: b         #0xe0706d2    ; -> 0xe0706d2

; loc_0e070660
0e070660: cmp       r3, #0x80
0e070662: bne       #0xe07069a    ; -> 0xe07069a
0e070664: movs      r2, #1
0e070666: ldr       r3, [pc, #0x88]
0e070668: movs      r0, #0x7d
0e07066a: strb      r2, [r3]
0e07066c: bl        #0xe06de64    ; -> rate_set
0e070670: movs      r0, #3
0e070672: bl        #0xe080314    ; -> 0xe080314
0e070676: movs      r1, #0xe9
0e070678: ldr       r3, [pc, #0x6c]
0e07067a: ldrb      r2, [r3, #4]
0e07067c: mla       r3, r1, r2, r3
0e070680: ldrb.w    r2, [r3, #0x59]
0e070684: cmp       r2, #0
0e070686: beq       #0xe07064c    ; -> 0xe07064c
0e070688: b         #0xe07053c    ; -> 0xe07053c

; loc_0e07068a
0e07068a: ldr       r3, [r4, #4]
0e07068c: ldr.w     r3, [r3, #0xb]
0e070690: cbz       r3, #0xe07069a    ; -> 0xe07069a
0e070692: blx       r3
0e070694: cmp       r0, #3
0e070696: bne.w     #0xe07056c    ; -> 0xe07056c

; loc_0e07069a
0e07069a: pop       {r4, r5, r6, pc}

; loc_0e07069c
0e07069c: cmp       r3, #0
0e07069e: beq       #0xe07069a    ; -> 0xe07069a
0e0706a0: ldr.w     r3, [r3, #0xf]
0e0706a4: cmp       r3, #0
0e0706a6: bne.w     #0xe0705a4    ; -> 0xe0705a4
0e0706aa: b         #0xe07069a    ; -> 0xe07069a

; loc_0e0706ac
0e0706ac: cbz       r2, #0xe0706ce    ; -> 0xe0706ce
0e0706ae: cmp       r3, #0
0e0706b0: beq       #0xe07069a    ; -> 0xe07069a
0e0706b2: ldr.w     r2, [r3, #0xf]
0e0706b6: cmp       r2, #0
0e0706b8: beq       #0xe07069a    ; -> 0xe07069a
0e0706ba: ldr.w     r3, [r3, #7]
0e0706be: blx       r3
0e0706c0: cmp       r0, #5
0e0706c2: beq       #0xe07069a    ; -> 0xe07069a
0e0706c4: ldr       r3, [r4, #4]
0e0706c6: movs      r0, #5
0e0706c8: ldr.w     r3, [r3, #0xf]
0e0706cc: b         #0xe0705a4    ; -> 0xe0705a4

; loc_0e0706ce
0e0706ce: cmp       r3, #0
0e0706d0: beq       #0xe07069a    ; -> 0xe07069a

; loc_0e0706d2
0e0706d2: ldr.w     r3, [r3, #0xf]
0e0706d6: cmp       r3, #0
0e0706d8: bne.w     #0xe070572    ; -> 0xe070572
0e0706dc: b         #0xe07069a    ; -> 0xe07069a
```

## `0xe0708e8` — known_DPI_apply_prefix

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0708e8`–`0xe0709fc`（276 B）；search_limit=`0xe070b80`；指令 91 条 / 252 B
- 调用 6 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`ordinary_full_profile_apply_prefix`、`known_DPI_apply_prefix`

```asm
; ENTRY
0e0708e8: push      {r3, r4, r5, r6, r7, lr}
0e0708ea: bl        #0xe06f1f0    ; -> 0xe06f1f0
0e0708ee: bl        #0xe0804e8    ; -> 0xe0804e8
0e0708f2: movs      r3, #0xe9
0e0708f4: ldr       r0, [pc, #0xec]
0e0708f6: ldr       r4, [pc, #0xf0]
0e0708f8: mov       r1, r0
0e0708fa: ldrb      r2, [r4, #4]
0e0708fc: mla       r3, r3, r2, r4
0e070900: add.w     r5, r3, #0x3f
0e070904: adds      r3, #0x5f

; loc_0e070906
0e070906: ldr       r6, [r5], #4
0e07090a: cmp       r5, r3
0e07090c: str       r6, [r0], #4
0e070910: bne       #0xe070906    ; -> 0xe070906
0e070912: movs      r6, #0xe9
0e070914: ldrb      r3, [r5]
0e070916: strb      r3, [r0]
0e070918: ldrb      r3, [r1, #1]
0e07091a: ldr       r0, [pc, #0xd0]
0e07091c: add.w     r1, r1, r3, lsl #2
0e070920: mla       r3, r6, r2, r4
0e070924: ldrh      r5, [r1, #2]
0e070926: strh.w    r5, [r3, #0x37]
0e07092a: strh      r5, [r0]
0e07092c: ldrh      r2, [r1, #4]
0e07092e: ldr       r5, [pc, #0xc0]
0e070930: strh.w    r2, [r3, #0x39]
0e070934: strh      r2, [r0, #2]
0e070936: bl        #0xe068c18    ; -> ordinary_DPI_apply
0e07093a: ldr       r3, [r5, #4]
0e07093c: ldr.w     r2, [r3, #0x17]
0e070940: cbz       r2, #0xe07094e    ; -> 0xe07094e
0e070942: ldrb      r3, [r4, #4]
0e070944: mla       r3, r6, r3, r4
0e070948: ldrb.w    r0, [r3, #0x56]
0e07094c: blx       r2

; loc_0e07094e
0e07094e: ldr       r3, [r5, #4]
0e070950: ldr.w     r2, [r3, #0x1b]
0e070954: cbz       r2, #0xe070964    ; -> 0xe070964
0e070956: movs      r1, #0xe9
0e070958: ldrb      r3, [r4, #4]
0e07095a: mla       r3, r1, r3, r4
0e07095e: ldrb.w    r0, [r3, #0x5b]
0e070962: blx       r2

; loc_0e070964
0e070964: ldr       r3, [r5, #4]
0e070966: ldr.w     r2, [r3, #0x23]
0e07096a: cbz       r2, #0xe07097a    ; -> 0xe07097a
0e07096c: movs      r1, #0xe9
0e07096e: ldrb      r3, [r4, #4]
0e070970: mla       r3, r1, r3, r4
0e070974: ldrb.w    r0, [r3, #0x58]
0e070978: blx       r2

; loc_0e07097a
0e07097a: ldr       r3, [r5, #4]
0e07097c: ldr.w     r2, [r3, #0x27]
0e070980: cbz       r2, #0xe070990    ; -> 0xe070990
0e070982: movs      r1, #0xe9
0e070984: ldrb      r3, [r4, #4]
0e070986: mla       r3, r1, r3, r4
0e07098a: ldrb.w    r0, [r3, #0x5c]
0e07098e: blx       r2

; loc_0e070990
0e070990: ldr       r3, [r5, #4]
0e070992: ldr.w     r2, [r3, #0x1f]
0e070996: cbz       r2, #0xe0709a6    ; -> 0xe0709a6
0e070998: movs      r1, #0xe9
0e07099a: ldrb      r3, [r4, #4]
0e07099c: mla       r3, r1, r3, r4
0e0709a0: ldrb.w    r0, [r3, #0x57]
0e0709a4: blx       r2

; loc_0e0709a6
0e0709a6: movs      r5, #0
0e0709a8: ldr       r6, [pc, #0x3c]
0e0709aa: ldr       r7, [pc, #0x48]

; loc_0e0709ac
0e0709ac: ldrb.w    r0, [r6, #0x55]
0e0709b0: bl        #0xe06ffa8    ; -> ordinary_rate_enum_lookup
0e0709b4: adds      r5, #1
0e0709b6: cmp       r5, #3
0e0709b8: strb      r0, [r7], #1
0e0709bc: add.w     r6, r6, #0xe9
0e0709c0: bne       #0xe0709ac    ; -> 0xe0709ac
0e0709c2: mov       r0, r5
0e0709c4: bl        #0xe06ff90    ; -> ordinary_rate_delayed_work_wrapper
0e0709c8: movs      r2, #0xe9
0e0709ca: ldrb      r3, [r4, #4]
0e0709cc: ldr       r0, [pc, #0x28]
0e0709ce: mla       r1, r2, r3, r4
0e0709d2: movs      r2, #0x80
0e0709d4: adds      r1, #0x6f
0e0709d6: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e0709da: pop.w     {r3, r4, r5, r6, r7, lr}
0e0709de: movs      r0, #2
0e0709e0: b.w       #0xe07022c    ; -> 0xe07022c
```

## `0xe070b80` — profile_apply_defer

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe070b80`–`0xe070bb8`（56 B）；search_limit=`0xe070c0c`；指令 18 条 / 52 B
- 调用 1 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e070b80: push      {r4, lr}
0e070b82: cbnz      r0, #0xe070b96    ; -> 0xe070b96
0e070b84: movs      r2, #0
0e070b86: movs      r3, #0

; loc_0e070b88
0e070b88: pop.w     {r4, lr}
0e070b8c: ldr       r1, [pc, #0x24]
0e070b8e: sub.w     r0, r1, #0xb0
0e070b92: b.w       #0xe07db68    ; -> ordinary_delayable_work_reschedule

; loc_0e070b96
0e070b96: movw      r3, #0x7a12
0e070b9a: umull     r0, r3, r0, r3
0e070b9e: mov.w     r2, #0x3e8
0e070ba2: movs      r3, #0
0e070ba4: movs      r1, #0
0e070ba6: addw      r0, r0, #0x3e7
0e070baa: bl        #0xe0682a8    ; -> ordinary_unsigned_divide_helper
0e070bae: mov       r2, r0
0e070bb0: mov       r3, r1
0e070bb2: b         #0xe070b88    ; -> 0xe070b88
```

## `0xe070c0c` — ordinary_control_thread_create

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe070c0c`–`0xe070c64`（88 B）；search_limit=`0xe070c70`；指令 25 条 / 68 B
- 调用 3 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e070c0c: push      {r4, lr}
0e070c0e: sub       sp, #0x20
0e070c10: movs      r2, #0
0e070c12: movs      r3, #0
0e070c14: strd      r2, r3, [sp, #0x18]
0e070c18: movs      r3, #0
0e070c1a: movs      r2, #0xa
0e070c1c: ldr       r4, [pc, #0x30]
0e070c1e: strd      r2, r3, [sp, #0xc]
0e070c22: strd      r3, r3, [sp, #4]
0e070c26: str       r3, [sp]
0e070c28: mov.w     r2, #0x400
0e070c2c: mov       r0, r4
0e070c2e: ldr       r3, [pc, #0x24]
0e070c30: ldr       r1, [pc, #0x24]
0e070c32: bl        #0xe07dc50    ; -> 0xe07dc50
0e070c36: ldr       r1, [pc, #0x24]
0e070c38: mov       r0, r4
0e070c3a: bl        #0xe0859ec    ; -> 0xe0859ec
0e070c3e: mov       r0, r4
0e070c40: bl        #0xe07e31c    ; -> 0xe07e31c
0e070c44: ldr       r0, [pc, #0x18]
0e070c46: add       sp, #0x20
0e070c48: pop.w     {r4, lr}
0e070c4c: b.w       #0xe0856b0    ; -> 0xe0856b0
```

## `0xe070c70` — Group-1 ordinary configuration subset only

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe070c70`–`0xe071a28`（3512 B）；search_limit=`0xe071fe8`；指令 1265 条 / 3296 B
- 调用 17 条；返回点 1 个；尾转移 1 条；跳转表 2 个
- 跳转表：
  - `0xe070c80` tbh bound=26 cases=27 table=`0xe070c84`–`0xe070cba`
  - `0xe070cbe` tbh bound=29 cases=30 table=`0xe070cc2`–`0xe070cfe`

```asm
; ENTRY
0e070c70: push.w    {r4, r5, r6, r7, r8, lr}
0e070c74: ldr       r4, [pc, #0x2b0]
0e070c76: ldrb      r3, [r4, #5]
0e070c78: cmp       r3, #0x1a
0e070c7a: bhi       #0xe070cfe    ; -> 0xe070cfe
0e070c7c: cmp       r3, #0x1a
0e070c7e: bhi       #0xe070d0a    ; -> 0xe070d0a
0e070c80: tbh       [pc, r3, lsl #1]

; loc_0e070cba
0e070cba: cmp       r2, #0x1d
0e070cbc: bhi       #0xe070d0a    ; -> 0xe070d0a
0e070cbe: tbh       [pc, r2, lsl #1]

; loc_0e070cfe
0e070cfe: sub.w     r2, r3, #0x80
0e070d02: eor       r3, r3, #0x80
0e070d06: cmp       r3, #0x1d
0e070d08: bls       #0xe070cba    ; -> 0xe070cba

; loc_0e070d0a
0e070d0a: movs      r3, #0xa3
0e070d0c: b         #0xe070d18    ; -> 0xe070d18

; loc_0e070d0e
0e070d0e: ldrb      r3, [r4, #6]
0e070d10: cbz       r3, #0xe070d16    ; -> 0xe070d16
0e070d12: ldrb      r2, [r4, #7]
0e070d14: cbnz      r2, #0xe070d1c    ; -> 0xe070d1c

; loc_0e070d16
0e070d16: movs      r3, #0xa2

; loc_0e070d18
0e070d18: strb      r3, [r4]
0e070d1a: b         #0xe070d76    ; -> 0xe070d76

; loc_0e070d1c
0e070d1c: ldr       r1, [pc, #0x20c]
0e070d1e: ldr       r7, [pc, #0x210]
0e070d20: ldrb      r5, [r1]
0e070d22: cbz       r5, #0xe070d7a    ; -> 0xe070d7a
0e070d24: movs      r1, #0xe9
0e070d26: mov       r8, r7
0e070d28: movs      r6, #0
0e070d2a: ldr       r5, [pc, #0x208]
0e070d2c: subs      r3, #1
0e070d2e: mla       r3, r1, r3, r5
0e070d32: strb.w    r2, [r3, #0x55]

; loc_0e070d36
0e070d36: ldrb.w    r0, [r5, #0x55]
0e070d3a: bl        #0xe06ffa8    ; -> ordinary_rate_enum_lookup
0e070d3e: adds      r6, #1
0e070d40: cmp       r6, #3
0e070d42: strb      r0, [r8], #1
0e070d46: add.w     r5, r5, #0xe9
0e070d4a: bne       #0xe070d36    ; -> 0xe070d36

; loc_0e070d4c
0e070d4c: movs      r1, #0
0e070d4e: movs      r0, #8
0e070d50: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e070d54: movs      r0, #5
0e070d56: bl        #0xe06ff90    ; -> ordinary_rate_delayed_work_wrapper
0e070d5a: movs      r3, #2
0e070d5c: strb      r3, [r4, #3]

; loc_0e070d5e
0e070d5e: movs      r2, #1
0e070d60: movs      r1, #0
0e070d62: ldr       r3, [pc, #0x1d4]
0e070d64: strb      r2, [r3, #9]
0e070d66: str       r1, [r3]
0e070d68: strh      r1, [r3, #4]
0e070d6a: strb      r2, [r3, #7]
0e070d6c: ldrb      r2, [r4, #6]
0e070d6e: add       r7, r2
0e070d70: ldrb      r2, [r7, #-0x1]
0e070d74: strb      r2, [r3, #6]

; loc_0e070d76
0e070d76: pop.w     {r4, r5, r6, r7, r8, pc}

; loc_0e070d7a
0e070d7a: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e070d7e: cmp       r0, #1
0e070d80: bne       #0xe070d5e    ; -> 0xe070d5e
0e070d82: movs      r2, #0xe9
0e070d84: mov       r8, r7
0e070d86: ldrb      r3, [r4, #6]
0e070d88: ldr       r6, [pc, #0x1a8]
0e070d8a: subs      r3, #1
0e070d8c: mla       r3, r2, r3, r6
0e070d90: ldrb      r2, [r4, #7]
0e070d92: strb.w    r2, [r3, #0x55]

; loc_0e070d96
0e070d96: ldrb.w    r0, [r6, #0x55]
0e070d9a: bl        #0xe06ffa8    ; -> ordinary_rate_enum_lookup
0e070d9e: adds      r5, #1
0e070da0: cmp       r5, #3
0e070da2: strb      r0, [r8], #1
0e070da6: add.w     r6, r6, #0xe9
0e070daa: bne       #0xe070d96    ; -> 0xe070d96
0e070dac: b         #0xe070d4c    ; -> 0xe070d4c

; loc_0e070dae
0e070dae: ldrb      r3, [r4, #6]
0e070db0: cmp       r3, #0
0e070db2: beq       #0xe070d16    ; -> 0xe070d16
0e070db4: movs      r1, #0xe9
0e070db6: ldr       r2, [pc, #0x17c]
0e070db8: subs      r3, #1
0e070dba: mla       r3, r1, r3, r2
0e070dbe: ldrb.w    r3, [r3, #0x55]

; loc_0e070dc2
0e070dc2: strb      r3, [r4, #7]
0e070dc4: b.w       #0xe071828    ; -> 0xe071828

; loc_0e070dc8
0e070dc8: ldrb      r1, [r4, #6]
0e070dca: cmp       r1, #0
0e070dcc: beq       #0xe070d16    ; -> 0xe070d16
0e070dce: movs      r5, #0xe9
0e070dd0: ldrb      r7, [r4, #7]
0e070dd2: movs      r0, #0
0e070dd4: cmp       r7, #5
0e070dd6: mov       r2, r7
0e070dd8: it        hs
0e070dda: movs      r2, #5
0e070ddc: subs      r1, #1
0e070dde: muls      r5, r1, r5
0e070de0: ldr       r4, [pc, #0x150]
0e070de2: adds      r3, r4, r5
0e070de4: strb.w    r2, [r3, #0x3f]
0e070de8: ldr       r3, [pc, #0x13c]

; loc_0e070dea
0e070dea: uxtb      r2, r0
0e070dec: cmp       r7, r2
0e070dee: add.w     r3, r3, #4
0e070df2: bhi       #0xe070e6a    ; -> 0xe070e6a
0e070df4: ldrb      r3, [r4, #4]
0e070df6: cmp       r1, r3
0e070df8: bne       #0xe070d76    ; -> 0xe070d76
0e070dfa: movs      r2, #0xe9
0e070dfc: ldr       r0, [pc, #0x13c]
0e070dfe: mla       r2, r2, r3, r4
0e070e02: mov       r1, r0
0e070e04: add.w     r5, r2, #0x3f
0e070e08: adds      r2, #0x5f

; loc_0e070e0a
0e070e0a: ldr       r6, [r5], #4
0e070e0e: cmp       r5, r2
0e070e10: str       r6, [r0], #4
0e070e14: bne       #0xe070e0a    ; -> 0xe070e0a
0e070e16: movs      r6, #0xe9
0e070e18: ldrb      r2, [r5]
0e070e1a: movs      r5, #0
0e070e1c: strb      r2, [r0]
0e070e1e: ldrb      r2, [r1, #1]
0e070e20: mla       r3, r6, r3, r4
0e070e24: add.w     r2, r1, r2, lsl #2
0e070e28: ldrh      r0, [r2, #2]
0e070e2a: ldr       r1, [pc, #0x114]
0e070e2c: strh.w    r0, [r3, #0x37]
0e070e30: strh      r0, [r1]
0e070e32: ldrh      r2, [r2, #4]
0e070e34: strb.w    r5, [r3, #0x5e]
0e070e38: strh.w    r2, [r3, #0x39]
0e070e3c: strh      r2, [r1, #2]
0e070e3e: bl        #0xe068c18    ; -> ordinary_DPI_apply
0e070e42: ldrb      r3, [r4, #4]
0e070e44: mla       r3, r6, r3, r4
0e070e48: ldrb.w    r2, [r3, #0x5e]
0e070e4c: cbz       r2, #0xe070e52    ; -> 0xe070e52
0e070e4e: strb.w    r5, [r3, #0x5e]

; loc_0e070e52
0e070e52: movs      r1, #0
0e070e54: movs      r0, #8
0e070e56: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e070e5a: movs      r2, #1
0e070e5c: ldr       r3, [pc, #0xe4]

; loc_0e070e5e
0e070e5e: movs      r1, #0
0e070e60: strb      r2, [r3, #9]
0e070e62: str       r1, [r3]
0e070e64: strh      r1, [r3, #4]
0e070e66: strb      r2, [r3, #7]
0e070e68: b         #0xe070d76    ; -> 0xe070d76

; loc_0e070e6a
0e070e6a: ldrb.w    ip, [r3, #4]
0e070e6e: add.w     r2, r0, #0xe
0e070e72: ldrb      r6, [r3, #5]
0e070e74: add.w     r2, r5, r2, lsl #2
0e070e78: orr.w     r6, r6, ip, lsl #8
0e070e7c: add       r2, r4
0e070e7e: ldrb.w    ip, [r3, #6]
0e070e82: strh.w    r6, [r2, #9]
0e070e86: ldrb      r6, [r3, #7]
0e070e88: adds      r0, #1
0e070e8a: orr.w     r6, r6, ip, lsl #8
0e070e8e: strh.w    r6, [r2, #0xb]
0e070e92: b         #0xe070dea    ; -> 0xe070dea

; loc_0e070e94
0e070e94: ldrb      r3, [r4, #6]
0e070e96: cmp       r3, #0
0e070e98: beq.w     #0xe070d16    ; -> 0xe070d16
0e070e9c: movs      r0, #0xe9
0e070e9e: movs      r6, #0
0e070ea0: ldr       r1, [pc, #0x90]
0e070ea2: subs      r3, #1
0e070ea4: mla       r3, r0, r3, r1
0e070ea8: ldr       r5, [pc, #0x9c]
0e070eaa: ldrb.w    r3, [r3, #0x3f]
0e070eae: adds      r7, r5, #1
0e070eb0: strb      r3, [r4, #7]
0e070eb2: add.w     ip, r5, #2
0e070eb6: add.w     lr, r5, #3

; loc_0e070eba
0e070eba: ldrb      r3, [r4, #7]
0e070ebc: uxtb      r2, r6
0e070ebe: cmp       r3, r2
0e070ec0: bhi       #0xe070eca    ; -> 0xe070eca
0e070ec2: lsls      r3, r3, #2
0e070ec4: adds      r3, #2

; loc_0e070ec6
0e070ec6: strb      r3, [r4, #3]
0e070ec8: b         #0xe070d76    ; -> 0xe070d76

; loc_0e070eca
0e070eca: ldrb      r3, [r4, #6]
0e070ecc: add.w     r8, r2, #0xe
0e070ed0: subs      r3, #1
0e070ed2: muls      r3, r0, r3
0e070ed4: add.w     r3, r3, r8, lsl #2
0e070ed8: add       r3, r1
0e070eda: ldrh.w    r3, [r3, #9]
0e070ede: adds      r6, #1
0e070ee0: lsrs      r3, r3, #8
0e070ee2: strb.w    r3, [r5, r2, lsl #2]
0e070ee6: ldrb      r3, [r4, #6]
0e070ee8: subs      r3, #1
0e070eea: muls      r3, r0, r3
0e070eec: add.w     r3, r3, r8, lsl #2
0e070ef0: add       r3, r1
0e070ef2: ldrh.w    r3, [r3, #9]
0e070ef6: strb.w    r3, [r7, r2, lsl #2]
0e070efa: ldrb      r3, [r4, #6]
0e070efc: subs      r3, #1
0e070efe: muls      r3, r0, r3
0e070f00: add.w     r3, r3, r8, lsl #2
0e070f04: add       r3, r1
0e070f06: ldrh.w    r3, [r3, #0xb]
0e070f0a: lsrs      r3, r3, #8
0e070f0c: strb.w    r3, [ip, r2, lsl #2]
0e070f10: ldrb      r3, [r4, #6]
0e070f12: subs      r3, #1
0e070f14: muls      r3, r0, r3
0e070f16: add.w     r3, r3, r8, lsl #2
0e070f1a: add       r3, r1
0e070f1c: ldrh.w    r3, [r3, #0xb]
0e070f20: strb.w    r3, [lr, r2, lsl #2]
0e070f24: b         #0xe070eba    ; -> 0xe070eba

; loc_0e070f4c
0e070f4c: ldrb      r1, [r4, #6]
0e070f4e: cmp       r1, #0
0e070f50: beq.w     #0xe070d16    ; -> 0xe070d16
0e070f54: ldrb      r2, [r4, #7]
0e070f56: movs      r3, #0xe9
0e070f58: cmp       r2, #5
0e070f5a: it        hs
0e070f5c: movs      r2, #5
0e070f5e: ldr       r5, [pc, #0x294]
0e070f60: subs      r1, #1
0e070f62: mla       r3, r3, r1, r5
0e070f66: subs      r2, #1
0e070f68: strb.w    r2, [r3, #0x40]
0e070f6c: ldrb      r2, [r5, #4]
0e070f6e: cmp       r1, r2
0e070f70: bne       #0xe070fc4    ; -> 0xe070fc4
0e070f72: ldr       r0, [pc, #0x284]
0e070f74: add.w     r4, r3, #0x3f
0e070f78: mov       r1, r0
0e070f7a: adds      r3, #0x5f

; loc_0e070f7c
0e070f7c: ldr       r6, [r4], #4
0e070f80: cmp       r4, r3
0e070f82: str       r6, [r0], #4
0e070f86: bne       #0xe070f7c    ; -> 0xe070f7c
0e070f88: movs      r6, #0xe9
0e070f8a: ldrb      r3, [r4]
0e070f8c: movs      r4, #0
0e070f8e: strb      r3, [r0]
0e070f90: ldrb      r3, [r1, #1]
0e070f92: add.w     r1, r1, r3, lsl #2
0e070f96: mla       r3, r6, r2, r5
0e070f9a: ldrh      r0, [r1, #2]
0e070f9c: ldr       r2, [pc, #0x25c]
0e070f9e: strh.w    r0, [r3, #0x37]
0e070fa2: strh      r0, [r2]
0e070fa4: ldrh      r1, [r1, #4]
0e070fa6: strb.w    r4, [r3, #0x5e]
0e070faa: strh.w    r1, [r3, #0x39]
0e070fae: strh      r1, [r2, #2]
0e070fb0: bl        #0xe068c18    ; -> ordinary_DPI_apply
0e070fb4: ldrb      r3, [r5, #4]
0e070fb6: mla       r5, r6, r3, r5
0e070fba: ldrb.w    r3, [r5, #0x5e]
0e070fbe: cbz       r3, #0xe070fc4    ; -> 0xe070fc4
0e070fc0: strb.w    r4, [r5, #0x5e]

; loc_0e070fc4
0e070fc4: movs      r1, #0
0e070fc6: movs      r0, #8
0e070fc8: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e070fcc: movs      r2, #1
0e070fce: ldr       r3, [pc, #0x230]
0e070fd0: strb      r2, [r3]
0e070fd2: ldr       r3, [pc, #0x230]
0e070fd4: b         #0xe070e5e    ; -> 0xe070e5e

; loc_0e070fd6
0e070fd6: ldrb      r3, [r4, #6]
0e070fd8: cmp       r3, #0
0e070fda: beq.w     #0xe070d76    ; -> 0xe070d76
0e070fde: movs      r1, #0xe9
0e070fe0: ldr       r2, [pc, #0x210]
0e070fe2: subs      r3, #1
0e070fe4: mla       r3, r1, r3, r2
0e070fe8: ldrb.w    r3, [r3, #0x40]
0e070fec: adds      r3, #1
0e070fee: b         #0xe070dc2    ; -> 0xe070dc2

; loc_0e070ff0
0e070ff0: ldrb      r3, [r4, #6]
0e070ff2: cmp       r3, #0
0e070ff4: beq.w     #0xe070d16    ; -> 0xe070d16
0e070ff8: movs      r2, #0xe9
0e070ffa: ldrb      r1, [r4, #7]
0e070ffc: ldr       r0, [pc, #0x1f4]
0e070ffe: subs      r1, #0
0e071000: it        ne
0e071002: movs      r1, #1
0e071004: subs      r3, #1
0e071006: mla       r2, r2, r3, r0
0e07100a: strb.w    r1, [r2, #0x57]
0e07100e: ldrb      r1, [r0, #4]
0e071010: cmp       r3, r1
0e071012: bne       #0xe071026    ; -> 0xe071026
0e071014: ldr       r3, [pc, #0x1f0]
0e071016: ldr       r3, [r3, #4]
0e071018: cbz       r3, #0xe071026    ; -> 0xe071026
0e07101a: ldr.w     r3, [r3, #0x1f]
0e07101e: cbz       r3, #0xe071026    ; -> 0xe071026
0e071020: ldrb.w    r0, [r2, #0x57]
0e071024: blx       r3

; loc_0e071026
0e071026: pop.w     {r4, r5, r6, r7, r8, lr}
0e07102a: movs      r1, #0
0e07102c: movs      r0, #8
0e07102e: b.w       #0xe0737f4    ; -> known_save_common_software_selector_prefix

; loc_0e071032
0e071032: ldrb      r3, [r4, #6]
0e071034: cmp       r3, #0
0e071036: beq.w     #0xe070d16    ; -> 0xe070d16
0e07103a: movs      r1, #0xe9
0e07103c: ldr       r2, [pc, #0x1b4]
0e07103e: subs      r3, #1
0e071040: mla       r3, r1, r3, r2
0e071044: ldrb.w    r3, [r3, #0x57]
0e071048: b         #0xe070dc2    ; -> 0xe070dc2

; loc_0e07104a
0e07104a: ldrb      r3, [r4, #6]
0e07104c: cmp       r3, #0
0e07104e: beq.w     #0xe070d16    ; -> 0xe070d16
0e071052: ldr       r2, [pc, #0x1b4]
0e071054: ldrb      r1, [r2]
0e071056: cmp       r1, #1
0e071058: bne       #0xe0710a0    ; -> 0xe0710a0
0e07105a: ldrb      r1, [r4, #7]
0e07105c: cmp       r1, #2
0e07105e: bne       #0xe071098    ; -> 0xe071098

; loc_0e071060
0e071060: movs      r6, #0xe9
0e071062: ldr       r0, [pc, #0x190]
0e071064: subs      r5, r3, #1
0e071066: mla       r0, r6, r5, r0
0e07106a: strb.w    r1, [r0, #0x5b]
0e07106e: ldr       r1, [pc, #0x184]
0e071070: subs      r3, #1
0e071072: ldrb      r0, [r1, #4]
0e071074: cmp       r3, r0
0e071076: bne       #0xe07108e    ; -> 0xe07108e
0e071078: ldr       r2, [r2, #4]
0e07107a: cbz       r2, #0xe07108e    ; -> 0xe07108e
0e07107c: ldr.w     r2, [r2, #0x1b]
0e071080: cbz       r2, #0xe07108e    ; -> 0xe07108e
0e071082: movs      r0, #0xe9
0e071084: mla       r1, r0, r3, r1
0e071088: ldrb.w    r0, [r1, #0x5b]
0e07108c: blx       r2

; loc_0e07108e
0e07108e: movs      r1, #0
0e071090: movs      r0, #8
0e071092: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e071096: b         #0xe071828    ; -> 0xe071828

; loc_0e071098
0e071098: cmp       r1, #1
0e07109a: bne.w     #0xe070d16    ; -> 0xe070d16
0e07109e: b         #0xe071060    ; -> 0xe071060

; loc_0e0710a0
0e0710a0: cmp       r1, #2
0e0710a2: bne       #0xe071106    ; -> 0xe071106
0e0710a4: ldrb      r0, [r4, #7]
0e0710a6: and       r1, r0, #0x7f
0e0710aa: subs      r5, r1, #1
0e0710ac: cmp       r5, #1
0e0710ae: bls       #0xe0710b6    ; -> 0xe0710b6
0e0710b0: cmp       r1, #7
0e0710b2: bne.w     #0xe070d16    ; -> 0xe070d16

; loc_0e0710b6
0e0710b6: movs      r1, #0xe9
0e0710b8: ldr       r5, [pc, #0x138]
0e0710ba: subs      r3, #1
0e0710bc: mla       r1, r1, r3, r5
0e0710c0: strb.w    r0, [r1, #0x5b]
0e0710c4: ldrb      r1, [r5, #4]
0e0710c6: cmp       r3, r1
0e0710c8: bne       #0xe0710d6    ; -> 0xe0710d6
0e0710ca: ldr       r3, [r2, #4]
0e0710cc: cbz       r3, #0xe0710d6    ; -> 0xe0710d6
0e0710ce: ldr.w     r3, [r3, #0x1b]
0e0710d2: cbz       r3, #0xe0710d6    ; -> 0xe0710d6
0e0710d4: blx       r3

; loc_0e0710d6
0e0710d6: movs      r1, #0
0e0710d8: movs      r2, #1
0e0710da: movs      r0, #0xe9
0e0710dc: ldr       r3, [pc, #0x12c]
0e0710de: strb      r2, [r3, #9]
0e0710e0: str       r1, [r3]
0e0710e2: strh      r1, [r3, #4]
0e0710e4: ldrb      r1, [r4, #6]
0e0710e6: strb      r2, [r3, #7]
0e0710e8: subs      r1, #1
0e0710ea: mla       r5, r0, r1, r5
0e0710ee: ldrb.w    r1, [r5, #0x5b]
0e0710f2: cmp       r1, #2
0e0710f4: bne       #0xe0710fc    ; -> 0xe0710fc
0e0710f6: movs      r2, #3
0e0710f8: strb      r2, [r3, #6]
0e0710fa: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0710fc
0e0710fc: cmp       r1, #1
0e0710fe: it        eq
0e071100: movs      r2, #2
0e071102: strb      r2, [r3, #6]
0e071104: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071106
0e071106: cmp       r1, #4
0e071108: bne       #0xe07108e    ; -> 0xe07108e
0e07110a: ldrb      r0, [r4, #7]
0e07110c: and       r1, r0, #0xf0
0e071110: cmp       r1, #0x80
0e071112: beq       #0xe07111a    ; -> 0xe07111a
0e071114: cmp       r0, #0x1f
0e071116: bhi.w     #0xe070d16    ; -> 0xe070d16

; loc_0e07111a
0e07111a: movs      r1, #0xe9
0e07111c: ldr       r5, [pc, #0xd4]
0e07111e: subs      r3, #1
0e071120: mla       r1, r1, r3, r5
0e071124: strb.w    r0, [r1, #0x5b]
0e071128: ldrb      r1, [r5, #4]
0e07112a: cmp       r3, r1
0e07112c: bne       #0xe07113a    ; -> 0xe07113a
0e07112e: ldr       r3, [r2, #4]
0e071130: cbz       r3, #0xe07113a    ; -> 0xe07113a
0e071132: ldr.w     r3, [r3, #0x1b]
0e071136: cbz       r3, #0xe07113a    ; -> 0xe07113a
0e071138: blx       r3

; loc_0e07113a
0e07113a: movs      r2, #0
0e07113c: movs      r1, #1
0e07113e: movs      r0, #0xe9
0e071140: ldr       r3, [pc, #0xc8]
0e071142: strb      r1, [r3, #9]
0e071144: str       r2, [r3]
0e071146: strh      r2, [r3, #4]
0e071148: ldrb      r2, [r4, #6]
0e07114a: strb      r1, [r3, #7]
0e07114c: subs      r2, #1
0e07114e: mla       r5, r0, r2, r5
0e071152: ldrb.w    r2, [r5, #0x5b]
0e071156: cmp       r2, #0x17
0e071158: bne       #0xe071160    ; -> 0xe071160
0e07115a: movs      r2, #3
0e07115c: strb      r2, [r3, #6]
0e07115e: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071160
0e071160: cmp       r2, #0x15
0e071162: bne       #0xe07116a    ; -> 0xe07116a
0e071164: movs      r2, #5
0e071166: strb      r2, [r3, #6]
0e071168: b         #0xe07108e    ; -> 0xe07108e

; loc_0e07116a
0e07116a: cmp       r2, #0x13
0e07116c: bne       #0xe071174    ; -> 0xe071174
0e07116e: movs      r2, #4
0e071170: strb      r2, [r3, #6]
0e071172: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071174
0e071174: cmp       r2, #1
0e071176: bne       #0xe07117e    ; -> 0xe07117e
0e071178: movs      r2, #2
0e07117a: strb      r2, [r3, #6]
0e07117c: b         #0xe07108e    ; -> 0xe07108e

; loc_0e07117e
0e07117e: cmp       r2, #0x87
0e071180: bne       #0xe07108e    ; -> 0xe07108e
0e071182: strb      r1, [r3, #6]
0e071184: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071186
0e071186: ldrb      r3, [r4, #6]
0e071188: cmp       r3, #0
0e07118a: beq.w     #0xe070d16    ; -> 0xe070d16
0e07118e: movs      r1, #0xe9
0e071190: ldr       r2, [pc, #0x60]
0e071192: subs      r3, #1
0e071194: mla       r3, r1, r3, r2
0e071198: ldrb.w    r3, [r3, #0x5b]
0e07119c: b         #0xe070dc2    ; -> 0xe070dc2

; loc_0e07119e
0e07119e: ldrb      r3, [r4, #6]
0e0711a0: cmp       r3, #0
0e0711a2: beq.w     #0xe070d16    ; -> 0xe070d16
0e0711a6: movs      r2, #0xe9
0e0711a8: ldrb      r0, [r4, #7]
0e0711aa: ldr       r1, [pc, #0x48]
0e0711ac: subs      r0, #0
0e0711ae: it        ne
0e0711b0: movs      r0, #1
0e0711b2: subs      r3, #1
0e0711b4: mla       r2, r2, r3, r1
0e0711b8: strb.w    r0, [r2, #0x56]
0e0711bc: ldrb      r2, [r1, #4]
0e0711be: cmp       r3, r2
0e0711c0: bne.w     #0xe07108e    ; -> 0xe07108e
0e0711c4: ldr       r3, [pc, #0x40]
0e0711c6: ldr       r3, [r3, #4]
0e0711c8: cmp       r3, #0
0e0711ca: beq.w     #0xe07108e    ; -> 0xe07108e
0e0711ce: ldr.w     r3, [r3, #0x17]
0e0711d2: cmp       r3, #0
0e0711d4: beq.w     #0xe07108e    ; -> 0xe07108e
0e0711d8: blx       r3
0e0711da: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0711dc
0e0711dc: ldrb      r3, [r4, #6]
0e0711de: cmp       r3, #0
0e0711e0: beq.w     #0xe070d16    ; -> 0xe070d16
0e0711e4: movs      r1, #0xe9
0e0711e6: ldr       r2, [pc, #0xc]
0e0711e8: subs      r3, #1
0e0711ea: mla       r3, r1, r3, r2
0e0711ee: ldrb.w    r3, [r3, #0x56]
0e0711f2: b         #0xe070dc2    ; -> 0xe070dc2

; loc_0e071210
0e071210: ldrb      r3, [r4, #6]
0e071212: cmp       r3, #0
0e071214: beq.w     #0xe070d16    ; -> 0xe070d16
0e071218: movs      r2, #0xe9
0e07121a: ldrb      r0, [r4, #7]
0e07121c: ldr       r1, [pc, #0x290]
0e07121e: subs      r0, #0
0e071220: it        ne
0e071222: movs      r0, #1
0e071224: subs      r3, #1
0e071226: mla       r2, r2, r3, r1
0e07122a: strb.w    r0, [r2, #0x58]
0e07122e: ldrb      r2, [r1, #4]
0e071230: cmp       r3, r2
0e071232: bne.w     #0xe07108e    ; -> 0xe07108e
0e071236: ldr       r3, [pc, #0x27c]
0e071238: ldr       r3, [r3, #4]
0e07123a: cmp       r3, #0
0e07123c: beq.w     #0xe07108e    ; -> 0xe07108e
0e071240: ldr.w     r3, [r3, #0x23]
0e071244: cmp       r3, #0
0e071246: beq.w     #0xe07108e    ; -> 0xe07108e
0e07124a: blx       r3
0e07124c: b         #0xe07108e    ; -> 0xe07108e

; loc_0e07124e
0e07124e: ldrb      r3, [r4, #6]
0e071250: cmp       r3, #0
0e071252: beq.w     #0xe070d16    ; -> 0xe070d16
0e071256: movs      r1, #0xe9
0e071258: ldr       r2, [pc, #0x254]
0e07125a: subs      r3, #1
0e07125c: mla       r3, r1, r3, r2
0e071260: ldrb.w    r3, [r3, #0x58]
0e071264: b         #0xe070dc2    ; -> 0xe070dc2

; loc_0e071266
0e071266: ldrb      r2, [r4, #6]
0e071268: cmp       r2, #0
0e07126a: beq.w     #0xe070d16    ; -> 0xe070d16
0e07126e: movs      r3, #0xe9
0e071270: ldrb      r0, [r4, #7]
0e071272: ldr       r5, [pc, #0x23c]
0e071274: subs      r1, r0, #0
0e071276: it        ne
0e071278: movs      r1, #1
0e07127a: subs      r2, #1
0e07127c: mla       r3, r3, r2, r5
0e071280: strb.w    r1, [r3, #0x59]
0e071284: movs      r1, #1
0e071286: ldrb.w    r6, [r3, #0x5d]
0e07128a: ldr       r3, [pc, #0x22c]
0e07128c: strb      r1, [r3, #9]
0e07128e: cbz       r6, #0xe0712f2    ; -> 0xe0712f2
0e071290: movs      r6, #0
0e071292: str       r6, [r3]
0e071294: strh      r6, [r3, #4]
0e071296: strb      r1, [r3, #7]
0e071298: movs      r1, #3
0e07129a: strb      r1, [r3, #6]
0e07129c: cbnz      r0, #0xe0712fe    ; -> 0xe0712fe

; loc_0e07129e
0e07129e: movs      r3, #0xe9
0e0712a0: mla       r3, r3, r2, r5
0e0712a4: ldrb.w    r1, [r3, #0x55]
0e0712a8: ldrb      r0, [r5, #4]
0e0712aa: cmp       r1, #0x1f
0e0712ac: bhi.w     #0xe071420    ; -> 0xe071420
0e0712b0: cmp       r2, r0
0e0712b2: bne.w     #0xe07108e    ; -> 0xe07108e
0e0712b6: ldr       r5, [pc, #0x1fc]
0e0712b8: ldrb      r0, [r5]
0e0712ba: cmp       r0, #4
0e0712bc: bne.w     #0xe0713e6    ; -> 0xe0713e6
0e0712c0: ldrb.w    r3, [r3, #0x5d]
0e0712c4: ldr       r2, [r5, #4]
0e0712c6: cmp       r3, #0
0e0712c8: beq.w     #0xe0713d0    ; -> 0xe0713d0
0e0712cc: cmp       r2, #0
0e0712ce: beq.w     #0xe07108e    ; -> 0xe07108e
0e0712d2: ldr.w     r3, [r2, #0xf]
0e0712d6: cmp       r3, #0
0e0712d8: beq.w     #0xe07108e    ; -> 0xe07108e
0e0712dc: ldr.w     r3, [r2, #7]
0e0712e0: blx       r3
0e0712e2: cmp       r0, #4
0e0712e4: beq       #0xe0713bc    ; -> 0xe0713bc

; loc_0e0712e6
0e0712e6: ldr       r3, [r5, #4]
0e0712e8: movs      r0, #4
0e0712ea: ldr.w     r3, [r3, #0xf]
0e0712ee: blx       r3
0e0712f0: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0712f2
0e0712f2: cbz       r0, #0xe071342    ; -> 0xe071342
0e0712f4: str       r6, [r3]
0e0712f6: strh      r6, [r3, #4]
0e0712f8: strb      r1, [r3, #7]
0e0712fa: movs      r1, #2
0e0712fc: strb      r1, [r3, #6]

; loc_0e0712fe
0e0712fe: ldrb      r3, [r5, #4]
0e071300: cmp       r2, r3
0e071302: bne.w     #0xe07108e    ; -> 0xe07108e
0e071306: ldr       r6, [pc, #0x1ac]
0e071308: ldrb      r0, [r6]
0e07130a: cmp       r0, #4
0e07130c: bne       #0xe071374    ; -> 0xe071374
0e07130e: movs      r1, #0xe9
0e071310: mla       r2, r1, r2, r5
0e071314: ldrb.w    r2, [r2, #0x5d]
0e071318: ldr       r3, [r6, #4]
0e07131a: cbz       r2, #0xe071360    ; -> 0xe071360
0e07131c: cmp       r3, #0
0e07131e: beq.w     #0xe07108e    ; -> 0xe07108e
0e071322: ldr.w     r2, [r3, #0xf]
0e071326: cmp       r2, #0
0e071328: beq.w     #0xe07108e    ; -> 0xe07108e
0e07132c: ldr.w     r3, [r3, #7]
0e071330: blx       r3
0e071332: cmp       r0, #4
0e071334: beq       #0xe07134c    ; -> 0xe07134c

; loc_0e071336
0e071336: ldr       r3, [r6, #4]
0e071338: movs      r0, #4
0e07133a: ldr.w     r3, [r3, #0xf]
0e07133e: blx       r3
0e071340: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071342
0e071342: str       r0, [r3]
0e071344: strh      r0, [r3, #4]
0e071346: strb      r1, [r3, #7]
0e071348: strb      r1, [r3, #6]
0e07134a: b         #0xe07129e    ; -> 0xe07129e

; loc_0e07134c
0e07134c: ldr       r3, [r6, #4]
0e07134e: ldr.w     r3, [r3, #0xb]
0e071352: cmp       r3, #0
0e071354: beq.w     #0xe07108e    ; -> 0xe07108e
0e071358: blx       r3
0e07135a: cmp       r0, #3
0e07135c: bne       #0xe071336    ; -> 0xe071336
0e07135e: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071360
0e071360: cmp       r3, #0
0e071362: beq.w     #0xe07108e    ; -> 0xe07108e
0e071366: ldr.w     r3, [r3, #0xf]
0e07136a: cmp       r3, #0
0e07136c: beq.w     #0xe07108e    ; -> 0xe07108e
0e071370: blx       r3
0e071372: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071374
0e071374: cmp       r0, #2
0e071376: bne.w     #0xe07108e    ; -> 0xe07108e
0e07137a: ldr       r1, [r6, #4]
0e07137c: cmp       r1, #0
0e07137e: beq.w     #0xe07108e    ; -> 0xe07108e
0e071382: movs      r0, #0xe9
0e071384: mla       r2, r0, r2, r5
0e071388: ldrb.w    r2, [r2, #0x5d]
0e07138c: ldr.w     r3, [r1, #0xf]
0e071390: cbz       r2, #0xe0713b0    ; -> 0xe0713b0
0e071392: cmp       r3, #0
0e071394: beq.w     #0xe07108e    ; -> 0xe07108e
0e071398: ldr.w     r3, [r1, #7]
0e07139c: blx       r3
0e07139e: cmp       r0, #5
0e0713a0: beq.w     #0xe07108e    ; -> 0xe07108e
0e0713a4: ldr       r3, [r6, #4]
0e0713a6: movs      r0, #5
0e0713a8: ldr.w     r3, [r3, #0xf]
0e0713ac: blx       r3
0e0713ae: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0713b0
0e0713b0: cmp       r3, #0
0e0713b2: beq.w     #0xe07108e    ; -> 0xe07108e
0e0713b6: movs      r0, #4
0e0713b8: blx       r3
0e0713ba: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0713bc
0e0713bc: ldr       r3, [r5, #4]
0e0713be: ldr.w     r3, [r3, #0xb]
0e0713c2: cmp       r3, #0
0e0713c4: beq.w     #0xe07108e    ; -> 0xe07108e
0e0713c8: blx       r3
0e0713ca: cmp       r0, #3
0e0713cc: bne       #0xe0712e6    ; -> 0xe0712e6
0e0713ce: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0713d0
0e0713d0: cmp       r2, #0
0e0713d2: beq.w     #0xe07108e    ; -> 0xe07108e
0e0713d6: ldr.w     r3, [r2, #0xf]
0e0713da: cmp       r3, #0
0e0713dc: beq.w     #0xe07108e    ; -> 0xe07108e
0e0713e0: movs      r0, #2
0e0713e2: blx       r3
0e0713e4: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0713e6
0e0713e6: cmp       r0, #2
0e0713e8: bne.w     #0xe07108e    ; -> 0xe07108e
0e0713ec: ldr       r2, [r5, #4]
0e0713ee: cmp       r2, #0
0e0713f0: beq.w     #0xe07108e    ; -> 0xe07108e
0e0713f4: ldr.w     r1, [r2, #0xf]
0e0713f8: cmp       r1, #0
0e0713fa: beq.w     #0xe07108e    ; -> 0xe07108e
0e0713fe: ldrb.w    r3, [r3, #0x5d]
0e071402: cbz       r3, #0xe07141c    ; -> 0xe07141c
0e071404: ldr.w     r3, [r2, #7]
0e071408: blx       r3
0e07140a: cmp       r0, #5
0e07140c: beq.w     #0xe07108e    ; -> 0xe07108e
0e071410: ldr       r3, [r5, #4]
0e071412: movs      r0, #5
0e071414: ldr.w     r3, [r3, #0xf]
0e071418: blx       r3
0e07141a: b         #0xe07108e    ; -> 0xe07108e

; loc_0e07141c
0e07141c: blx       r1
0e07141e: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071420
0e071420: cmp       r2, r0
0e071422: bne.w     #0xe07108e    ; -> 0xe07108e
0e071426: ldr       r5, [pc, #0x8c]
0e071428: ldrb      r2, [r5]
0e07142a: cmp       r2, #2
0e07142c: bne       #0xe07146a    ; -> 0xe07146a
0e07142e: ldr       r1, [r5, #4]
0e071430: cmp       r1, #0
0e071432: beq.w     #0xe07108e    ; -> 0xe07108e
0e071436: ldrb.w    r3, [r3, #0x5d]
0e07143a: ldr.w     r2, [r1, #0xf]
0e07143e: cbz       r3, #0xe07145e    ; -> 0xe07145e
0e071440: cmp       r2, #0
0e071442: beq.w     #0xe07108e    ; -> 0xe07108e
0e071446: ldr.w     r3, [r1, #7]
0e07144a: blx       r3
0e07144c: cmp       r0, #5
0e07144e: beq.w     #0xe07108e    ; -> 0xe07108e
0e071452: ldr       r3, [r5, #4]
0e071454: movs      r0, #5
0e071456: ldr.w     r3, [r3, #0xf]
0e07145a: blx       r3
0e07145c: b         #0xe07108e    ; -> 0xe07108e

; loc_0e07145e
0e07145e: cmp       r2, #0
0e071460: beq.w     #0xe07108e    ; -> 0xe07108e
0e071464: movs      r0, #4
0e071466: blx       r2
0e071468: b         #0xe07108e    ; -> 0xe07108e

; loc_0e07146a
0e07146a: cmp       r1, #0x20
0e07146c: beq       #0xe0714bc    ; -> 0xe0714bc
0e07146e: cmp       r1, #0x40
0e071470: beq       #0xe07152c    ; -> 0xe07152c
0e071472: cmp       r1, #0x80
0e071474: bne.w     #0xe07108e    ; -> 0xe07108e
0e071478: cmp       r2, #4
0e07147a: bne.w     #0xe07108e    ; -> 0xe07108e
0e07147e: ldrb.w    r3, [r3, #0x5d]
0e071482: ldr       r2, [r5, #4]
0e071484: cmp       r3, #0
0e071486: beq.w     #0xe0715b2    ; -> 0xe0715b2
0e07148a: cmp       r2, #0
0e07148c: beq.w     #0xe07108e    ; -> 0xe07108e
0e071490: ldr.w     r3, [r2, #0xf]
0e071494: cmp       r3, #0
0e071496: beq.w     #0xe07108e    ; -> 0xe07108e
0e07149a: ldr.w     r3, [r2, #7]
0e07149e: blx       r3
0e0714a0: cmp       r0, #4
0e0714a2: beq       #0xe07159c    ; -> 0xe07159c

; loc_0e0714a4
0e0714a4: ldr       r3, [r5, #4]
0e0714a6: movs      r0, #4
0e0714a8: ldr.w     r3, [r3, #0xf]
0e0714ac: blx       r3
0e0714ae: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0714bc
0e0714bc: cmp       r2, #4
0e0714be: bne.w     #0xe07108e    ; -> 0xe07108e
0e0714c2: ldrb.w    r3, [r3, #0x5d]
0e0714c6: ldr       r2, [r5, #4]
0e0714c8: cbz       r3, #0xe071504    ; -> 0xe071504
0e0714ca: cmp       r2, #0
0e0714cc: beq.w     #0xe07108e    ; -> 0xe07108e
0e0714d0: ldr.w     r3, [r2, #0xf]
0e0714d4: cmp       r3, #0
0e0714d6: beq.w     #0xe07108e    ; -> 0xe07108e
0e0714da: ldr.w     r3, [r2, #7]
0e0714de: blx       r3
0e0714e0: cmp       r0, #4
0e0714e2: beq       #0xe0714f0    ; -> 0xe0714f0

; loc_0e0714e4
0e0714e4: ldr       r3, [r5, #4]
0e0714e6: movs      r0, #4
0e0714e8: ldr.w     r3, [r3, #0xf]
0e0714ec: blx       r3
0e0714ee: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0714f0
0e0714f0: ldr       r3, [r5, #4]
0e0714f2: ldr.w     r3, [r3, #0xb]
0e0714f6: cmp       r3, #0
0e0714f8: beq.w     #0xe07108e    ; -> 0xe07108e
0e0714fc: blx       r3
0e0714fe: cmp       r0, #3
0e071500: bne       #0xe0714e4    ; -> 0xe0714e4
0e071502: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071504
0e071504: cmp       r2, #0
0e071506: beq.w     #0xe07108e    ; -> 0xe07108e
0e07150a: ldr.w     r3, [r2, #0xf]
0e07150e: cmp       r3, #0
0e071510: beq.w     #0xe07108e    ; -> 0xe07108e
0e071514: ldr.w     r3, [r2, #7]
0e071518: blx       r3
0e07151a: cmp       r0, #6
0e07151c: beq.w     #0xe07108e    ; -> 0xe07108e
0e071520: ldr       r3, [r5, #4]
0e071522: movs      r0, #6
0e071524: ldr.w     r3, [r3, #0xf]
0e071528: blx       r3
0e07152a: b         #0xe07108e    ; -> 0xe07108e

; loc_0e07152c
0e07152c: cmp       r2, #4
0e07152e: bne.w     #0xe07108e    ; -> 0xe07108e
0e071532: ldrb.w    r3, [r3, #0x5d]
0e071536: ldr       r2, [r5, #4]
0e071538: cbz       r3, #0xe071574    ; -> 0xe071574
0e07153a: cmp       r2, #0
0e07153c: beq.w     #0xe07108e    ; -> 0xe07108e
0e071540: ldr.w     r3, [r2, #0xf]
0e071544: cmp       r3, #0
0e071546: beq.w     #0xe07108e    ; -> 0xe07108e
0e07154a: ldr.w     r3, [r2, #7]
0e07154e: blx       r3
0e071550: cmp       r0, #4
0e071552: beq       #0xe071560    ; -> 0xe071560

; loc_0e071554
0e071554: ldr       r3, [r5, #4]
0e071556: movs      r0, #4
0e071558: ldr.w     r3, [r3, #0xf]
0e07155c: blx       r3
0e07155e: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071560
0e071560: ldr       r3, [r5, #4]
0e071562: ldr.w     r3, [r3, #0xb]
0e071566: cmp       r3, #0
0e071568: beq.w     #0xe07108e    ; -> 0xe07108e
0e07156c: blx       r3
0e07156e: cmp       r0, #3
0e071570: bne       #0xe071554    ; -> 0xe071554
0e071572: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071574
0e071574: cmp       r2, #0
0e071576: beq.w     #0xe07108e    ; -> 0xe07108e
0e07157a: ldr.w     r3, [r2, #0xf]
0e07157e: cmp       r3, #0
0e071580: beq.w     #0xe07108e    ; -> 0xe07108e
0e071584: ldr.w     r3, [r2, #7]
0e071588: blx       r3
0e07158a: cmp       r0, #7
0e07158c: beq.w     #0xe07108e    ; -> 0xe07108e
0e071590: ldr       r3, [r5, #4]
0e071592: movs      r0, #7
0e071594: ldr.w     r3, [r3, #0xf]
0e071598: blx       r3
0e07159a: b         #0xe07108e    ; -> 0xe07108e

; loc_0e07159c
0e07159c: ldr       r3, [r5, #4]
0e07159e: ldr.w     r3, [r3, #0xb]
0e0715a2: cmp       r3, #0
0e0715a4: beq.w     #0xe07108e    ; -> 0xe07108e
0e0715a8: blx       r3
0e0715aa: cmp       r0, #3
0e0715ac: bne.w     #0xe0714a4    ; -> 0xe0714a4
0e0715b0: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0715b2
0e0715b2: cmp       r2, #0
0e0715b4: beq.w     #0xe07108e    ; -> 0xe07108e
0e0715b8: ldr.w     r3, [r2, #0xf]
0e0715bc: cmp       r3, #0
0e0715be: beq.w     #0xe07108e    ; -> 0xe07108e
0e0715c2: ldr.w     r3, [r2, #7]
0e0715c6: blx       r3
0e0715c8: cmp       r0, #4
0e0715ca: beq.w     #0xe07108e    ; -> 0xe07108e
0e0715ce: ldr       r3, [r5, #4]
0e0715d0: movs      r0, #4
0e0715d2: ldr.w     r3, [r3, #0xf]
0e0715d6: blx       r3
0e0715d8: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0715da
0e0715da: ldrb      r3, [r4, #6]
0e0715dc: cmp       r3, #0
0e0715de: beq.w     #0xe070d16    ; -> 0xe070d16
0e0715e2: movs      r1, #0xe9
0e0715e4: ldr       r2, [pc, #0x2ac]
0e0715e6: subs      r3, #1
0e0715e8: mla       r3, r1, r3, r2
0e0715ec: ldrb.w    r3, [r3, #0x59]
0e0715f0: b.w       #0xe070dc2    ; -> 0xe070dc2

; loc_0e0715f4
0e0715f4: ldrb      r2, [r4, #6]
0e0715f6: cmp       r2, #0
0e0715f8: beq.w     #0xe070d16    ; -> 0xe070d16
0e0715fc: ldrb      r6, [r4, #7]
0e0715fe: cmp       r6, #1
0e071600: bne       #0xe071668    ; -> 0xe071668
0e071602: ldr       r3, [pc, #0x294]
0e071604: ldrb      r3, [r3]
0e071606: cmp       r3, #1
0e071608: beq.w     #0xe070d0a    ; -> 0xe070d0a
0e07160c: movs      r1, #0xe9
0e07160e: ldr       r3, [pc, #0x284]
0e071610: subs      r2, #1
0e071612: mla       r3, r1, r2, r3
0e071616: strb.w    r6, [r3, #0x5d]

; loc_0e07161a
0e07161a: movs      r1, #1
0e07161c: movs      r0, #0
0e07161e: ldr       r3, [pc, #0x27c]
0e071620: strb      r1, [r3, #9]
0e071622: str       r0, [r3]
0e071624: strh      r0, [r3, #4]
0e071626: strb      r1, [r3, #7]
0e071628: movs      r1, #3
0e07162a: strb      r1, [r3, #6]
0e07162c: ldr       r3, [pc, #0x264]
0e07162e: ldrb      r3, [r3, #4]
0e071630: cmp       r3, r2
0e071632: bne.w     #0xe07108e    ; -> 0xe07108e
0e071636: ldr       r5, [pc, #0x260]
0e071638: ldr       r3, [r5, #4]
0e07163a: cmp       r3, #0
0e07163c: beq.w     #0xe07108e    ; -> 0xe07108e
0e071640: ldrb      r2, [r5]
0e071642: ldr.w     r3, [r3, #7]
0e071646: cmp       r2, #4
0e071648: bne       #0xe07170e    ; -> 0xe07170e
0e07164a: cmp       r3, #0
0e07164c: beq.w     #0xe07108e    ; -> 0xe07108e
0e071650: blx       r3
0e071652: cmp       r0, #4
0e071654: beq       #0xe0716fa    ; -> 0xe0716fa

; loc_0e071656
0e071656: ldr       r3, [r5, #4]
0e071658: ldr.w     r3, [r3, #0xf]
0e07165c: cmp       r3, #0
0e07165e: beq.w     #0xe07108e    ; -> 0xe07108e
0e071662: movs      r0, #4
0e071664: blx       r3
0e071666: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071668
0e071668: movs      r3, #0xe9
0e07166a: cmp       r6, #0
0e07166c: ite       ne
0e07166e: movs      r0, #1
0e071670: movs      r0, #0
0e071672: ldr       r1, [pc, #0x220]
0e071674: add.w     r2, r2, #-1
0e071678: mla       r3, r3, r2, r1
0e07167c: strb.w    r0, [r3, #0x5d]
0e071680: bne       #0xe07161a    ; -> 0xe07161a
0e071682: movs      r5, #1
0e071684: ldrb.w    r0, [r3, #0x59]
0e071688: ldr       r3, [pc, #0x210]
0e07168a: strb      r5, [r3, #9]
0e07168c: cmp       r0, #0
0e07168e: beq       #0xe0716f2    ; -> 0xe0716f2
0e071690: str       r6, [r3]
0e071692: strh      r6, [r3, #4]
0e071694: strb      r5, [r3, #7]
0e071696: movs      r5, #2

; loc_0e071698
0e071698: strb      r5, [r3, #6]
0e07169a: movs      r5, #0xe9
0e07169c: mla       r5, r5, r2, r1
0e0716a0: ldrb.w    r3, [r5, #0x55]
0e0716a4: cmp       r3, #0x80
0e0716a6: beq       #0xe07172e    ; -> 0xe07172e
0e0716a8: cmp       r3, #0x40
0e0716aa: beq       #0xe07175a    ; -> 0xe07175a
0e0716ac: cmp       r3, #0x20
0e0716ae: bne.w     #0xe0719cc    ; -> 0xe0719cc
0e0716b2: ldrb      r3, [r1, #4]
0e0716b4: cmp       r2, r3
0e0716b6: bne.w     #0xe07108e    ; -> 0xe07108e
0e0716ba: ldr       r5, [pc, #0x1dc]
0e0716bc: ldr       r3, [r5, #4]
0e0716be: cmp       r0, #0
0e0716c0: bne       #0xe0717b8    ; -> 0xe0717b8
0e0716c2: ldrb      r2, [r5]
0e0716c4: cmp       r2, #4
0e0716c6: bne       #0xe0717b8    ; -> 0xe0717b8
0e0716c8: cmp       r3, #0
0e0716ca: beq.w     #0xe07108e    ; -> 0xe07108e
0e0716ce: ldr.w     r3, [r3, #7]
0e0716d2: cmp       r3, #0
0e0716d4: beq.w     #0xe07108e    ; -> 0xe07108e
0e0716d8: blx       r3
0e0716da: cmp       r0, #6
0e0716dc: beq.w     #0xe07108e    ; -> 0xe07108e
0e0716e0: ldr       r3, [r5, #4]
0e0716e2: ldr.w     r3, [r3, #0xf]
0e0716e6: cmp       r3, #0
0e0716e8: beq.w     #0xe07108e    ; -> 0xe07108e
0e0716ec: movs      r0, #6
0e0716ee: blx       r3
0e0716f0: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0716f2
0e0716f2: str       r0, [r3]
0e0716f4: strh      r0, [r3, #4]
0e0716f6: strb      r5, [r3, #7]
0e0716f8: b         #0xe071698    ; -> 0xe071698

; loc_0e0716fa
0e0716fa: ldr       r3, [r5, #4]
0e0716fc: ldr.w     r3, [r3, #0xb]
0e071700: cmp       r3, #0
0e071702: beq.w     #0xe07108e    ; -> 0xe07108e
0e071706: blx       r3
0e071708: cmp       r0, #3
0e07170a: bne       #0xe071656    ; -> 0xe071656
0e07170c: b         #0xe07108e    ; -> 0xe07108e

; loc_0e07170e
0e07170e: cmp       r3, #0
0e071710: beq.w     #0xe07108e    ; -> 0xe07108e
0e071714: blx       r3
0e071716: cmp       r0, #5
0e071718: beq.w     #0xe07108e    ; -> 0xe07108e
0e07171c: ldr       r3, [r5, #4]
0e07171e: ldr.w     r3, [r3, #0xf]
0e071722: cmp       r3, #0
0e071724: beq.w     #0xe07108e    ; -> 0xe07108e
0e071728: movs      r0, #5
0e07172a: blx       r3
0e07172c: b         #0xe07108e    ; -> 0xe07108e

; loc_0e07172e
0e07172e: ldrb      r3, [r1, #4]
0e071730: cmp       r2, r3
0e071732: bne.w     #0xe07108e    ; -> 0xe07108e
0e071736: ldr       r3, [pc, #0x160]
0e071738: ldr       r3, [r3, #4]
0e07173a: cmp       r3, #0
0e07173c: beq.w     #0xe07108e    ; -> 0xe07108e
0e071740: ldr.w     r2, [r3, #7]
0e071744: cmp       r2, #0
0e071746: beq.w     #0xe07108e    ; -> 0xe07108e
0e07174a: ldr.w     r3, [r3, #0xf]
0e07174e: cmp       r3, #0
0e071750: beq.w     #0xe07108e    ; -> 0xe07108e
0e071754: movs      r0, #4
0e071756: blx       r3
0e071758: b         #0xe07108e    ; -> 0xe07108e

; loc_0e07175a
0e07175a: ldrb      r3, [r1, #4]
0e07175c: cmp       r2, r3
0e07175e: bne.w     #0xe07108e    ; -> 0xe07108e
0e071762: ldr       r5, [pc, #0x134]
0e071764: ldr       r3, [r5, #4]
0e071766: cbnz      r0, #0xe071798    ; -> 0xe071798
0e071768: ldrb      r2, [r5]
0e07176a: cmp       r2, #4
0e07176c: bne       #0xe071798    ; -> 0xe071798
0e07176e: cmp       r3, #0
0e071770: beq.w     #0xe07108e    ; -> 0xe07108e
0e071774: ldr.w     r3, [r3, #7]
0e071778: cmp       r3, #0
0e07177a: beq.w     #0xe07108e    ; -> 0xe07108e
0e07177e: blx       r3
0e071780: cmp       r0, #7
0e071782: beq.w     #0xe07108e    ; -> 0xe07108e
0e071786: ldr       r3, [r5, #4]
0e071788: ldr.w     r3, [r3, #0xf]
0e07178c: cmp       r3, #0
0e07178e: beq.w     #0xe07108e    ; -> 0xe07108e
0e071792: movs      r0, #7
0e071794: blx       r3
0e071796: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071798
0e071798: cmp       r3, #0
0e07179a: beq.w     #0xe07108e    ; -> 0xe07108e
0e07179e: ldr.w     r2, [r3, #7]
0e0717a2: cmp       r2, #0
0e0717a4: beq.w     #0xe07108e    ; -> 0xe07108e
0e0717a8: ldr.w     r3, [r3, #0xf]
0e0717ac: cmp       r3, #0
0e0717ae: beq.w     #0xe07108e    ; -> 0xe07108e
0e0717b2: movs      r0, #4
0e0717b4: blx       r3
0e0717b6: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0717b8
0e0717b8: cmp       r3, #0
0e0717ba: beq.w     #0xe07108e    ; -> 0xe07108e
0e0717be: ldr.w     r2, [r3, #7]
0e0717c2: cmp       r2, #0
0e0717c4: beq.w     #0xe07108e    ; -> 0xe07108e
0e0717c8: ldr.w     r3, [r3, #0xf]
0e0717cc: cmp       r3, #0
0e0717ce: beq.w     #0xe07108e    ; -> 0xe07108e
0e0717d2: movs      r0, #4
0e0717d4: blx       r3
0e0717d6: b         #0xe07108e    ; -> 0xe07108e

; loc_0e0717d8
0e0717d8: cmp       r3, #0
0e0717da: beq.w     #0xe07108e    ; -> 0xe07108e
0e0717de: ldr.w     r3, [r3, #7]
0e0717e2: cmp       r3, #0
0e0717e4: beq.w     #0xe07108e    ; -> 0xe07108e
0e0717e8: blx       r3
0e0717ea: cmp       r0, #2
0e0717ec: beq.w     #0xe07108e    ; -> 0xe07108e
0e0717f0: ldr       r3, [r6, #4]
0e0717f2: ldr.w     r3, [r3, #0xf]
0e0717f6: cmp       r3, #0
0e0717f8: beq.w     #0xe07108e    ; -> 0xe07108e
0e0717fc: movs      r0, #2
0e0717fe: blx       r3
0e071800: b         #0xe07108e    ; -> 0xe07108e

; loc_0e071802
0e071802: ldrb      r3, [r4, #6]
0e071804: cmp       r3, #0
0e071806: beq.w     #0xe070d16    ; -> 0xe070d16
0e07180a: movs      r1, #0xe9
0e07180c: ldr       r2, [pc, #0x84]
0e07180e: subs      r3, #1
0e071810: mla       r3, r1, r3, r2
0e071814: ldrb.w    r3, [r3, #0x5d]
0e071818: b.w       #0xe070dc2    ; -> 0xe070dc2

; loc_0e07181c
0e07181c: ldr       r3, [pc, #0x78]
0e07181e: ldrb      r3, [r3]
0e071820: cmp       r3, #0
0e071822: beq.w     #0xe070d0a    ; -> 0xe070d0a
0e071826: strb      r3, [r4, #6]

; loc_0e071828
0e071828: movs      r3, #2
0e07182a: b.w       #0xe070ec6    ; -> 0xe070ec6

; loc_0e07182e
0e07182e: ldrb      r2, [r4, #6]
0e071830: ldrb      r3, [r4, #8]
0e071832: subs      r2, #1
0e071834: uxtb      r1, r2
0e071836: cmp       r1, #2
0e071838: bhi.w     #0xe070d16    ; -> 0xe070d16
0e07183c: ldrsb.w   r1, [r4, #7]
0e071840: adds      r0, r1, #5
0e071842: blt.w     #0xe070d16    ; -> 0xe070d16
0e071846: cmp       r1, #5
0e071848: bgt.w     #0xe070d16    ; -> 0xe070d16
0e07184c: sxtb      r3, r3
0e07184e: adds      r1, r3, #5
0e071850: blt.w     #0xe070d16    ; -> 0xe070d16
0e071854: cmp       r3, #5
0e071856: bgt.w     #0xe070d16    ; -> 0xe070d16
0e07185a: movs      r0, #0xe9
0e07185c: ldr       r1, [pc, #0x34]
0e07185e: mla       r2, r0, r2, r1
0e071862: movs      r1, #0
0e071864: movs      r0, #8
0e071866: strb.w    r3, [r2, #0x5f]
0e07186a: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix

; loc_0e07186e
0e07186e: movs      r3, #3
0e071870: b.w       #0xe070ec6    ; -> 0xe070ec6

; loc_0e071874
0e071874: ldrb      r3, [r4, #6]
0e071876: subs      r3, #1
0e071878: uxtb      r2, r3
0e07187a: cmp       r2, #2
0e07187c: bhi.w     #0xe070d16    ; -> 0xe070d16
0e071880: movs      r2, #0
0e071882: movs      r1, #0xe9
0e071884: strb      r2, [r4, #7]
0e071886: ldr       r2, [pc, #0xc]
0e071888: mla       r3, r1, r3, r2
0e07188c: ldrb.w    r3, [r3, #0x5f]
0e071890: strb      r3, [r4, #8]
0e071892: b         #0xe07186e    ; -> 0xe07186e

; loc_0e0718a0
0e0718a0: ldrb      r1, [r4, #3]
0e0718a2: ldr       r0, [pc, #0x178]
0e0718a4: cmp       r1, #2
0e0718a6: bls       #0xe0718c6    ; -> 0xe0718c6
0e0718a8: ldrb      r3, [r4, #6]
0e0718aa: cbnz      r3, #0xe0718c6    ; -> 0xe0718c6
0e0718ac: bl        #0xe069104    ; -> 0xe069104

; loc_0e0718b0
0e0718b0: cmp       r0, #0
0e0718b2: beq.w     #0xe070d16    ; -> 0xe070d16
0e0718b6: movs      r3, #0
0e0718b8: strb      r3, [r4, #3]
0e0718ba: ldrb      r3, [r4, #6]
0e0718bc: cmp       r3, #0
0e0718be: beq.w     #0xe070d76    ; -> 0xe070d76
0e0718c2: b.w       #0xe071026    ; -> 0xe071026

; loc_0e0718c6
0e0718c6: bl        #0xe068ec0    ; -> 0xe068ec0
0e0718ca: b         #0xe0718b0    ; -> 0xe0718b0

; loc_0e0718cc
0e0718cc: ldr       r1, [pc, #0x14c]
0e0718ce: ldrb      r0, [r4, #6]
0e0718d0: bl        #0xe06ed88    ; -> 0xe06ed88

; loc_0e0718d4
0e0718d4: strb      r0, [r4, #3]
0e0718d6: b.w       #0xe070d76    ; -> 0xe070d76

; loc_0e0718da
0e0718da: ldr       r0, [pc, #0x140]
0e0718dc: bl        #0xe06eca4    ; -> 0xe06eca4
0e0718e0: b         #0xe0718d4    ; -> 0xe0718d4

; loc_0e0718e2
0e0718e2: movs      r2, #0x3a
0e0718e4: ldr       r1, [pc, #0x134]
0e0718e6: ldrb      r0, [r4, #6]
0e0718e8: bl        #0xe068ffc    ; -> 0xe068ffc
0e0718ec: cmp       r0, #0
0e0718ee: beq.w     #0xe070d16    ; -> 0xe070d16
0e0718f2: movs      r3, #0x22
0e0718f4: b.w       #0xe070ec6    ; -> 0xe070ec6

; loc_0e0718f8
0e0718f8: ldrb      r2, [r4, #6]
0e0718fa: cmp       r2, #0
0e0718fc: beq.w     #0xe070d16    ; -> 0xe070d16
0e071900: movs      r1, #0xe9
0e071902: ldr       r3, [pc, #0x11c]
0e071904: subs      r2, #1
0e071906: mla       r3, r1, r2, r3
0e07190a: ldrh.w    r2, [r3, #0x3b]
0e07190e: lsrs      r1, r2, #8
0e071910: strb      r1, [r4, #7]
0e071912: strb      r2, [r4, #8]
0e071914: ldrh.w    r2, [r3, #0x3d]
0e071918: ldrb.w    r3, [r3, #0x5e]
0e07191c: lsrs      r1, r2, #8
0e07191e: strb      r3, [r4, #0xb]
0e071920: strb      r1, [r4, #9]
0e071922: movs      r3, #6
0e071924: strb      r2, [r4, #0xa]
0e071926: b.w       #0xe070ec6    ; -> 0xe070ec6

; loc_0e07192a
0e07192a: ldrb      r3, [r4, #6]
0e07192c: cmp       r3, #0
0e07192e: beq.w     #0xe070d16    ; -> 0xe070d16
0e071932: movs      r1, #0xe9
0e071934: ldr       r2, [pc, #0xe8]
0e071936: subs      r3, #1
0e071938: mla       r3, r1, r3, r2
0e07193c: ldrb      r2, [r4, #7]
0e07193e: subs      r2, #0
0e071940: it        ne
0e071942: movs      r2, #1
0e071944: strb.w    r2, [r3, #0x5a]
0e071948: b.w       #0xe07108e    ; -> 0xe07108e

; loc_0e07194c
0e07194c: ldrb      r3, [r4, #6]
0e07194e: cmp       r3, #0
0e071950: beq.w     #0xe070d16    ; -> 0xe070d16
0e071954: movs      r1, #0xe9
0e071956: ldr       r2, [pc, #0xc8]
0e071958: subs      r3, #1
0e07195a: mla       r3, r1, r3, r2
0e07195e: ldrb.w    r3, [r3, #0x5a]
0e071962: b.w       #0xe070dc2    ; -> 0xe070dc2

; loc_0e071966
0e071966: ldrb      r3, [r4, #6]
0e071968: cmp       r3, #0
0e07196a: beq.w     #0xe070d16    ; -> 0xe070d16
0e07196e: movs      r6, #0xe9
0e071970: ldr       r5, [pc, #0xac]
0e071972: subs      r3, #1
0e071974: mla       r3, r6, r3, r5
0e071978: ldrb      r2, [r4, #7]
0e07197a: movs      r1, #0
0e07197c: movs      r0, #8
0e07197e: strb.w    r2, [r3, #0x5c]
0e071982: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e071986: ldrb      r3, [r4, #6]
0e071988: ldrb      r2, [r5, #4]
0e07198a: subs      r3, #1
0e07198c: cmp       r3, r2
0e07198e: bne.w     #0xe071828    ; -> 0xe071828
0e071992: ldr       r2, [pc, #0x90]
0e071994: ldr       r2, [r2, #4]
0e071996: cmp       r2, #0
0e071998: beq.w     #0xe071828    ; -> 0xe071828
0e07199c: ldr.w     r2, [r2, #0x27]
0e0719a0: cmp       r2, #0
0e0719a2: beq.w     #0xe071828    ; -> 0xe071828
0e0719a6: mla       r5, r6, r3, r5
0e0719aa: ldrb.w    r0, [r5, #0x5c]
0e0719ae: blx       r2
0e0719b0: b         #0xe071828    ; -> 0xe071828

; loc_0e0719b2
0e0719b2: ldrb      r3, [r4, #6]
0e0719b4: cmp       r3, #0
0e0719b6: beq.w     #0xe070d16    ; -> 0xe070d16
0e0719ba: movs      r1, #0xe9
0e0719bc: ldr       r2, [pc, #0x60]
0e0719be: subs      r3, #1
0e0719c0: mla       r3, r1, r3, r2
0e0719c4: ldrb.w    r3, [r3, #0x5c]
0e0719c8: b.w       #0xe070dc2    ; -> 0xe070dc2

; loc_0e0719cc
0e0719cc: cmp       r3, #0x1f
0e0719ce: bhi.w     #0xe07108e    ; -> 0xe07108e
0e0719d2: ldrb      r3, [r1, #4]
0e0719d4: cmp       r2, r3
0e0719d6: bne.w     #0xe07108e    ; -> 0xe07108e
0e0719da: ldr       r6, [pc, #0x48]
0e0719dc: ldrb.w    r2, [r5, #0x59]
0e0719e0: ldr       r3, [r6, #4]
0e0719e2: cmp       r2, #0
0e0719e4: beq.w     #0xe0717d8    ; -> 0xe0717d8
0e0719e8: ldrb      r2, [r6]
0e0719ea: cmp       r2, #4
0e0719ec: bne.w     #0xe0717d8    ; -> 0xe0717d8
0e0719f0: cmp       r3, #0
0e0719f2: beq.w     #0xe07108e    ; -> 0xe07108e
0e0719f6: ldr.w     r3, [r3, #7]
0e0719fa: cmp       r3, #0
0e0719fc: beq.w     #0xe07108e    ; -> 0xe07108e
0e071a00: blx       r3
0e071a02: cmp       r0, #4
0e071a04: beq.w     #0xe07108e    ; -> 0xe07108e
0e071a08: ldr       r3, [r6, #4]
0e071a0a: ldr.w     r3, [r3, #0xf]
0e071a0e: cmp       r3, #0
0e071a10: beq.w     #0xe07108e    ; -> 0xe07108e
0e071a14: movs      r0, #4
0e071a16: blx       r3
0e071a18: b.w       #0xe07108e    ; -> 0xe07108e
```

## `0xe071fe8` — Group-0 ordinary configuration subset only

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe071fe8`–`0xe07249c`（1204 B）；search_limit=`0xe091ea4`；指令 384 条 / 936 B
- 调用 18 条；返回点 1 个；尾转移 9 条；跳转表 2 个
- 跳转表：
  - `0xe071ff6` tbh bound=29 cases=30 table=`0xe071ffa`–`0xe072036`
  - `0xe07203a` tbh bound=29 cases=30 table=`0xe07203e`–`0xe07207a`

```asm
; ENTRY
0e071fe8: push      {r4, r5, r6, lr}
0e071fea: ldr       r4, [pc, #0x288]
0e071fec: ldrb      r3, [r4, #5]
0e071fee: cmp       r3, #0x1d
0e071ff0: bhi       #0xe07207a    ; -> 0xe07207a
0e071ff2: cmp       r3, #0x1d
0e071ff4: bhi       #0xe072086    ; -> 0xe072086
0e071ff6: tbh       [pc, r3, lsl #1]

; loc_0e072036
0e072036: cmp       r2, #0x1d
0e072038: bhi       #0xe072086    ; -> 0xe072086
0e07203a: tbh       [pc, r2, lsl #1]

; loc_0e07207a
0e07207a: sub.w     r2, r3, #0x80
0e07207e: eor       r3, r3, #0x80
0e072082: cmp       r3, #0x1d
0e072084: bls       #0xe072036    ; -> 0xe072036

; loc_0e072086
0e072086: movs      r3, #0xa3
0e072088: b         #0xe0722c6    ; -> 0xe0722c6

; loc_0e07208a
0e07208a: movs      r3, #0
0e07208c: strh      r3, [r4, #6]
0e07208e: ldr       r3, [pc, #0x1e8]
0e072090: str       r3, [r4, #8]
0e072092: movs      r3, #6

; loc_0e072094
0e072094: strb      r3, [r4, #3]
0e072096: b         #0xe0721da    ; -> 0xe0721da

; loc_0e072098
0e072098: ldrb      r3, [r4, #6]
0e07209a: ldr       r2, [pc, #0x1e0]
0e07209c: cmp       r3, #0xb0
0e07209e: strb      r3, [r2]
0e0720a0: bne       #0xe0720b6    ; -> 0xe0720b6
0e0720a2: ldr       r3, [pc, #0x1dc]
0e0720a4: ldr       r2, [pc, #0x1dc]
0e0720a6: str.w     r2, [r3, #0xffc]
0e0720aa: movs      r0, #0x64
0e0720ac: bl        #0xe085394    ; -> 0xe085394
0e0720b0: cpsid     i

; loc_0e0720b2
0e0720b2: bl        #0xe070be8    ; -> 0xe070be8

; loc_0e0720b6
0e0720b6: cmp       r3, #0xa0
0e0720b8: bne       #0xe0720c4    ; -> 0xe0720c4
0e0720ba: pop.w     {r4, r5, r6, lr}
0e0720be: ldr       r0, [pc, #0x1c8]
0e0720c0: b.w       #0xe071f30    ; -> 0xe071f30

; loc_0e0720c4
0e0720c4: cmp       r3, #0xc0
0e0720c6: bne.w     #0xe0721da    ; -> 0xe0721da
0e0720ca: ldrb      r4, [r4, #7]
0e0720cc: cmp       r4, #0
0e0720ce: beq       #0xe0720b2    ; -> 0xe0720b2
0e0720d0: cmp       r4, #1
0e0720d2: bne       #0xe0720f4    ; -> 0xe0720f4
0e0720d4: mov.w     r2, #0x2d0
0e0720d8: ldr       r1, [pc, #0x1b0]
0e0720da: ldr       r0, [pc, #0x1b4]
0e0720dc: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e0720e0: bl        #0xe068e04    ; -> 0xe068e04
0e0720e4: ldr       r3, [pc, #0x1ac]
0e0720e6: strb      r4, [r3]

; loc_0e0720e8
0e0720e8: movs      r1, #0
0e0720ea: movs      r0, #8

; loc_0e0720ec
0e0720ec: pop.w     {r4, r5, r6, lr}
0e0720f0: b.w       #0xe0737f4    ; -> known_save_common_software_selector_prefix

; loc_0e0720f4
0e0720f4: cmp       r4, #2
0e0720f6: bne       #0xe072100    ; -> 0xe072100
0e0720f8: pop.w     {r4, r5, r6, lr}
0e0720fc: b.w       #0xe073794    ; -> 0xe073794

; loc_0e072100
0e072100: cmp       r4, #3
0e072102: bne       #0xe0721da    ; -> 0xe0721da
0e072104: pop.w     {r4, r5, r6, lr}
0e072108: b.w       #0xe073870    ; -> 0xe073870

; loc_0e07210c
0e07210c: ldr       r3, [pc, #0x16c]
0e07210e: ldrb      r3, [r3]

; loc_0e072110
0e072110: strb      r3, [r4, #6]
0e072112: movs      r3, #1
0e072114: b         #0xe072094    ; -> 0xe072094

; loc_0e072116
0e072116: ldrb      r2, [r4, #3]
0e072118: ldr       r1, [pc, #0x17c]
0e07211a: ldr       r0, [pc, #0x180]

; loc_0e07211c
0e07211c: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e072120: b         #0xe0723a8    ; -> 0xe0723a8

; loc_0e072122
0e072122: ldr       r3, [pc, #0x178]
0e072124: ldr       r2, [pc, #0x170]
0e072126: add.w     r1, r3, #0x14

; loc_0e07212a
0e07212a: ldr       r0, [r3], #4
0e07212e: cmp       r3, r1
0e072130: str       r0, [r2], #4
0e072134: bne       #0xe07212a    ; -> 0xe07212a
0e072136: ldrh      r3, [r3]
0e072138: strh      r3, [r2]
0e07213a: movs      r3, #0x16
0e07213c: b         #0xe072094    ; -> 0xe072094

; loc_0e07213e
0e07213e: ldrb      r2, [r4, #6]
0e072140: cbz       r2, #0xe072160    ; -> 0xe072160
0e072142: movs      r1, #0xe9
0e072144: ldr       r3, [pc, #0x148]
0e072146: subs      r2, #1
0e072148: mla       r3, r1, r2, r3
0e07214c: movs      r0, #8
0e07214e: movs      r1, #0
0e072150: ldrb      r2, [r4, #7]
0e072152: strb      r2, [r3, #0x14]
0e072154: ldrh      r2, [r4, #8]
0e072156: rev16     r2, r2
0e072158: strh.w    r2, [r3, #0x15]

; loc_0e07215c
0e07215c: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix

; loc_0e072160
0e072160: movs      r3, #4
0e072162: b         #0xe072094    ; -> 0xe072094

; loc_0e072164
0e072164: movs      r1, #0xe9
0e072166: ldrb      r2, [r4, #6]
0e072168: ldr       r3, [pc, #0x124]
0e07216a: subs      r2, #1
0e07216c: mla       r3, r1, r2, r3
0e072170: ldrb      r2, [r3, #0x14]
0e072172: strb      r2, [r4, #7]
0e072174: ldrh.w    r3, [r3, #0x15]
0e072178: lsrs      r2, r3, #8
0e07217a: strb      r2, [r4, #8]
0e07217c: strb      r3, [r4, #9]
0e07217e: b         #0xe072160    ; -> 0xe072160

; loc_0e072180
0e072180: bl        #0xe069ac4    ; -> 0xe069ac4
0e072184: cmp       r0, #0
0e072186: beq.w     #0xe072086    ; -> 0xe072086
0e07218a: ldr       r3, [pc, #0x114]
0e07218c: ldrb      r3, [r3]
0e07218e: cmp       r3, #0x64
0e072190: bhi.w     #0xe072086    ; -> 0xe072086
0e072194: ldr       r2, [pc, #0x10c]
0e072196: ldrb      r2, [r2]
0e072198: strb      r2, [r4, #6]

; loc_0e07219a
0e07219a: strb      r3, [r4, #7]
0e07219c: movs      r3, #2
0e07219e: b         #0xe072094    ; -> 0xe072094

; loc_0e0721da
0e0721da: pop       {r4, r5, r6, pc}

; loc_0e0721dc
0e0721dc: ldr       r3, [pc, #0xb0]
0e0721de: ldrb      r3, [r3, #4]
0e0721e0: adds      r3, #1
0e0721e2: b         #0xe072110    ; -> 0xe072110

; loc_0e0721e4
0e0721e4: ldrb      r5, [r4, #6]
0e0721e6: cmp       r5, #0
0e0721e8: beq.w     #0xe072086    ; -> 0xe072086
0e0721ec: movs      r2, #0xe9
0e0721ee: subs      r5, #1
0e0721f0: mul       r3, r2, r5
0e0721f4: ldr       r1, [pc, #0x94]
0e0721f6: ldr       r0, [pc, #0x98]
0e0721f8: adds      r3, #6
0e0721fa: add       r1, r3
0e0721fc: add       r0, r3
0e0721fe: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e072202: movs      r2, #0x12
0e072204: ldr       r1, [pc, #0xa4]
0e072206: uxth      r0, r5
0e072208: mla       r1, r2, r5, r1
0e07220c: bl        #0xe070ac0    ; -> 0xe070ac0
0e072210: movs      r0, #8
0e072212: movs      r1, #0
0e072214: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e072218: ldrb      r0, [r4, #6]
0e07221a: cmp       r0, #3
0e07221c: bhi       #0xe072226    ; -> 0xe072226
0e07221e: subs      r0, #1
0e072220: uxtb      r0, r0
0e072222: bl        #0xe068e64    ; -> 0xe068e64

; loc_0e072226
0e072226: pop.w     {r4, r5, r6, lr}
0e07222a: movs      r0, #3
0e07222c: b.w       #0xe070b80    ; -> profile_apply_defer

; loc_0e072230
0e072230: ldrb      r0, [r4, #6]
0e072232: cmp       r0, #0
0e072234: beq.w     #0xe072086    ; -> 0xe072086
0e072238: ldrb      r2, [r4, #7]
0e07223a: ldr       r1, [pc, #0x74]
0e07223c: bl        #0xe070ac0    ; -> 0xe070ac0
0e072240: cbnz      r0, #0xe072246    ; -> 0xe072246
0e072242: movs      r3, #0xa2
0e072244: strb      r3, [r4]

; loc_0e072246
0e072246: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e07224a: cmp       r0, #1
0e07224c: bne       #0xe0721da    ; -> 0xe0721da

; loc_0e07224e
0e07224e: pop.w     {r4, r5, r6, lr}
0e072252: b.w       #0xe06d678    ; -> ordinary_sleep_refresh_software_guard

; loc_0e072256
0e072256: ldrb      r0, [r4, #6]
0e072258: cmp       r0, #0
0e07225a: beq.w     #0xe072086    ; -> 0xe072086
0e07225e: ldr       r2, [pc, #0x28]
0e072260: adds      r1, r2, #1
0e072262: bl        #0xe070b20    ; -> 0xe070b20
0e072266: cbnz      r0, #0xe07226c    ; -> 0xe07226c
0e072268: movs      r3, #0xa2
0e07226a: strb      r3, [r4]

; loc_0e07226c
0e07226c: ldrb      r3, [r4, #7]
0e07226e: adds      r3, #2
0e072270: b         #0xe072094    ; -> 0xe072094

; loc_0e0722b4
0e0722b4: ldrb      r3, [r4, #6]
0e0722b6: cbz       r3, #0xe0722c4    ; -> 0xe0722c4
0e0722b8: cmp       r3, #3
0e0722ba: it        hs
0e0722bc: movs      r3, #3
0e0722be: ldr       r2, [pc, #0x1c4]
0e0722c0: strb      r3, [r2, #5]
0e0722c2: b         #0xe0720e8    ; -> 0xe0720e8

; loc_0e0722c4
0e0722c4: movs      r3, #0xa2

; loc_0e0722c6
0e0722c6: strb      r3, [r4]
0e0722c8: b         #0xe0721da    ; -> 0xe0721da

; loc_0e0722ca
0e0722ca: ldr       r3, [pc, #0x1b8]
0e0722cc: ldrb      r3, [r3, #5]
0e0722ce: b         #0xe072110    ; -> 0xe072110

; loc_0e0722d0
0e0722d0: ldrb      r3, [r4, #6]
0e0722d2: cmp       r3, #0
0e0722d4: beq       #0xe0722c4    ; -> 0xe0722c4
0e0722d6: movs      r6, #0xe9
0e0722d8: ldr       r5, [pc, #0x1a8]
0e0722da: subs      r3, #1
0e0722dc: mla       r3, r6, r3, r5
0e0722e0: ldrh.w    r2, [r4, #7]
0e0722e4: movs      r1, #0
0e0722e6: rev16     r2, r2
0e0722e8: movs      r0, #8
0e0722ea: strh      r2, [r3, #0x10]
0e0722ec: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e0722f0: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e0722f4: cmp       r0, #1
0e0722f6: bne.w     #0xe0721da    ; -> 0xe0721da
0e0722fa: ldrb      r3, [r5, #4]
0e0722fc: mla       r5, r6, r3, r5
0e072300: movw      r3, #0xffff
0e072304: ldrh      r2, [r5, #0x10]
0e072306: cmp       r2, r3
0e072308: bne       #0xe07224e    ; -> 0xe07224e
0e07230a: pop.w     {r4, r5, r6, lr}
0e07230e: b.w       #0xe06d510    ; -> 0xe06d510

; loc_0e072312
0e072312: ldrb      r3, [r4, #6]
0e072314: cmp       r3, #0
0e072316: beq       #0xe0722c4    ; -> 0xe0722c4
0e072318: movs      r1, #0xe9
0e07231a: ldr       r2, [pc, #0x168]
0e07231c: subs      r3, #1
0e07231e: mla       r3, r1, r3, r2
0e072322: ldrh      r3, [r3, #0x10]
0e072324: lsrs      r2, r3, #8
0e072326: strb      r2, [r4, #7]

; loc_0e072328
0e072328: strb      r3, [r4, #8]
0e07232a: movs      r3, #3
0e07232c: b         #0xe072094    ; -> 0xe072094

; loc_0e07232e
0e07232e: ldrb      r3, [r4, #6]
0e072330: cmp       r3, #0
0e072332: beq.w     #0xe072086    ; -> 0xe072086
0e072336: movs      r1, #0xe9
0e072338: ldr       r2, [pc, #0x148]
0e07233a: subs      r3, #1
0e07233c: mla       r3, r1, r3, r2
0e072340: ldrb      r2, [r4, #7]
0e072342: movs      r1, #0
0e072344: movs      r0, #8
0e072346: strb      r2, [r3, #7]
0e072348: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e07234c: pop.w     {r4, r5, r6, lr}
0e072350: b.w       #0xe06c108    ; -> known_ordinary_delay_cache_copy

; loc_0e072354
0e072354: ldrb      r3, [r4, #6]
0e072356: cmp       r3, #0
0e072358: beq.w     #0xe072086    ; -> 0xe072086
0e07235c: movs      r1, #0xe9
0e07235e: ldr       r2, [pc, #0x124]
0e072360: subs      r3, #1
0e072362: mla       r3, r1, r3, r2
0e072366: ldrb      r3, [r3, #7]
0e072368: b         #0xe07219a    ; -> 0xe07219a

; loc_0e07236a
0e07236a: ldr       r3, [pc, #0x11c]
0e07236c: ldr       r2, [r3, #0x10]
0e07236e: strb      r2, [r4, #6]
0e072370: ldr       r2, [r3, #0x10]
0e072372: lsrs      r2, r2, #8
0e072374: strb      r2, [r4, #7]
0e072376: ldr       r2, [r3, #0x10]
0e072378: lsrs      r2, r2, #0x10
0e07237a: strb      r2, [r4, #8]
0e07237c: ldr       r3, [r3, #0x10]
0e07237e: lsrs      r3, r3, #0x18
0e072380: strb      r3, [r4, #9]
0e072382: ldr       r3, [pc, #0x108]
0e072384: ldrb.w    r1, [r3, #0x45]
0e072388: cmp       r1, #0
0e07238a: bne.w     #0xe072160    ; -> 0xe072160
0e07238e: movs      r2, #1
0e072390: movs      r0, #4
0e072392: strb.w    r2, [r3, #0x45]
0e072396: b         #0xe07215c    ; -> 0xe07215c

; loc_0e072398
0e072398: ldrb      r3, [r4, #6]
0e07239a: cmp       r3, #1
0e07239c: bne.w     #0xe0721da    ; -> 0xe0721da
0e0723a0: ldrb      r2, [r4, #7]
0e0723a2: ldr       r3, [pc, #0xe8]
0e0723a4: strb.w    r2, [r3, #0x45]

; loc_0e0723a8
0e0723a8: movs      r1, #0
0e0723aa: movs      r0, #4
0e0723ac: b         #0xe0720ec    ; -> 0xe0720ec

; loc_0e0723ae
0e0723ae: ldrb      r2, [r4, #3]
0e0723b0: ldr       r1, [pc, #0xdc]
0e0723b2: ldr       r0, [pc, #0xe0]
0e0723b4: b         #0xe07211c    ; -> 0xe07211c

; loc_0e0723b6
0e0723b6: ldrb      r2, [r4, #3]
0e0723b8: ldr       r1, [pc, #0xd8]
0e0723ba: ldr       r0, [pc, #0xd4]
0e0723bc: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e0723c0: movs      r3, #8
0e0723c2: b         #0xe072094    ; -> 0xe072094

; loc_0e0723c4
0e0723c4: ldrb      r2, [r4, #6]
0e0723c6: cmp       r2, #0
0e0723c8: beq.w     #0xe072086    ; -> 0xe072086
0e0723cc: movs      r1, #0xe9
0e0723ce: ldr       r3, [pc, #0xb4]
0e0723d0: subs      r2, #1
0e0723d2: mla       r3, r1, r2, r3
0e0723d6: ldrb      r2, [r4, #7]
0e0723d8: strb      r2, [r3, #0x17]
0e0723da: ldrb      r2, [r4, #8]
0e0723dc: strb      r2, [r3, #0x18]
0e0723de: b         #0xe0720e8    ; -> 0xe0720e8

; loc_0e0723e0
0e0723e0: ldrb      r2, [r4, #6]
0e0723e2: cmp       r2, #0
0e0723e4: beq.w     #0xe072086    ; -> 0xe072086
0e0723e8: movs      r1, #0xe9
0e0723ea: ldr       r3, [pc, #0x98]
0e0723ec: subs      r2, #1
0e0723ee: mla       r3, r1, r2, r3
0e0723f2: ldrb      r2, [r3, #0x17]
0e0723f4: ldrb      r3, [r3, #0x18]
0e0723f6: strb      r2, [r4, #7]
0e0723f8: b         #0xe072328    ; -> 0xe072328

; loc_0e0723fa
0e0723fa: ldrb      r3, [r4, #6]
0e0723fc: cmp       r3, #0
0e0723fe: beq.w     #0xe072086    ; -> 0xe072086
0e072402: movs      r1, #0xe9
0e072404: ldr       r2, [pc, #0x7c]
0e072406: subs      r3, #1
0e072408: mla       r3, r1, r3, r2
0e07240c: ldrb      r2, [r4, #7]
0e07240e: strb      r2, [r3, #0x1b]
0e072410: b         #0xe0720e8    ; -> 0xe0720e8

; loc_0e072412
0e072412: ldrb      r3, [r4, #6]
0e072414: cmp       r3, #0
0e072416: beq.w     #0xe072086    ; -> 0xe072086
0e07241a: movs      r1, #0xe9
0e07241c: ldr       r2, [pc, #0x64]
0e07241e: subs      r3, #1
0e072420: mla       r3, r1, r3, r2
0e072424: ldrb      r3, [r3, #0x1b]
0e072426: b         #0xe07219a    ; -> 0xe07219a

; loc_0e072428
0e072428: ldrb      r2, [r4, #6]
0e07242a: cmp       r2, #0
0e07242c: beq.w     #0xe072086    ; -> 0xe072086
0e072430: movs      r1, #0xe9
0e072432: ldr       r3, [pc, #0x50]
0e072434: subs      r2, #1
0e072436: mla       r3, r1, r2, r3
0e07243a: ldrb      r2, [r4, #7]
0e07243c: strb      r2, [r3, #0x19]
0e07243e: ldrb      r2, [r4, #8]
0e072440: strb      r2, [r3, #0x1a]
0e072442: b         #0xe0720e8    ; -> 0xe0720e8

; loc_0e072444
0e072444: ldrb      r2, [r4, #6]
0e072446: cmp       r2, #0
0e072448: beq.w     #0xe072086    ; -> 0xe072086
0e07244c: movs      r1, #0xe9
0e07244e: ldr       r3, [pc, #0x34]
0e072450: subs      r2, #1
0e072452: mla       r3, r1, r2, r3
0e072456: ldrb      r2, [r3, #0x19]
0e072458: ldrb      r3, [r3, #0x1a]
0e07245a: strb      r2, [r4, #7]
0e07245c: b         #0xe072328    ; -> 0xe072328

; loc_0e07245e
0e07245e: ldrb      r2, [r4, #3]
0e072460: ldr       r1, [pc, #0x2c]
0e072462: ldr       r0, [pc, #0x34]
0e072464: b         #0xe07211c    ; -> 0xe07211c

; loc_0e072466
0e072466: ldr       r5, [pc, #0x30]
0e072468: ldr       r2, [pc, #0x24]
0e07246a: add.w     r6, r5, #0x20

; loc_0e07246e
0e07246e: mov       r3, r5
0e072470: ldm       r3!, {r0, r1}
0e072472: cmp       r3, r6
0e072474: str       r0, [r2]
0e072476: str       r1, [r2, #4]
0e072478: mov       r5, r3
0e07247a: add.w     r2, r2, #8
0e07247e: bne       #0xe07246e    ; -> 0xe07246e
0e072480: movs      r3, #0x20
0e072482: b         #0xe072094    ; -> 0xe072094
```

## `0xe0721a0` — profile_select

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0721a0`–`0xe0722ac`（268 B）；search_limit=`0xe07249c`；指令 28 条 / 60 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0721a0: ldrb      r3, [r4, #6]
0e0721a2: ldr       r4, [pc, #0xec]
0e0721a4: subs      r2, r3, #1
0e0721a6: ldrb      r1, [r4, #4]
0e0721a8: cmp       r1, r2
0e0721aa: beq       #0xe0721c4    ; -> 0xe0721c4
0e0721ac: cmp       r3, #3
0e0721ae: it        hs
0e0721b0: movs      r3, #3
0e0721b2: movs      r0, #8
0e0721b4: subs      r3, #1
0e0721b6: movs      r1, #0
0e0721b8: strb      r3, [r4, #4]
0e0721ba: bl        #0xe0737f4    ; -> known_save_common_software_selector_prefix
0e0721be: movs      r0, #3
0e0721c0: bl        #0xe070b80    ; -> profile_apply_defer

; loc_0e0721c4
0e0721c4: movs      r2, #1
0e0721c6: movs      r1, #0
0e0721c8: ldr       r3, [pc, #0xdc]
0e0721ca: strb      r2, [r3, #9]
0e0721cc: str       r1, [r3]
0e0721ce: strh      r1, [r3, #4]
0e0721d0: strb      r2, [r3, #7]
0e0721d2: ldrb      r2, [r4, #4]
0e0721d4: adds      r2, #1
0e0721d6: uxtb      r2, r2
0e0721d8: strb      r2, [r3, #6]
0e0721da: pop       {r4, r5, r6, pc}
```

## `0xe07249c` — ordinary_control_boundary

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe07249c`–`0xe072588`（236 B）；search_limit=`0xe0728c4`；指令 83 条 / 208 B
- 调用 11 条；返回点 0 个；尾转移 0 条；跳转表 1 个
- 跳转表：
  - `0xe0724ca` tbb bound=4 cases=5 table=`0xe0724ce`–`0xe0724d3`

```asm
; ENTRY
0e07249c: push      {r4, r5, r6, lr}
0e07249e: ldr       r6, [pc, #0xd4]
0e0724a0: ldr       r4, [pc, #0xd4]
0e0724a2: sub       sp, #0x48

; loc_0e0724a4
0e0724a4: mov.w     r2, #-1
0e0724a8: mov.w     r3, #-1
0e0724ac: ldr       r0, [pc, #0xcc]
0e0724ae: bl        #0xe07d7b8    ; -> 0xe07d7b8
0e0724b2: mov.w     r3, #-1
0e0724b6: mov.w     r2, #-1
0e0724ba: mov       r0, r6
0e0724bc: bl        #0xe07d55c    ; -> ordinary_USB_mutex_lock
0e0724c0: movs      r3, #0xa0
0e0724c2: strb      r3, [r4]
0e0724c4: ldrb      r3, [r4, #4]
0e0724c6: cmp       r3, #4
0e0724c8: bhi       #0xe0724fa    ; -> 0xe0724fa
0e0724ca: tbb       [pc, r3]

; loc_0e0724d4
0e0724d4: bl        #0xe071fe8    ; -> Group-0 ordinary configuration subset only

; loc_0e0724d8
0e0724d8: ldrb      r3, [r4]
0e0724da: cmp       r3, #0xa0
0e0724dc: bne       #0xe0724fe    ; -> 0xe0724fe
0e0724de: movs      r3, #0xa1
0e0724e0: b         #0xe0724fc    ; -> 0xe0724fc

; loc_0e0724e2
0e0724e2: bl        #0xe070c70    ; -> Group-1 ordinary configuration subset only
0e0724e6: b         #0xe0724d8    ; -> 0xe0724d8

; loc_0e0724e8
0e0724e8: bl        #0xe071ba8    ; -> 0xe071ba8
0e0724ec: b         #0xe0724d8    ; -> 0xe0724d8

; loc_0e0724ee
0e0724ee: bl        #0xe071a28    ; -> 0xe071a28
0e0724f2: b         #0xe0724d8    ; -> 0xe0724d8

; loc_0e0724f4
0e0724f4: bl        #0xe071dd0    ; -> 0xe071dd0
0e0724f8: b         #0xe0724d8    ; -> 0xe0724d8

; loc_0e0724fa
0e0724fa: movs      r3, #0xa3

; loc_0e0724fc
0e0724fc: strb      r3, [r4]

; loc_0e0724fe
0e0724fe: ldrb      r3, [r4, #2]
0e072500: cbz       r3, #0xe07256c    ; -> 0xe07256c
0e072502: ldr       r3, [pc, #0x7c]
0e072504: ldrb      r3, [r3]
0e072506: cbnz      r3, #0xe07254a    ; -> 0xe07254a
0e072508: ldrb      r3, [r4]
0e07250a: cmp       r3, #0xa2
0e07250c: bne       #0xe072558    ; -> 0xe072558
0e07250e: ldrb      r3, [r4, #4]
0e072510: cmp       r3, #4
0e072512: bne       #0xe072558    ; -> 0xe072558
0e072514: ldrb      r3, [r4, #5]
0e072516: cmp       r3, #0x81
0e072518: bne       #0xe072558    ; -> 0xe072558
0e07251a: movs      r5, #8
0e07251c: ldr       r3, [pc, #0x58]
0e07251e: ldm       r3!, {r0, r1}
0e072520: str.w     r0, [sp, #6]
0e072524: str.w     r1, [sp, #0xa]

; loc_0e072528
0e072528: strb.w    r5, [sp, #4]
0e07252c: movs      r5, #0x32

; loc_0e07252e
0e07252e: movs      r0, #5
0e072530: add       r1, sp, #4
0e072532: bl        #0xe088808    ; -> radio_dispatch_boundary
0e072536: cmp       r0, #1
0e072538: beq       #0xe07254a    ; -> 0xe07254a
0e07253a: movs      r0, #0x3f
0e07253c: movs      r1, #0
0e07253e: subs      r5, #1
0e072540: bl        #0xe07e2c0    ; -> 0xe07e2c0
0e072544: ands      r5, r5, #0xff
0e072548: bne       #0xe07252e    ; -> 0xe07252e

; loc_0e07254a
0e07254a: movs      r2, #0
0e07254c: ldr       r3, [pc, #0x34]
0e07254e: strb      r2, [r3]

; loc_0e072550
0e072550: mov       r0, r6
0e072552: bl        #0xe07d64c    ; -> ordinary_USB_mutex_unlock
0e072556: b         #0xe0724a4    ; -> 0xe0724a4

; loc_0e072558
0e072558: ldrb      r5, [r4, #3]
0e07255a: mov       r1, r4
0e07255c: adds      r5, #6
0e07255e: mov       r2, r5
0e072560: add.w     r0, sp, #6
0e072564: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e072568: uxtb      r5, r5
0e07256a: b         #0xe072528    ; -> 0xe072528

; loc_0e07256c
0e07256c: ldr       r2, [pc, #0x14]
0e07256e: strb      r3, [r2]
0e072570: b         #0xe072550    ; -> 0xe072550
```

## `0xe0728c4` — ordinary_mode_initializer_selection_prefix

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0728c4`–`0xe0729b0`（236 B）；search_limit=`0xe072a20`；指令 85 条 / 206 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`mode4_init`、`ordinary_mode_initializer_selection_prefix`

```asm
; ENTRY
0e0728c4: push      {r3, r4, r5, lr}
0e0728c6: movs      r3, #0
0e0728c8: ldr       r2, [pc, #0xc8]
0e0728ca: cmp       r0, #1
0e0728cc: strb      r3, [r2]
0e0728ce: ldr       r2, [pc, #0xc8]
0e0728d0: mov       r5, r0
0e0728d2: strb      r3, [r2]
0e0728d4: bne       #0xe0728de    ; -> 0xe0728de

; loc_0e0728d6
0e0728d6: ldr       r3, [pc, #0xc4]
0e0728d8: strb      r5, [r3]

; loc_0e0728da
0e0728da: movs      r0, #1

; loc_0e0728dc
0e0728dc: pop       {r3, r4, r5, pc}

; loc_0e0728de
0e0728de: cmp       r0, #2
0e0728e0: beq       #0xe0728d6    ; -> 0xe0728d6
0e0728e2: cmp       r0, #4
0e0728e4: bne       #0xe0728da    ; -> 0xe0728da
0e0728e6: ldr       r3, [pc, #0xb4]
0e0728e8: ldr       r4, [pc, #0xb4]
0e0728ea: strb      r0, [r3]
0e0728ec: ldr       r3, [pc, #0xb4]
0e0728ee: str       r3, [r4, #4]
0e0728f0: ldr.w     r3, [r3, #3]
0e0728f4: cbnz      r3, #0xe0728fc    ; -> 0xe0728fc
0e0728f6: mov       r0, r3
0e0728f8: str       r3, [r4, #4]
0e0728fa: b         #0xe0728dc    ; -> 0xe0728dc

; loc_0e0728fc
0e0728fc: ldr       r0, [pc, #0xa8]
0e0728fe: blx       r3
0e072900: cmp       r0, #1
0e072902: bne       #0xe0728da    ; -> 0xe0728da
0e072904: strb      r5, [r4]
0e072906: bl        #0xe068c18    ; -> ordinary_DPI_apply
0e07290a: ldr       r3, [r4, #4]
0e07290c: ldr.w     r2, [r3, #0x17]
0e072910: cbz       r2, #0xe072922    ; -> 0xe072922
0e072912: movs      r0, #0xe9
0e072914: ldr       r3, [pc, #0x94]
0e072916: ldrb      r1, [r3, #4]
0e072918: mla       r3, r0, r1, r3
0e07291c: ldrb.w    r0, [r3, #0x56]
0e072920: blx       r2

; loc_0e072922
0e072922: ldr       r3, [r4, #4]
0e072924: ldr.w     r2, [r3, #0x1b]
0e072928: cbz       r2, #0xe07293a    ; -> 0xe07293a
0e07292a: movs      r0, #0xe9
0e07292c: ldr       r3, [pc, #0x7c]
0e07292e: ldrb      r1, [r3, #4]
0e072930: mla       r3, r0, r1, r3
0e072934: ldrb.w    r0, [r3, #0x5b]
0e072938: blx       r2

; loc_0e07293a
0e07293a: ldr       r3, [r4, #4]
0e07293c: ldr.w     r2, [r3, #0x23]
0e072940: cbz       r2, #0xe072952    ; -> 0xe072952
0e072942: movs      r0, #0xe9
0e072944: ldr       r3, [pc, #0x64]
0e072946: ldrb      r1, [r3, #4]
0e072948: mla       r3, r0, r1, r3
0e07294c: ldrb.w    r0, [r3, #0x58]
0e072950: blx       r2

; loc_0e072952
0e072952: ldr       r3, [r4, #4]
0e072954: ldr.w     r2, [r3, #0x27]
0e072958: cbz       r2, #0xe07296a    ; -> 0xe07296a
0e07295a: movs      r0, #0xe9
0e07295c: ldr       r3, [pc, #0x4c]
0e07295e: ldrb      r1, [r3, #4]
0e072960: mla       r3, r0, r1, r3
0e072964: ldrb.w    r0, [r3, #0x5c]
0e072968: blx       r2

; loc_0e07296a
0e07296a: ldr       r3, [r4, #4]
0e07296c: ldr.w     r2, [r3, #0x1f]
0e072970: cbz       r2, #0xe072982    ; -> 0xe072982
0e072972: movs      r0, #0xe9
0e072974: ldr       r3, [pc, #0x34]
0e072976: ldrb      r1, [r3, #4]
0e072978: mla       r3, r0, r1, r3
0e07297c: ldrb.w    r0, [r3, #0x57]
0e072980: blx       r2

; loc_0e072982
0e072982: ldr       r3, [r4, #4]
0e072984: ldr.w     r3, [r3, #0x2b]
0e072988: cmp       r3, #0
0e07298a: beq       #0xe0728da    ; -> 0xe0728da
0e07298c: movs      r0, #0
0e07298e: blx       r3
0e072990: b         #0xe0728da    ; -> 0xe0728da
```

## `0xe072a20` — ordinary_rebind_selection_prefix

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe072a20`–`0xe072a64`（68 B）；search_limit=`0xe072a7c`；指令 21 条 / 44 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`mode4_reapply`、`ordinary_mode4_rebind_wrapper`、`ordinary_rebind_selection_prefix`

```asm
; ENTRY
0e072a20: push      {r3, r4, r5, lr}
0e072a22: movs      r3, #0
0e072a24: ldr       r2, [pc, #0x24]
0e072a26: cmp       r0, #4
0e072a28: strb      r3, [r2]
0e072a2a: ldr       r2, [pc, #0x24]
0e072a2c: mov       r4, r0
0e072a2e: strb      r3, [r2]
0e072a30: bne       #0xe072a48    ; -> 0xe072a48
0e072a32: ldr       r3, [pc, #0x20]
0e072a34: ldr       r5, [pc, #0x20]
0e072a36: strb      r0, [r3]
0e072a38: ldr       r3, [pc, #0x20]
0e072a3a: str       r3, [r5, #4]
0e072a3c: ldr.w     r3, [r3, #0x4b]
0e072a40: cbz       r3, #0xe072a48    ; -> 0xe072a48
0e072a42: ldr       r0, [pc, #0x1c]
0e072a44: blx       r3
0e072a46: strb      r4, [r5]

; loc_0e072a48
0e072a48: movs      r0, #1
0e072a4a: pop       {r3, r4, r5, pc}
```

## `0xe072a7c` — ordinary_report_selector_descriptor_gate

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe072a7c`–`0xe072c60`（484 B）；search_limit=`0xe072c60`；指令 175 条 / 442 B
- 调用 19 条；返回点 1 个；尾转移 1 条；跳转表 0 个
- 历史别名：`motion_selector`、`ordinary_mode4_report_selector`、`ordinary_report_selector_descriptor_gate`

```asm
; ENTRY
0e072a7c: push.w    {r4, r5, r6, r7, r8, lr}
0e072a80: ldr       r2, [pc, #0x1b4]
0e072a82: ldr       r1, [pc, #0x1b8]
0e072a84: ldrb      r3, [r2]
0e072a86: ldrb      r1, [r1]
0e072a88: adds      r3, #1
0e072a8a: uxtb      r3, r3
0e072a8c: cmp       r3, r1
0e072a8e: sub       sp, #0x48
0e072a90: strb      r3, [r2]
0e072a92: blo       #0xe072b22    ; -> 0xe072b22
0e072a94: cmp       r1, #0
0e072a96: beq       #0xe072b22    ; -> 0xe072b22
0e072a98: movs      r3, #0
0e072a9a: strb      r3, [r2]
0e072a9c: ldr       r3, [pc, #0x1a0]
0e072a9e: ldr       r3, [r3, #4]
0e072aa0: cbz       r3, #0xe072ab0    ; -> 0xe072ab0
0e072aa2: ldr.w     r3, [r3, #0x43]
0e072aa6: cbz       r3, #0xe072ab0    ; -> 0xe072ab0
0e072aa8: add       sp, #0x48
0e072aaa: pop.w     {r4, r5, r6, r7, r8, lr}
0e072aae: bx        r3

; loc_0e072ab0
0e072ab0: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e072ab4: cmp       r0, #0
0e072ab6: bne       #0xe072b4a    ; -> 0xe072b4a
0e072ab8: ldr       r3, [pc, #0x188]
0e072aba: ldr       r6, [pc, #0x18c]
0e072abc: strb      r0, [r3]
0e072abe: strb      r0, [r3, #1]
0e072ac0: strb      r0, [r3, #2]
0e072ac2: strb      r0, [r3, #3]
0e072ac4: strb      r0, [r3, #4]
0e072ac6: strb      r0, [r3, #5]
0e072ac8: strb      r0, [r3, #6]
0e072aca: strb      r0, [r3, #7]
0e072acc: ldr       r0, [pc, #0x17c]
0e072ace: bl        #0xe080526    ; -> 0xe080526
0e072ad2: tst.w     r0, #2
0e072ad6: ldr       r7, [pc, #0x178]
0e072ad8: beq       #0xe072b28    ; -> 0xe072b28

; loc_0e072ada
0e072ada: movs      r4, #1
0e072adc: ldr       r2, [pc, #0x174]
0e072ade: ldr       r1, [pc, #0x178]
0e072ae0: ldrb      r2, [r2]
0e072ae2: ldrb      r1, [r1]
0e072ae4: add       r2, r1
0e072ae6: strb      r2, [r3, #1]
0e072ae8: ldrsh.w   r2, [r6]

; loc_0e072aec
0e072aec: strh      r2, [r3, #2]
0e072aee: ldrh      r2, [r7]
0e072af0: movs      r0, #3
0e072af2: strh      r2, [r3, #4]
0e072af4: ldr       r1, [pc, #0x14c]
0e072af6: movs      r2, #8
0e072af8: bl        #0xe06df88    ; -> source_publish
0e072afc: cbz       r0, #0xe072b22    ; -> 0xe072b22
0e072afe: movs      r5, #0
0e072b00: strh      r5, [r7]
0e072b02: strh      r5, [r6]
0e072b04: cbz       r4, #0xe072b22    ; -> 0xe072b22
0e072b06: ldr       r3, [pc, #0x14c]
0e072b08: mvn       r1, #2
0e072b0c: ldr       r0, [pc, #0x13c]
0e072b0e: strb      r5, [r3]
0e072b10: bl        #0xe08052c    ; -> 0xe08052c
0e072b14: mvn       r1, #0x10
0e072b18: ldr       r0, [pc, #0x140]
0e072b1a: bl        #0xe08052c    ; -> 0xe08052c
0e072b1e: ldr       r3, [pc, #0x138]
0e072b20: strb      r5, [r3]

; loc_0e072b22
0e072b22: add       sp, #0x48
0e072b24: pop.w     {r4, r5, r6, r7, r8, pc}

; loc_0e072b28
0e072b28: ldr       r0, [pc, #0x130]
0e072b2a: bl        #0xe080526    ; -> 0xe080526
0e072b2e: ands      r4, r0, #0x10
0e072b32: bne       #0xe072ada    ; -> 0xe072ada
0e072b34: ldrsh.w   r2, [r6]
0e072b38: ldrsh.w   r1, [r7]
0e072b3c: strb      r4, [r3, #1]
0e072b3e: cmp       r2, #0
0e072b40: bne       #0xe072aec    ; -> 0xe072aec
0e072b42: cmp       r1, #0
0e072b44: beq       #0xe072b22    ; -> 0xe072b22
0e072b46: mov       r4, r2
0e072b48: b         #0xe072aec    ; -> 0xe072aec

; loc_0e072b4a
0e072b4a: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e072b4e: cmp       r0, #1
0e072b50: bne       #0xe072b22    ; -> 0xe072b22
0e072b52: bl        #0xe088848    ; -> 0xe088848
0e072b56: cmp       r0, #7
0e072b58: ldr       r5, [pc, #0xec]
0e072b5a: ldr       r4, [pc, #0xf4]
0e072b5c: bne       #0xe072b9e    ; -> 0xe072b9e
0e072b5e: movs      r3, #0
0e072b60: ldr       r0, [pc, #0xe8]
0e072b62: strh      r3, [r4]
0e072b64: strh      r3, [r5]
0e072b66: bl        #0xe080526    ; -> 0xe080526
0e072b6a: lsls      r0, r0, #0x1e
0e072b6c: bpl       #0xe072b92    ; -> 0xe072b92

; loc_0e072b6e
0e072b6e: movs      r3, #0
0e072b70: ldr       r2, [pc, #0xe0]
0e072b72: mvn       r1, #0x10
0e072b76: strb      r3, [r2]
0e072b78: ldr       r2, [pc, #0xdc]
0e072b7a: ldr       r0, [pc, #0xe0]
0e072b7c: strb      r3, [r2]
0e072b7e: bl        #0xe08052c    ; -> 0xe08052c
0e072b82: mvn       r1, #2
0e072b86: ldr       r0, [pc, #0xc4]
0e072b88: add       sp, #0x48
0e072b8a: pop.w     {r4, r5, r6, r7, r8, lr}
0e072b8e: b.w       #0xe08052c    ; -> 0xe08052c

; loc_0e072b92
0e072b92: ldr       r0, [pc, #0xc8]
0e072b94: bl        #0xe080526    ; -> 0xe080526
0e072b98: lsls      r1, r0, #0x1b
0e072b9a: bmi       #0xe072b6e    ; -> 0xe072b6e
0e072b9c: b         #0xe072b22    ; -> 0xe072b22

; loc_0e072b9e
0e072b9e: ldr       r0, [pc, #0xac]
0e072ba0: bl        #0xe080526    ; -> 0xe080526
0e072ba4: lsls      r2, r0, #0x1e
0e072ba6: bmi       #0xe072be6    ; -> 0xe072be6
0e072ba8: ldr       r0, [pc, #0xb0]
0e072baa: bl        #0xe080526    ; -> 0xe080526
0e072bae: lsls      r3, r0, #0x1b
0e072bb0: bmi       #0xe072be6    ; -> 0xe072be6

; loc_0e072bb2
0e072bb2: ldrsh.w   r3, [r5]
0e072bb6: ldrsh.w   r2, [r4]
0e072bba: cbnz      r3, #0xe072bc2    ; -> 0xe072bc2
0e072bbc: cmp       r2, #0
0e072bbe: beq       #0xe072b22    ; -> 0xe072b22

; loc_0e072bc0
0e072bc0: movs      r3, #0

; loc_0e072bc2
0e072bc2: strh.w    r3, [sp, #8]
0e072bc6: ldrh      r3, [r4]
0e072bc8: add       r1, sp, #4
0e072bca: movs      r0, #9
0e072bcc: strh.w    r3, [sp, #0xa]
0e072bd0: bl        #0xe088808    ; -> radio_dispatch_boundary
0e072bd4: movs      r1, #1
0e072bd6: bl        #0xe06ec84    ; -> 0xe06ec84
0e072bda: cmp       r0, #1
0e072bdc: ittt      eq
0e072bde: movs      r3, #0
0e072be0: strh      r3, [r4]
0e072be2: strh      r3, [r5]
0e072be4: b         #0xe072c30    ; -> 0xe072c30

; loc_0e072be6
0e072be6: ldr.w     r8, [pc, #0x6c]
0e072bea: ldr       r6, [pc, #0x6c]
0e072bec: ldrb.w    r3, [r8]
0e072bf0: ldrb      r2, [r6]
0e072bf2: movs      r0, #8
0e072bf4: add       r3, r2
0e072bf6: add       r1, sp, #4
0e072bf8: strb.w    r3, [sp, #7]
0e072bfc: bl        #0xe088808    ; -> radio_dispatch_boundary
0e072c00: cmp       r0, #1
0e072c02: bne       #0xe072bb2    ; -> 0xe072bb2
0e072c04: movs      r7, #0
0e072c06: mvn       r1, #2
0e072c0a: ldr       r0, [pc, #0x40]
0e072c0c: strb.w    r7, [r8]
0e072c10: bl        #0xe08052c    ; -> 0xe08052c
0e072c14: mvn       r1, #0x10
0e072c18: ldr       r0, [pc, #0x40]
0e072c1a: strb      r7, [r6]
0e072c1c: bl        #0xe08052c    ; -> 0xe08052c
0e072c20: ldrsh.w   r3, [r5]
0e072c24: cmp       r3, #0
0e072c26: bne       #0xe072bc2    ; -> 0xe072bc2
0e072c28: ldrsh.w   r3, [r4]
0e072c2c: cmp       r3, #0
0e072c2e: bne       #0xe072bc0    ; -> 0xe072bc0

; loc_0e072c30
0e072c30: bl        #0xe06d678    ; -> ordinary_sleep_refresh_software_guard
0e072c34: b         #0xe072b22    ; -> 0xe072b22
```

## `0xe072c60` — axis_scale

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe072c60`–`0xe072d64`（260 B）；search_limit=`0xe072d64`；指令 79 条 / 226 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e072c60: push.w    {r4, r5, r6, r7, r8, sb, sl, lr}
0e072c64: mov       r7, r3
0e072c66: ldr       r3, [pc, #0xdc]
0e072c68: mov       r4, r1
0e072c6a: ldrb      r3, [r3]
0e072c6c: mov       r5, r2
0e072c6e: cmp       r3, #0
0e072c70: beq       #0xe072d3e    ; -> 0xe072d3e
0e072c72: ldr       r3, [pc, #0xd4]
0e072c74: ldr.w     sb, [r3]
0e072c78: cmp.w     sb, #0
0e072c7c: beq       #0xe072cba    ; -> 0xe072cba
0e072c7e: mov.w     sl, #0
0e072c82: ldr       r3, [pc, #0xc8]
0e072c84: asrs      r2, r0, #0x1f
0e072c86: ldr       r3, [r3]
0e072c88: ldr       r6, [pc, #0xc4]
0e072c8a: umull     r0, r1, r3, r0
0e072c8e: mla       r1, r3, r2, r1
0e072c92: ldr.w     ip, [r6]
0e072c96: mov       r3, sl
0e072c98: adds.w    r8, r0, ip
0e072c9c: adc.w     r1, r1, ip, asr #31
0e072ca0: mov       r2, sb
0e072ca2: mov       r0, r8
0e072ca4: bl        #0xe068208    ; -> signed_divide64
0e072ca8: cmp.w     r0, #0x8000
0e072cac: sbcs      r3, r1, #0
0e072cb0: blt       #0xe072d06    ; -> 0xe072d06
0e072cb2: movw      r0, #0x7fff
0e072cb6: str.w     sl, [r6]

; loc_0e072cba
0e072cba: ldr       r3, [pc, #0x98]
0e072cbc: strh      r0, [r5]
0e072cbe: ldr.w     r8, [r3]
0e072cc2: cmp.w     r8, #0
0e072cc6: beq       #0xe072d00    ; -> 0xe072d00
0e072cc8: mov.w     sb, #0
0e072ccc: ldr       r3, [pc, #0x88]
0e072cce: asrs      r2, r4, #0x1f
0e072cd0: ldr       r3, [r3]
0e072cd2: ldr       r6, [pc, #0x88]
0e072cd4: umull     r5, r4, r3, r4
0e072cd8: mla       r4, r3, r2, r4
0e072cdc: ldr       r1, [r6]
0e072cde: mov       r3, sb
0e072ce0: adds      r5, r5, r1
0e072ce2: adc.w     r1, r4, r1, asr #31
0e072ce6: mov       r2, r8
0e072ce8: mov       r0, r5
0e072cea: bl        #0xe068208    ; -> signed_divide64
0e072cee: cmp.w     r0, #0x8000
0e072cf2: sbcs      r3, r1, #0
0e072cf6: blt       #0xe072d22    ; -> 0xe072d22
0e072cf8: movw      r4, #0x7fff
0e072cfc: str.w     sb, [r6]

; loc_0e072d00
0e072d00: strh      r4, [r7]
0e072d02: pop.w     {r4, r5, r6, r7, r8, sb, sl, pc}

; loc_0e072d06
0e072d06: cmn.w     r0, #0x8000
0e072d0a: sbcs      r1, r1, #-1
0e072d0e: iteet     ge
0e072d10: mls       r3, sb, r0, r8
0e072d14: ldr       r0, [pc, #0x48]
0e072d16: str.w     sl, [r6]
0e072d1a: str       r3, [r6]
0e072d1c: it        ge
0e072d1e: sxth      r0, r0
0e072d20: b         #0xe072cba    ; -> 0xe072cba

; loc_0e072d22
0e072d22: cmn.w     r0, #0x8000
0e072d26: sbcs      r1, r1, #-1
0e072d2a: iteet     ge
0e072d2c: mls       r5, r8, r0, r5
0e072d30: ldr       r4, [pc, #0x2c]
0e072d32: str.w     sb, [r6]
0e072d36: str       r5, [r6]
0e072d38: it        ge
0e072d3a: sxth      r4, r0
0e072d3c: b         #0xe072d00    ; -> 0xe072d00

; loc_0e072d3e
0e072d3e: strh      r0, [r2]
0e072d40: b         #0xe072d00    ; -> 0xe072d00
```

## `0xe072d64` — existing normal callback aggregate counters and motion-valid gate

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe072d64`–`0xe0730bc`（856 B）；search_limit=`0xe0730bc`；指令 289 条 / 762 B
- 调用 26 条；返回点 0 个；尾转移 2 条；跳转表 0 个
- 历史别名：`motion_callback`、`existing normal callback aggregate counters and motion-valid gate`

```asm
; ENTRY
0e072d64: push.w    {r4, r5, r6, r7, r8, lr}
0e072d68: ldr       r2, [pc, #0x244]
0e072d6a: mov       r5, r0
0e072d6c: ldrh      r3, [r2]
0e072d6e: sub       sp, #0x58
0e072d70: adds      r3, #1
0e072d72: uxth      r3, r3
0e072d74: strh      r3, [r2]
0e072d76: ldrb      r3, [r0]
0e072d78: cmp       r3, #0
0e072d7a: beq.w     #0xe072e80    ; -> 0xe072e80
0e072d7e: ldrh      r3, [r2, #2]
0e072d80: ldr       r7, [pc, #0x230]
0e072d82: adds      r3, #1
0e072d84: uxth      r3, r3
0e072d86: strh      r3, [r2, #2]
0e072d88: ldrh      r3, [r0, #2]
0e072d8a: strh.w    r3, [sp, #0xe]
0e072d8e: ldrh      r3, [r0, #4]
0e072d90: strh.w    r3, [sp, #0x10]
0e072d94: bl        #0xe068c0c    ; -> motion_flag
0e072d98: cbz       r0, #0xe072db0    ; -> 0xe072db0
0e072d9a: add       r3, sp, #0x10
0e072d9c: str       r3, [sp]
0e072d9e: ldrsh.w   r2, [sp, #0x10]
0e072da2: ldrsh.w   r1, [sp, #0xe]
0e072da6: ldrb      r0, [r7, #4]
0e072da8: add.w     r3, sp, #0xe
0e072dac: bl        #0xe069228    ; -> history_transform

; loc_0e072db0
0e072db0: ldrsh.w   r1, [sp, #0x10]
0e072db4: ldrsh.w   r0, [sp, #0xe]
0e072db8: add       r3, sp, #0x14
0e072dba: add.w     r2, sp, #0x12
0e072dbe: strh.w    r1, [sp, #0x14]
0e072dc2: strh.w    r0, [sp, #0x12]
0e072dc6: bl        #0xe072c60    ; -> axis_scale
0e072dca: movs      r2, #0xe9
0e072dcc: ldrb      r3, [r7, #4]
0e072dce: ldrsh.w   r4, [sp, #0x12]
0e072dd2: mla       r7, r2, r3, r7
0e072dd6: ldr       r2, [pc, #0x1e0]
0e072dd8: ldrsb.w   r3, [r7, #0x5f]
0e072ddc: ldrsb.w   r1, [r2]
0e072de0: ldrsh.w   r6, [sp, #0x14]
0e072de4: cmp       r1, r3
0e072de6: strh.w    r4, [sp, #0xe]
0e072dea: strh.w    r6, [sp, #0x10]
0e072dee: beq       #0xe072e00    ; -> 0xe072e00
0e072df0: movs      r1, #0
0e072df2: strb      r3, [r2]
0e072df4: ldr       r2, [pc, #0x1c4]
0e072df6: str       r1, [r2]
0e072df8: ldr       r1, [pc, #0x1c4]
0e072dfa: add.w     r2, r3, #0xa
0e072dfe: str       r2, [r1]

; loc_0e072e00
0e072e00: cbz       r3, #0xe072e4c    ; -> 0xe072e4c
0e072e02: ldr       r3, [pc, #0x1bc]
0e072e04: asrs      r2, r4, #0x1f
0e072e06: ldr       r3, [r3]
0e072e08: ldr       r7, [pc, #0x1b0]
0e072e0a: umull     r4, r8, r3, r4
0e072e0e: mla       r8, r3, r2, r8
0e072e12: ldr       r3, [r7]
0e072e14: movs      r2, #0xa
0e072e16: adds      r4, r4, r3
0e072e18: adc.w     r8, r8, r3, asr #31
0e072e1c: mov       r0, r4
0e072e1e: movs      r3, #0
0e072e20: mov       r1, r8
0e072e22: bl        #0xe068208    ; -> signed_divide64
0e072e26: cmp.w     r4, #0x50000
0e072e2a: sbcs      r3, r8, #0
0e072e2e: bge       #0xe072ec2    ; -> 0xe072ec2
0e072e30: ldr       r3, [pc, #0x190]
0e072e32: cmp       r4, r3
0e072e34: mov.w     r3, #-1
0e072e38: sbcs.w    r3, r8, r3
0e072e3c: blt       #0xe072eca    ; -> 0xe072eca
0e072e3e: movs      r3, #0xa
0e072e40: mls       r4, r3, r0, r4
0e072e44: sxth      r0, r0

; loc_0e072e46
0e072e46: str       r4, [r7]
0e072e48: strh.w    r0, [sp, #0xe]

; loc_0e072e4c
0e072e4c: ldr       r2, [pc, #0x178]
0e072e4e: ldrsh.w   r1, [sp, #0xe]
0e072e52: ldrsh.w   r3, [r2]
0e072e56: add       r3, r1
0e072e58: cmp.w     r3, #0x8000
0e072e5c: bge       #0xe072ed0    ; -> 0xe072ed0
0e072e5e: cmn.w     r3, #0x8000
0e072e62: blt       #0xe072ed6    ; -> 0xe072ed6
0e072e64: sxth      r3, r3

; loc_0e072e66
0e072e66: strh      r3, [r2]
0e072e68: ldr       r2, [pc, #0x160]
0e072e6a: ldrsh.w   r3, [r2]
0e072e6e: add       r3, r6
0e072e70: cmp.w     r3, #0x8000
0e072e74: bge       #0xe072eda    ; -> 0xe072eda
0e072e76: cmn.w     r3, #0x8000
0e072e7a: blt       #0xe072ee0    ; -> 0xe072ee0
0e072e7c: sxth      r3, r3

; loc_0e072e7e
0e072e7e: strh      r3, [r2]

; loc_0e072e80
0e072e80: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e072e84: cmp       r0, #1
0e072e86: bne.w     #0xe072fec    ; -> 0xe072fec
0e072e8a: bl        #0xe088848    ; -> 0xe088848
0e072e8e: cmp       r0, #7
0e072e90: ldr       r6, [pc, #0x134]
0e072e92: ldr       r7, [pc, #0x138]
0e072e94: bne       #0xe072f00    ; -> 0xe072f00
0e072e96: movs      r3, #0
0e072e98: ldr       r0, [pc, #0x134]
0e072e9a: strh      r3, [r7]
0e072e9c: strh      r3, [r6]
0e072e9e: bl        #0xe080526    ; -> 0xe080526
0e072ea2: lsls      r4, r0, #0x1e
0e072ea4: bpl       #0xe072ee4    ; -> 0xe072ee4

; loc_0e072ea6
0e072ea6: movs      r2, #0
0e072ea8: ldr       r3, [pc, #0x128]
0e072eaa: mvn       r1, #2
0e072eae: ldr       r0, [pc, #0x120]
0e072eb0: strb      r2, [r3]
0e072eb2: bl        #0xe08052c    ; -> 0xe08052c

; loc_0e072eb6
0e072eb6: mvn       r1, #0x10
0e072eba: ldr       r0, [pc, #0x11c]
0e072ebc: bl        #0xe08052c    ; -> 0xe08052c
0e072ec0: b         #0xe072eee    ; -> 0xe072eee

; loc_0e072ec2
0e072ec2: movs      r4, #0
0e072ec4: movw      r0, #0x7fff
0e072ec8: b         #0xe072e46    ; -> 0xe072e46

; loc_0e072eca
0e072eca: movs      r4, #0
0e072ecc: ldr       r0, [pc, #0x10c]
0e072ece: b         #0xe072e46    ; -> 0xe072e46

; loc_0e072ed0
0e072ed0: movw      r3, #0x7fff
0e072ed4: b         #0xe072e66    ; -> 0xe072e66

; loc_0e072ed6
0e072ed6: ldr       r3, [pc, #0x104]
0e072ed8: b         #0xe072e66    ; -> 0xe072e66

; loc_0e072eda
0e072eda: movw      r3, #0x7fff
0e072ede: b         #0xe072e7e    ; -> 0xe072e7e

; loc_0e072ee0
0e072ee0: ldr       r3, [pc, #0xf8]
0e072ee2: b         #0xe072e7e    ; -> 0xe072e7e

; loc_0e072ee4
0e072ee4: ldr       r0, [pc, #0xf0]
0e072ee6: bl        #0xe080526    ; -> 0xe080526
0e072eea: lsls      r0, r0, #0x1b
0e072eec: bmi       #0xe072ea6    ; -> 0xe072ea6

; loc_0e072eee
0e072eee: ldrb      r3, [r5, #1]
0e072ef0: cmp       r3, #0
0e072ef2: beq.w     #0xe073092    ; -> 0xe073092
0e072ef6: add       sp, #0x58
0e072ef8: pop.w     {r4, r5, r6, r7, r8, lr}
0e072efc: b.w       #0xe06a0a4    ; -> post_status_a

; loc_0e072f00
0e072f00: ldrh      r4, [r6]
0e072f02: ldrh      r3, [r7]
0e072f04: orrs      r4, r3
0e072f06: sxth      r4, r4
0e072f08: cbz       r4, #0xe072f52    ; -> 0xe072f52
0e072f0a: ldr       r0, [pc, #0xcc]
0e072f0c: bl        #0xe080526    ; -> 0xe080526
0e072f10: lsls      r1, r0, #0x1a
0e072f12: bpl       #0xe072f32    ; -> 0xe072f32
0e072f14: mvn       r1, #0x20
0e072f18: ldr       r0, [pc, #0xbc]
0e072f1a: bl        #0xe08052c    ; -> 0xe08052c
0e072f1e: ldr       r2, [pc, #0xc0]
0e072f20: ldrh      r3, [r6]
0e072f22: ldrh      r2, [r2]
0e072f24: add       r3, r2
0e072f26: ldr       r2, [pc, #0xbc]
0e072f28: strh      r3, [r6]
0e072f2a: ldrh      r2, [r2]
0e072f2c: ldrh      r3, [r7]
0e072f2e: add       r3, r2
0e072f30: strh      r3, [r7]

; loc_0e072f32
0e072f32: ldrh      r3, [r6]
0e072f34: add       r1, sp, #0x14
0e072f36: strh.w    r3, [sp, #0x18]
0e072f3a: ldrh      r3, [r7]
0e072f3c: movs      r0, #9
0e072f3e: strh.w    r3, [sp, #0x1a]
0e072f42: bl        #0xe088808    ; -> radio_dispatch_boundary
0e072f46: movs      r1, #1
0e072f48: bl        #0xe06ec84    ; -> 0xe06ec84
0e072f4c: cmp       r0, #1
0e072f4e: beq       #0xe072f96    ; -> 0xe072f96

; loc_0e072f50
0e072f50: movs      r4, #1

; loc_0e072f52
0e072f52: ldr       r0, [pc, #0x7c]
0e072f54: bl        #0xe080526    ; -> 0xe080526
0e072f58: lsls      r2, r0, #0x1e
0e072f5a: bpl       #0xe072f9e    ; -> 0xe072f9e

; loc_0e072f5c
0e072f5c: ldr       r7, [pc, #0x74]
0e072f5e: ldr       r6, [pc, #0x88]
0e072f60: ldrb      r3, [r7]
0e072f62: ldrb      r2, [r6]
0e072f64: movs      r0, #8
0e072f66: add       r3, r2
0e072f68: add       r1, sp, #0x14
0e072f6a: strb.w    r3, [sp, #0x17]
0e072f6e: bl        #0xe088808    ; -> radio_dispatch_boundary
0e072f72: cmp       r0, #1
0e072f74: bne       #0xe072fa8    ; -> 0xe072fa8
0e072f76: movs      r3, #0
0e072f78: mvn       r1, #2
0e072f7c: ldr       r0, [pc, #0x50]
0e072f7e: strb      r3, [r7]
0e072f80: strb      r3, [r6]
0e072f82: bl        #0xe08052c    ; -> 0xe08052c
0e072f86: mvn       r1, #0x10
0e072f8a: ldr       r0, [pc, #0x4c]
0e072f8c: bl        #0xe08052c    ; -> 0xe08052c

; loc_0e072f90
0e072f90: bl        #0xe06d678    ; -> ordinary_sleep_refresh_software_guard
0e072f94: b         #0xe072eee    ; -> 0xe072eee

; loc_0e072f96
0e072f96: movs      r3, #0
0e072f98: strh      r3, [r7]
0e072f9a: strh      r3, [r6]
0e072f9c: b         #0xe072f50    ; -> 0xe072f50

; loc_0e072f9e
0e072f9e: ldr       r0, [pc, #0x38]
0e072fa0: bl        #0xe080526    ; -> 0xe080526
0e072fa4: lsls      r3, r0, #0x1b
0e072fa6: bmi       #0xe072f5c    ; -> 0xe072f5c

; loc_0e072fa8
0e072fa8: cmp       r4, #0
0e072faa: beq       #0xe072eee    ; -> 0xe072eee
0e072fac: b         #0xe072f90    ; -> 0xe072f90

; loc_0e072fec
0e072fec: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e072ff0: cmp       r0, #0
0e072ff2: bne.w     #0xe072eee    ; -> 0xe072eee
0e072ff6: ldr       r3, [pc, #0xa4]
0e072ff8: ldr       r7, [pc, #0xa4]
0e072ffa: strb      r0, [r3]
0e072ffc: strb      r0, [r3, #1]
0e072ffe: strb      r0, [r3, #2]
0e073000: strb      r0, [r3, #3]
0e073002: strb      r0, [r3, #4]
0e073004: strb      r0, [r3, #5]
0e073006: strb      r0, [r3, #6]
0e073008: strb      r0, [r3, #7]
0e07300a: ldr       r0, [pc, #0x98]
0e07300c: bl        #0xe080526    ; -> 0xe080526
0e073010: tst.w     r0, #2
0e073014: ldr.w     r8, [pc, #0x90]
0e073018: beq       #0xe07306e    ; -> 0xe07306e

; loc_0e07301a
0e07301a: movs      r4, #1
0e07301c: ldr       r2, [pc, #0x8c]
0e07301e: ldr       r1, [pc, #0x90]
0e073020: ldrb      r2, [r2]
0e073022: ldrb      r1, [r1]
0e073024: add       r2, r1
0e073026: strb      r2, [r3, #1]
0e073028: ldrsh.w   r2, [r7]

; loc_0e07302c
0e07302c: strh      r2, [r3, #2]
0e07302e: ldrh.w    r2, [r8]
0e073032: ldr       r0, [pc, #0x80]
0e073034: strh      r2, [r3, #4]
0e073036: bl        #0xe080526    ; -> 0xe080526
0e07303a: movs      r2, #8
0e07303c: strb      r0, [r3]
0e07303e: ldr       r1, [pc, #0x5c]
0e073040: movs      r0, #3
0e073042: bl        #0xe06df88    ; -> source_publish
0e073046: cmp       r0, #0
0e073048: beq.w     #0xe072eee    ; -> 0xe072eee
0e07304c: movs      r6, #0
0e07304e: strh.w    r6, [r8]
0e073052: strh      r6, [r7]
0e073054: cmp       r4, #0
0e073056: beq.w     #0xe072eee    ; -> 0xe072eee
0e07305a: ldr       r3, [pc, #0x50]
0e07305c: mvn       r1, #2
0e073060: ldr       r0, [pc, #0x40]
0e073062: strb      r6, [r3]
0e073064: bl        #0xe08052c    ; -> 0xe08052c
0e073068: ldr       r3, [pc, #0x44]
0e07306a: strb      r6, [r3]
0e07306c: b         #0xe072eb6    ; -> 0xe072eb6

; loc_0e07306e
0e07306e: ldr       r0, [pc, #0x48]
0e073070: bl        #0xe080526    ; -> 0xe080526
0e073074: ands      r4, r0, #0x10
0e073078: bne       #0xe07301a    ; -> 0xe07301a
0e07307a: ldrsh.w   r2, [r7]
0e07307e: ldrsh.w   r1, [r8]
0e073082: strb      r4, [r3, #1]
0e073084: cmp       r2, #0
0e073086: bne       #0xe07302c    ; -> 0xe07302c
0e073088: cmp       r1, #0
0e07308a: beq.w     #0xe072eee    ; -> 0xe072eee
0e07308e: mov       r4, r2
0e073090: b         #0xe07302c    ; -> 0xe07302c

; loc_0e073092
0e073092: add       sp, #0x58
0e073094: pop.w     {r4, r5, r6, r7, r8, lr}
0e073098: b.w       #0xe06a0dc    ; -> post_status_b
```

## `0xe0730bc` — ordinary_axis_coefficient_cap_selection

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0730bc`–`0xe0731a8`（236 B）；search_limit=`0xe0731a8`；指令 84 条 / 202 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`axis_coefficient_configure`、`ordinary_axis_coefficient_cap_selection`

```asm
; ENTRY
0e0730bc: push      {r4, r5, r6, r7, lr}
0e0730be: ldr       r4, [pc, #0xc8]
0e0730c0: movw      r5, #0x7530
0e0730c4: ldrb      r6, [r4]
0e0730c6: movw      r4, #0x9c40
0e0730ca: cmp       r6, #2
0e0730cc: it        eq
0e0730ce: mov       r4, r5
0e0730d0: cmp       r4, r0
0e0730d2: mov.w     r5, #1
0e0730d6: ldr       r6, [pc, #0xb4]
0e0730d8: bhs       #0xe073118    ; -> 0xe073118
0e0730da: strb      r5, [r6]
0e0730dc: mov       r7, r0
0e0730de: mov       r5, r4

; loc_0e0730e0
0e0730e0: udiv      r6, r7, r5
0e0730e4: mls       r6, r5, r6, r7
0e0730e8: mov       r7, r5
0e0730ea: cmp       r6, #0
0e0730ec: bne       #0xe073164    ; -> 0xe073164
0e0730ee: udiv      r0, r0, r5
0e0730f2: udiv      r5, r4, r5
0e0730f6: ldr       r7, [pc, #0x98]
0e0730f8: cmp       r4, r1
0e0730fa: str       r0, [r7]
0e0730fc: ldr       r0, [pc, #0x94]
0e0730fe: str       r5, [r0]
0e073100: ldr       r0, [pc, #0x94]
0e073102: str       r6, [r0]
0e073104: strh      r4, [r2]
0e073106: blo       #0xe073136    ; -> 0xe073136
0e073108: movs      r2, #1
0e07310a: ldr       r0, [pc, #0x90]
0e07310c: str       r2, [r0]
0e07310e: ldr       r0, [pc, #0x90]
0e073110: str       r2, [r0]
0e073112: ldr       r2, [pc, #0x90]
0e073114: str       r6, [r2]
0e073116: b         #0xe073160    ; -> 0xe073160

; loc_0e073118
0e073118: cmp       r4, r1
0e07311a: ldr.w     lr, [pc, #0x74]
0e07311e: ldr.w     ip, [pc, #0x74]
0e073122: ldr       r7, [pc, #0x74]
0e073124: bhs       #0xe073168    ; -> 0xe073168
0e073126: strb      r5, [r6]
0e073128: str.w     r5, [lr]
0e07312c: str.w     r5, [ip]
0e073130: movs      r5, #0
0e073132: str       r5, [r7]
0e073134: strh      r0, [r2]

; loc_0e073136
0e073136: mov       r0, r4
0e073138: mov       r2, r1

; loc_0e07313a
0e07313a: udiv      r6, r2, r0
0e07313e: mov       r5, r0
0e073140: mls       r0, r0, r6, r2
0e073144: mov       r2, r5
0e073146: cmp       r0, #0
0e073148: bne       #0xe07313a    ; -> 0xe07313a
0e07314a: udiv      r1, r1, r5
0e07314e: udiv      r2, r4, r2
0e073152: ldr       r5, [pc, #0x48]
0e073154: str       r1, [r5]
0e073156: ldr       r1, [pc, #0x48]
0e073158: str       r2, [r1]
0e07315a: mov       r1, r4
0e07315c: ldr       r2, [pc, #0x44]
0e07315e: str       r0, [r2]

; loc_0e073160
0e073160: strh      r1, [r3]
0e073162: pop       {r4, r5, r6, r7, pc}

; loc_0e073164
0e073164: mov       r5, r6
0e073166: b         #0xe0730e0    ; -> 0xe0730e0

; loc_0e073168
0e073168: movs      r4, #0
0e07316a: strb      r4, [r6]
0e07316c: ldr       r6, [pc, #0x2c]
0e07316e: str.w     r5, [lr]
0e073172: str       r5, [r6]
0e073174: ldr       r6, [pc, #0x28]
0e073176: str.w     r5, [ip]
0e07317a: str       r5, [r6]
0e07317c: ldr       r5, [pc, #0x24]
0e07317e: str       r4, [r7]
0e073180: str       r4, [r5]
0e073182: strh      r0, [r2]
0e073184: b         #0xe073160    ; -> 0xe073160
```

## `0xe0731a8` — ordinary_mouse_class_ready_record_lookup

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0731a8`–`0xe0731d8`（48 B）；search_limit=`0xe0733ac`；指令 20 条 / 44 B
- 调用 0 条；返回点 2 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0731a8: ldr       r3, [pc, #0x28]
0e0731aa: ldr       r2, [r3]
0e0731ac: cmp       r0, r2
0e0731ae: beq       #0xe0731c8    ; -> 0xe0731c8
0e0731b0: ldr       r2, [r3, #0x5c]
0e0731b2: cmp       r0, r2
0e0731b4: beq       #0xe0731cc    ; -> 0xe0731cc
0e0731b6: ldr.w     r2, [r3, #0xb8]
0e0731ba: cmp       r0, r2
0e0731bc: bne       #0xe0731d0    ; -> 0xe0731d0
0e0731be: movs      r2, #2

; loc_0e0731c0
0e0731c0: movs      r1, #0x5c
0e0731c2: mla       r0, r1, r2, r3
0e0731c6: bx        lr

; loc_0e0731c8
0e0731c8: movs      r2, #0
0e0731ca: b         #0xe0731c0    ; -> 0xe0731c0

; loc_0e0731cc
0e0731cc: movs      r2, #1
0e0731ce: b         #0xe0731c0    ; -> 0xe0731c0

; loc_0e0731d0
0e0731d0: movs      r0, #0
0e0731d2: bx        lr
```

## `0xe0733ac` — ordinary_application_lifecycle_consumer

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0733ac`–`0xe0734d4`（296 B）；search_limit=`0xe0734d4`；指令 107 条 / 258 B
- 调用 9 条；返回点 1 个；尾转移 0 条；跳转表 2 个
- 历史别名：`Ordinary application connection/configuration event consumer`、`ordinary_application_lifecycle_consumer`
- 跳转表：
  - `0xe0733ba` tbb bound=5 cases=6 table=`0xe0733be`–`0xe0733c4`
  - `0xe073458` tbb bound=3 cases=4 table=`0xe07345c`–`0xe073460`

```asm
; ENTRY
0e0733ac: push      {r4, r5, r6, lr}
0e0733ae: ldr       r6, [pc, #0x108]
0e0733b0: ldrb      r3, [r1]
0e0733b2: mov       r5, r1
0e0733b4: ldrb      r4, [r6]
0e0733b6: cmp       r3, #5
0e0733b8: bhi       #0xe0733c6    ; -> 0xe0733c6
0e0733ba: tbb       [pc, r3]

; loc_0e0733c4
0e0733c4: movs      r4, #2

; loc_0e0733c6
0e0733c6: ldrb      r3, [r5]
0e0733c8: cbz       r3, #0xe07341c    ; -> 0xe07341c
0e0733ca: cmp       r3, #1
0e0733cc: beq       #0xe07343c    ; -> 0xe07343c

; loc_0e0733ce
0e0733ce: ldrb      r3, [r6]
0e0733d0: cmp       r4, r3
0e0733d2: beq       #0xe0733f4    ; -> 0xe0733f4
0e0733d4: cmp       r3, #3
0e0733d6: bne       #0xe073454    ; -> 0xe073454
0e0733d8: ldr       r3, [pc, #0xe0]
0e0733da: ldrb.w    r2, [r3, #0x5a]
0e0733de: cbnz      r2, #0xe0733ee    ; -> 0xe0733ee
0e0733e0: ldrb.w    r2, [r3, #0xb6]
0e0733e4: cbnz      r2, #0xe0733ee    ; -> 0xe0733ee
0e0733e6: ldrb.w    r3, [r3, #0x112]
0e0733ea: cmp       r3, #0
0e0733ec: beq       #0xe073454    ; -> 0xe073454

; loc_0e0733ee
0e0733ee: bl        #0xe06d734    ; -> 0xe06d734

; loc_0e0733f2
0e0733f2: strb      r4, [r6]

; loc_0e0733f4
0e0733f4: pop       {r4, r5, r6, pc}

; loc_0e0733f6
0e0733f6: cmp       r4, #3
0e0733f8: bne       #0xe0733c6    ; -> 0xe0733c6
0e0733fa: ldr       r3, [pc, #0xc4]
0e0733fc: ldrb      r4, [r3]
0e0733fe: bl        #0xe06df48    ; -> ordinary_lifecycle_clear_source_gate_and_mark
0e073402: b         #0xe0733c6    ; -> 0xe0733c6

; loc_0e073404
0e073404: ldr       r2, [pc, #0xb8]
0e073406: strb      r4, [r2]
0e073408: mov       r4, r3
0e07340a: b         #0xe0733c6    ; -> 0xe0733c6

; loc_0e07340c
0e07340c: subs      r4, #0
0e07340e: it        ne
0e073410: movs      r4, #1
0e073412: b         #0xe0733c6    ; -> 0xe0733c6

; loc_0e073414
0e073414: movs      r4, #0
0e073416: b         #0xe0733c6    ; -> 0xe0733c6

; loc_0e073418
0e073418: movs      r4, #1
0e07341a: b         #0xe0733c6    ; -> 0xe0733c6

; loc_0e07341c
0e07341c: ldr       r5, [pc, #0xa4]
0e07341e: ldrb      r3, [r5]
0e073420: cmp       r3, #0
0e073422: bne       #0xe0733ce    ; -> 0xe0733ce
0e073424: ldr       r3, [pc, #0xa0]
0e073426: ldr       r0, [r3]
0e073428: bl        #0xe08175a    ; -> 0xe08175a
0e07342c: cmn.w     r0, #0x74
0e073430: beq       #0xe0733ce    ; -> 0xe0733ce
0e073432: cmp       r0, #0
0e073434: bne       #0xe0733f4    ; -> 0xe0733f4
0e073436: movs      r3, #1
0e073438: strb      r3, [r5]
0e07343a: b         #0xe0733ce    ; -> 0xe0733ce

; loc_0e07343c
0e07343c: ldr       r5, [pc, #0x84]
0e07343e: ldrb      r3, [r5]
0e073440: cmp       r3, #0
0e073442: beq       #0xe0733ce    ; -> 0xe0733ce
0e073444: ldr       r3, [pc, #0x80]
0e073446: ldr       r0, [r3]
0e073448: bl        #0xe0817b6    ; -> 0xe0817b6
0e07344c: cmp       r0, #0
0e07344e: bne       #0xe0733f4    ; -> 0xe0733f4
0e073450: strb      r0, [r5]
0e073452: b         #0xe0733ce    ; -> 0xe0733ce

; loc_0e073454
0e073454: cmp       r4, #3
0e073456: bhi       #0xe0733f2    ; -> 0xe0733f2
0e073458: tbb       [pc, r4]

; loc_0e073460
0e073460: ldr       r3, [pc, #0x58]
0e073462: ldrb.w    r2, [r3, #0x5a]
0e073466: cbnz      r2, #0xe073476    ; -> 0xe073476
0e073468: ldrb.w    r2, [r3, #0xb6]
0e07346c: cbnz      r2, #0xe073476    ; -> 0xe073476
0e07346e: ldrb.w    r3, [r3, #0x112]
0e073472: cmp       r3, #0
0e073474: beq       #0xe0733f2    ; -> 0xe0733f2

; loc_0e073476
0e073476: bl        #0xe06d6f8    ; -> ordinary_1unit_request_existing_boundary
0e07347a: b         #0xe0733f2    ; -> 0xe0733f2

; loc_0e07347c
0e07347c: movs      r0, #1
0e07347e: bl        #0xe070018    ; -> 0xe070018
0e073482: b         #0xe0733f2    ; -> 0xe0733f2

; loc_0e073484
0e073484: movs      r1, #0
0e073486: mov       r0, r1
0e073488: bl        #0xe0700dc    ; -> 0xe0700dc
0e07348c: b         #0xe0733f2    ; -> 0xe0733f2

; loc_0e07348e
0e07348e: movs      r0, #1
0e073490: bl        #0xe070084    ; -> 0xe070084
0e073494: movs      r2, #0
0e073496: ldr       r3, [pc, #0x34]

; loc_0e073498
0e073498: ldaex     r1, [r3]
0e07349c: stlex     r0, r2, [r3]
0e0734a0: cmp       r0, #0
0e0734a2: bne       #0xe073498    ; -> 0xe073498
0e0734a4: ldr       r3, [pc, #0x28]

; loc_0e0734a6
0e0734a6: ldaex     r1, [r3]
0e0734aa: stlex     r0, r2, [r3]
0e0734ae: cmp       r0, #0
0e0734b0: bne       #0xe0734a6    ; -> 0xe0734a6
0e0734b2: bl        #0xe06df48    ; -> ordinary_lifecycle_clear_source_gate_and_mark
0e0734b6: b         #0xe0733f2    ; -> 0xe0733f2
```

## `0xe0734d4` — Normal recovery wrapper

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0734d4`–`0xe0734fc`（40 B）；search_limit=`0xe073588`；指令 13 条 / 32 B
- 调用 1 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e0734d4: push      {r3, lr}
0e0734d6: ldr       r3, [pc, #0x1c]
0e0734d8: ldrb      r3, [r3]
0e0734da: cbz       r3, #0xe0734f2    ; -> 0xe0734f2
0e0734dc: ldr       r3, [pc, #0x18]
0e0734de: ldr       r0, [r3]
0e0734e0: bl        #0xe081692    ; -> 0xe081692
0e0734e4: cbnz      r0, #0xe0734ee    ; -> 0xe0734ee

; loc_0e0734e6
0e0734e6: pop.w     {r3, lr}
0e0734ea: b.w       #0xe06df14    ; -> Ordinary source gate / software time mark

; loc_0e0734ee
0e0734ee: adds      r0, #0xb
0e0734f0: beq       #0xe0734e6    ; -> 0xe0734e6

; loc_0e0734f2
0e0734f2: pop       {r3, pc}
```

## `0xe073588` — known_type8_work_request_wrapper

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe073588`–`0xe07359c`（20 B）；search_limit=`0xe0737f4`；指令 5 条 / 16 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e073588: ldr       r1, [pc, #0xc]
0e07358a: movw      r2, #0x493e
0e07358e: movs      r3, #0
0e073590: sub.w     r0, r1, #0xe0
0e073594: b.w       #0xe07db68    ; -> ordinary_delayable_work_reschedule
```

## `0xe0737f4` — known_save_common_software_selector_prefix

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0737f4`–`0xe073870`（124 B）；search_limit=`0xe075398`；指令 40 条 / 112 B
- 调用 2 条；返回点 1 个；尾转移 2 条；跳转表 0 个
- 历史别名：`Known ordinary save scheduling boundary`、`known_save_common_software_selector_prefix`

```asm
; ENTRY
0e0737f4: push      {r4, lr}
0e0737f6: mov       r4, r0
0e0737f8: bl        #0xe06ffc8    ; -> ordinary_transport_selector_getter
0e0737fc: cmp       r0, #1
0e0737fe: bne       #0xe073804    ; -> 0xe073804
0e073800: bl        #0xe06d678    ; -> ordinary_sleep_refresh_software_guard

; loc_0e073804
0e073804: cmp       r4, #4
0e073806: bne       #0xe07381c    ; -> 0xe07381c
0e073808: movw      r2, #0x61b
0e07380c: movs      r3, #0
0e07380e: ldr       r1, [pc, #0x54]
0e073810: sub.w     r0, r1, #0xb0

; loc_0e073814
0e073814: pop.w     {r4, lr}
0e073818: b.w       #0xe07db68    ; -> ordinary_delayable_work_reschedule

; loc_0e07381c
0e07381c: cmp       r4, #8
0e07381e: bne       #0xe07383a    ; -> 0xe07383a

; loc_0e073820
0e073820: ldr       r3, [pc, #0x44]

; loc_0e073822
0e073822: ldaex     r1, [r3]
0e073826: orr       r1, r1, #4
0e07382a: stlex     r2, r1, [r3]
0e07382e: cmp       r2, #0
0e073830: bne       #0xe073822    ; -> 0xe073822
0e073832: pop.w     {r4, lr}
0e073836: b.w       #0xe073588    ; -> known_type8_work_request_wrapper

; loc_0e07383a
0e07383a: cmp       r4, #2
0e07383c: beq       #0xe073820    ; -> 0xe073820
0e07383e: cmp       r4, #0x20
0e073840: bne       #0xe073862    ; -> 0xe073862
0e073842: ldr       r3, [pc, #0x24]

; loc_0e073844
0e073844: ldaex     r1, [r3]
0e073848: orr       r1, r1, #8
0e07384c: stlex     r2, r1, [r3]
0e073850: cmp       r2, #0
0e073852: bne       #0xe073844    ; -> 0xe073844
0e073854: ldr       r1, [pc, #0x14]
0e073856: movw      r2, #0x61b
0e07385a: movs      r3, #0
0e07385c: sub.w     r0, r1, #0x110
0e073860: b         #0xe073814    ; -> 0xe073814

; loc_0e073862
0e073862: pop       {r4, pc}
```

## `0xe075398` — irq_schedule_exit

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe075398`–`0xe0753b8`（32 B）；search_limit=`0xe075f94`；指令 10 条 / 22 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e075398: ldr       r3, [pc, #0x14]
0e07539a: ldr       r2, [r3, #0x18]
0e07539c: ldr       r3, [r3, #8]
0e07539e: cmp       r2, r3
0e0753a0: itttt     ne
0e0753a2: ldr       r2, [pc, #0x10]
0e0753a4: ldr       r3, [r2, #4]
0e0753a6: orr       r3, r3, #0x10000000
0e0753aa: str       r3, [r2, #4]
0e0753ac: bx        lr
```

## `0xe075f94` — Ordinary driver free boundary

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe075f94`–`0xe075fcc`（56 B）；search_limit=`0xe077294`；指令 23 条 / 50 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e075f94: push      {r4, r5, r6, lr}
0e075f96: movs      r5, #0x24
0e075f98: ldr       r4, [pc, #0x2c]

; loc_0e075f9a
0e075f9a: cbnz      r0, #0xe075f9e    ; -> 0xe075f9e

; loc_0e075f9c
0e075f9c: pop       {r4, r5, r6, pc}

; loc_0e075f9e
0e075f9e: ldrb      r3, [r0, #8]
0e075fa0: ldr       r6, [r0, #4]
0e075fa2: subs      r3, #1
0e075fa4: uxtb      r3, r3
0e075fa6: strb      r3, [r0, #8]
0e075fa8: cmp       r3, #0
0e075faa: bne       #0xe075f9c    ; -> 0xe075f9c
0e075fac: str       r3, [r0, #0xc]
0e075fae: str       r3, [r0, #4]
0e075fb0: ldrb      r3, [r0, #0xa]
0e075fb2: mla       r3, r5, r3, r4
0e075fb6: ldr       r3, [r3, #0x18]
0e075fb8: cbz       r3, #0xe075fc0    ; -> 0xe075fc0
0e075fba: blx       r3

; loc_0e075fbc
0e075fbc: mov       r0, r6
0e075fbe: b         #0xe075f9a    ; -> 0xe075f9a

; loc_0e075fc0
0e075fc0: bl        #0xe075e08    ; -> 0xe075e08
0e075fc4: b         #0xe075fbc    ; -> 0xe075fbc
```

## `0xe077294` — usbd_event_carrier (role only)

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe077294`–`0xe0772dc`（72 B）；search_limit=`0xe0772dc`；指令 26 条 / 68 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`usb_event_post`、`Post USB software event`、`usbd_event_carrier (role only)`

```asm
; ENTRY
0e077294: ldrb      r3, [r1]
0e077296: push      {r4}
0e077298: cmp       r3, #6
0e07729a: bne       #0xe0772c6    ; -> 0xe0772c6
0e07729c: ldr       r3, [r0, #0x10]
0e07729e: ldr.w     r2, [r3, #0x9c]
0e0772a2: mrs       r4, basepri
0e0772a6: movs      r3, #0x60
0e0772a8: msr       basepri_max, r3
0e0772ac: isb       sy
0e0772b0: movs      r0, #0
0e0772b2: ldr       r3, [r1, #4]
0e0772b4: str       r0, [r3]
0e0772b6: ldr       r0, [r2, #0x24]
0e0772b8: cbnz      r0, #0xe0772d2    ; -> 0xe0772d2
0e0772ba: strd      r3, r3, [r2, #0x20]

; loc_0e0772be
0e0772be: msr       basepri, r4
0e0772c2: isb       sy

; loc_0e0772c6
0e0772c6: movs      r2, #0
0e0772c8: movs      r3, #0
0e0772ca: ldr       r0, [pc, #0xc]
0e0772cc: pop       {r4}
0e0772ce: b.w       #0xe07d3e0    ; -> msgq_put

; loc_0e0772d2
0e0772d2: str       r3, [r0]
0e0772d4: str       r3, [r2, #0x24]
0e0772d6: b         #0xe0772be    ; -> 0xe0772be
```

## `0xe0772dc` — usbd_thread (role only)

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0772dc`–`0xe077470`（404 B）；search_limit=`0xe077470`；指令 135 条 / 366 B
- 调用 12 条；返回点 0 个；尾转移 0 条；跳转表 1 个
- 历史别名：`usb_driver_worker`、`Ordinary driver worker`、`usbd_thread (role only)`
- 跳转表：
  - `0xe077328` ldr pc pointer table bound=7 cases=8 table=`0xe07732c`–`0xe07734c`

```asm
; ENTRY
0e0772dc: push.w    {r4, r5, r6, r7, r8, sb, lr}
0e0772e0: movs      r6, #0x60
0e0772e2: ldr       r7, [pc, #0x188]
0e0772e4: sub       sp, #0x14

; loc_0e0772e6
0e0772e6: mov.w     r3, #-1
0e0772ea: mov.w     r2, #-1
0e0772ee: mov       r0, r7
0e0772f0: add       r1, sp, #4
0e0772f2: bl        #0xe07d494    ; -> msgq_get
0e0772f6: ldr       r3, [sp, #0xc]
0e0772f8: ldr       r3, [r3, #0x10]
0e0772fa: ldr.w     r4, [r3, #0x9c]

; loc_0e0772fe
0e0772fe: ldr       r3, [r4, #0x20]
0e077300: cbz       r3, #0xe07731a    ; -> 0xe07731a
0e077302: mrs       r3, basepri
0e077306: msr       basepri_max, r6
0e07730a: isb       sy
0e07730e: ldr       r1, [r4, #0x20]
0e077310: cbnz      r1, #0xe07734c    ; -> 0xe07734c
0e077312: msr       basepri, r3
0e077316: isb       sy

; loc_0e07731a
0e07731a: ldrb.w    r3, [sp, #4]
0e07731e: cmp       r3, #6
0e077320: beq       #0xe0772e6    ; -> 0xe0772e6
0e077322: cmp       r3, #7
0e077324: bhi       #0xe0772e6    ; -> 0xe0772e6
0e077326: adr       r2, #4
0e077328: ldr.w     pc, [r2, r3, lsl #2]

; loc_0e07734c
0e07734c: ldr       r0, [r4, #0x24]
0e07734e: ldr       r2, [r1]
0e077350: cmp       r1, r0
0e077352: str       r2, [r4, #0x20]
0e077354: it        eq
0e077356: str       r2, [r4, #0x24]
0e077358: msr       basepri, r3
0e07735c: isb       sy
0e077360: ldrb      r3, [r1, #0x18]
0e077362: mov       r0, r4
0e077364: lsls      r5, r3, #0x19
0e077366: ldr.w     r2, [r1, #0x1e]
0e07736a: bne       #0xe077380    ; -> 0xe077380
0e07736c: bl        #0xe0769ec    ; -> 0xe0769ec

; loc_0e077370
0e077370: mov       r2, r0
0e077372: cmp       r0, #0
0e077374: beq       #0xe0772fe    ; -> 0xe0772fe
0e077376: movs      r1, #7
0e077378: mov       r0, r4
0e07737a: bl        #0xe08248a    ; -> 0xe08248a
0e07737e: b         #0xe07731a    ; -> 0xe07731a

; loc_0e077380
0e077380: bl        #0xe082000    ; -> usbd_class_handle_xfer
0e077384: b         #0xe077370    ; -> 0xe077370

; loc_0e077386
0e077386: movs      r2, #0
0e077388: movs      r1, #1

; loc_0e07738a
0e07738a: mov       r0, r4
0e07738c: bl        #0xe08248a    ; -> 0xe08248a
0e077390: b         #0xe0772e6    ; -> 0xe0772e6

; loc_0e077392
0e077392: movs      r2, #0
0e077394: mov       r1, r2
0e077396: b         #0xe07738a    ; -> 0xe07738a

; loc_0e077398
0e077398: ldrb.w    r3, [r4, #0x70]
0e07739c: add       r1, sp, #4
0e07739e: orr       r3, r3, #4
0e0773a2: mov       r0, r4
0e0773a4: strb.w    r3, [r4, #0x70]
0e0773a8: bl        #0xe081a80    ; -> usbd_class_bcast_event
0e0773ac: movs      r2, #0
0e0773ae: movs      r1, #3
0e0773b0: b         #0xe07738a    ; -> 0xe07738a

; loc_0e0773b2
0e0773b2: ldrb.w    r3, [r4, #0x70]
0e0773b6: add       r1, sp, #4
0e0773b8: bfc       r3, #2, #1
0e0773bc: mov       r0, r4
0e0773be: strb.w    r3, [r4, #0x70]
0e0773c2: bl        #0xe081a80    ; -> usbd_class_bcast_event
0e0773c6: movs      r2, #0
0e0773c8: movs      r1, #2
0e0773ca: b         #0xe07738a    ; -> 0xe07738a

; loc_0e0773cc
0e0773cc: mov       r0, r4
0e0773ce: add       r1, sp, #4
0e0773d0: bl        #0xe081a80    ; -> usbd_class_bcast_event
0e0773d4: b         #0xe0772e6    ; -> 0xe0772e6

; loc_0e0773d6
0e0773d6: ldrb.w    r3, [r4, #0x70]
0e0773da: ldr.w     r8, [r4, #0x18]
0e0773de: bfc       r3, #2, #1
0e0773e2: strb.w    r3, [r4, #0x70]
0e0773e6: ldr.w     sb, [r8, #8]
0e0773ea: ldr.w     r3, [r8, #0x10]
0e0773ee: adds      r3, #0xa0
0e0773f0: lda       r3, [r3]
0e0773f4: lsls      r2, r3, #0x1e
0e0773f6: bpl       #0xe077450    ; -> 0xe077450
0e0773f8: mov       r0, r8
0e0773fa: ldr.w     r3, [sb, #0x3c]
0e0773fe: blx       r3
0e077400: ldr.w     r3, [sb, #0x24]
0e077404: movs      r1, #0
0e077406: mov       r0, r8
0e077408: blx       r3
0e07740a: mov       r5, r0
0e07740c: ldr.w     r3, [sb, #0x40]
0e077410: mov       r0, r8
0e077412: blx       r3
0e077414: cbnz      r5, #0xe077454    ; -> 0xe077454
0e077416: mov       r1, r5
0e077418: mov       r0, r4
0e07741a: bl        #0xe081ddc    ; -> 0xe081ddc
0e07741e: mov       r5, r0
0e077420: cbnz      r0, #0xe077454    ; -> 0xe077454
0e077422: movs      r1, #0x80
0e077424: mov       r0, r4
0e077426: bl        #0xe0823fc    ; -> 0xe0823fc
0e07742a: ldr       r0, [r4, #0x18]
0e07742c: bl        #0xe082c5e    ; -> 0xe082c5e
0e077430: subs      r3, r0, #2
0e077432: rsbs      r0, r3, #0
0e077434: adcs      r0, r3
0e077436: ldrb.w    r3, [r4, #0x70]
0e07743a: mov       r2, r5
0e07743c: bic       r3, r3, #0x68
0e077440: orr.w     r3, r3, r0, lsl #5
0e077444: movs      r1, #4
0e077446: strb.w    r5, [r4, #0x34]
0e07744a: strb.w    r3, [r4, #0x70]
0e07744e: b         #0xe07738a    ; -> 0xe07738a

; loc_0e077450
0e077450: mov.w     r5, #-1

; loc_0e077454
0e077454: movs      r2, #0
0e077456: movs      r1, #4
0e077458: mov       r0, r4
0e07745a: bl        #0xe08248a    ; -> 0xe08248a
0e07745e: mov       r2, r5
0e077460: movs      r1, #7
0e077462: b         #0xe07738a    ; -> 0xe07738a

; loc_0e077464
0e077464: movs      r1, #6
0e077466: ldr       r2, [sp, #8]
0e077468: b         #0xe07738a    ; -> 0xe07738a
```

## `0xe077470` — usbd_pre_init

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe077470`–`0xe077504`（148 B）；search_limit=`0xe077504`；指令 44 条 / 114 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`usb_driver_thread_create`、`usbd_pre_init`

```asm
; ENTRY
0e077470: push      {r4, r5, lr}
0e077472: sub       sp, #0x24
0e077474: movs      r2, #0
0e077476: movs      r3, #0
0e077478: movs      r4, #0
0e07747a: strd      r2, r3, [sp, #0x18]
0e07747e: mvn       r3, #7
0e077482: mov.w     r2, #0x400
0e077486: strd      r3, r4, [sp, #0xc]
0e07748a: strd      r4, r4, [sp, #4]
0e07748e: ldr       r3, [pc, #0x54]
0e077490: ldr       r1, [pc, #0x54]
0e077492: str       r4, [sp]
0e077494: ldr       r0, [pc, #0x54]
0e077496: bl        #0xe07dc50    ; -> 0xe07dc50
0e07749a: ldr       r1, [pc, #0x54]
0e07749c: ldr       r0, [pc, #0x4c]
0e07749e: bl        #0xe0859ec    ; -> 0xe0859ec
0e0774a2: ldr       r3, [pc, #0x50]
0e0774a4: ldr       r1, [pc, #0x50]

; loc_0e0774a6
0e0774a6: cmp       r3, r1
0e0774a8: blo       #0xe0774ba    ; -> 0xe0774ba
0e0774aa: movs      r0, #0
0e0774ac: ldr       r3, [pc, #0x4c]
0e0774ae: ldr       r1, [pc, #0x50]

; loc_0e0774b0
0e0774b0: cmp       r3, r1
0e0774b2: blo       #0xe0774ce    ; -> 0xe0774ce
0e0774b4: movs      r0, #0
0e0774b6: add       sp, #0x24
0e0774b8: pop       {r4, r5, pc}

; loc_0e0774ba
0e0774ba: add.w     r2, r3, #0x14

; loc_0e0774be
0e0774be: ldaex     r0, [r2]
0e0774c2: stlex     r5, r4, [r2]
0e0774c6: cmp       r5, #0
0e0774c8: bne       #0xe0774be    ; -> 0xe0774be
0e0774ca: adds      r3, #0x18
0e0774cc: b         #0xe0774a6    ; -> 0xe0774a6

; loc_0e0774ce
0e0774ce: add.w     r2, r3, #0x14

; loc_0e0774d2
0e0774d2: ldaex     r4, [r2]
0e0774d6: stlex     r5, r0, [r2]
0e0774da: cmp       r5, #0
0e0774dc: bne       #0xe0774d2    ; -> 0xe0774d2
0e0774de: adds      r3, #0x18
0e0774e0: b         #0xe0774b0    ; -> 0xe0774b0
```

## `0xe077504` — usbd_device_init_core (role only)

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe077504`–`0xe077534`（48 B）；search_limit=`0xe07835c`；指令 17 条 / 42 B
- 调用 3 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`Original callback binding path`、`usbd_device_init_core (role only)`

```asm
; ENTRY
0e077504: push      {r3, r4, r5, lr}
0e077506: mov       r2, r0
0e077508: mov       r5, r0
0e07750a: ldr       r1, [pc, #0x24]
0e07750c: ldr       r0, [r0, #0x18]
0e07750e: bl        #0xe082d1c    ; -> udc_init
0e077512: mov       r4, r0
0e077514: cbnz      r0, #0xe07752a    ; -> 0xe07752a
0e077516: strb.w    r0, [r5, #0x3c]
0e07751a: mov       r0, r5
0e07751c: bl        #0xe081d14    ; -> 0xe081d14
0e077520: mov       r4, r0
0e077522: cbz       r0, #0xe07752a    ; -> 0xe07752a
0e077524: ldr       r0, [r5, #0x18]
0e077526: bl        #0xe082d7a    ; -> 0xe082d7a

; loc_0e07752a
0e07752a: mov       r0, r4
0e07752c: pop       {r3, r4, r5, pc}
```

## `0xe07835c` — Scoped SOF software event origin

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07835c`–`0xe078a7c`（1824 B）；search_limit=`0xe07d2e8`；指令 625 条 / 1812 B
- 调用 53 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e07835c: tst.w     fp, #8
0e078360: beq       #0xe078390    ; -> 0xe078390
0e078362: movs      r3, #8
0e078364: ldr       r2, [sp, #4]
0e078366: mov       r0, r4
0e078368: str       r3, [r2, #0x14]
0e07836a: ldr.w     r3, [r2, #0x808]
0e07836e: ldr       r2, [sp, #8]
0e078370: ubfx      r3, r3, #8, #0xe
0e078374: strh.w    r3, [r2, #0x368]
0e078378: movs      r3, #0
0e07837a: strd      r3, r3, [sp, #0x2c]
0e07837e: movs      r3, #5
0e078380: ldr       r2, [r4, #0x10]
0e078382: strb.w    r3, [sp, #0x2c]
0e078386: str       r4, [sp, #0x34]
0e078388: ldr.w     r3, [r2, #0x98]
0e07838c: add       r1, sp, #0x2c
0e07838e: blx       r3

; loc_0e078390
0e078390: tst.w     fp, #0x1000
0e078394: beq       #0xe0783b0    ; -> 0xe0783b0
0e078396: mov.w     r3, #0x1000
0e07839a: ldr       r2, [sp, #4]
0e07839c: mov       r0, r4
0e07839e: str       r3, [r2, #0x14]
0e0783a0: bl        #0xe0830be    ; -> 0xe0830be
0e0783a4: ldr       r3, [sp, #8]
0e0783a6: movs      r1, #0x20
0e0783a8: add.w     r0, r3, #0x90
0e0783ac: bl        #0xe08301c    ; -> 0xe08301c

; loc_0e0783b0
0e0783b0: tst.w     fp, #0x2000
0e0783b4: beq       #0xe0783f4    ; -> 0xe0783f4
0e0783b6: mov.w     r3, #0x2000
0e0783ba: ldr       r2, [sp, #4]
0e0783bc: movs      r1, #1
0e0783be: str       r3, [r2, #0x14]
0e0783c0: ldr       r3, [r4, #4]
0e0783c2: ldr       r2, [r4, #0x10]
0e0783c4: ldr       r3, [r3, #0x10]
0e0783c6: ldr.w     r0, [r2, #0xac]
0e0783ca: ldr.w     r3, [r3, #0x808]
0e0783ce: ldrb.w    r2, [r0, #0x36a]
0e0783d2: lsrs      r3, r3, #1
0e0783d4: lsls      r3, r3, #6
0e0783d6: and       r2, r2, #0x1f
0e0783da: orr       r3, r3, #0x20
0e0783de: orrs      r3, r2
0e0783e0: strb.w    r3, [r0, #0x36a]
0e0783e4: adds      r0, #0x90
0e0783e6: bl        #0xe083174    ; -> 0xe083174
0e0783ea: movs      r2, #0
0e0783ec: movs      r1, #4
0e0783ee: mov       r0, r4
0e0783f0: bl        #0xe0828fc    ; -> 0xe0828fc

; loc_0e0783f4
0e0783f4: cmp.w     fp, #0
0e0783f8: bge       #0xe078420    ; -> 0xe078420
0e0783fa: mov.w     r3, #-0x80000000
0e0783fe: ldr       r2, [sp, #4]
0e078400: movs      r1, #0
0e078402: str       r3, [r2, #0x14]
0e078404: mov       r0, r4
0e078406: bl        #0xe082820    ; -> 0xe082820
0e07840a: movs      r1, #2
0e07840c: movs      r2, #0
0e07840e: mov       r0, r4
0e078410: bl        #0xe0828fc    ; -> 0xe0828fc
0e078414: ldr       r3, [sp, #8]
0e078416: movs      r1, #0x20
0e078418: add.w     r0, r3, #0x90
0e07841c: bl        #0xe08301c    ; -> 0xe08301c

; loc_0e078420
0e078420: tst.w     fp, #0x40000
0e078424: beq       #0xe078452    ; -> 0xe078452
0e078426: ldr       r3, [r4, #0x10]
0e078428: ldr.w     r6, [r3, #0xac]
0e07842c: ldr       r3, [r4, #4]
0e07842e: ldr       r7, [r3, #0x10]
0e078430: ldr.w     r3, [r7, #0x810]
0e078434: str       r3, [sp, #0xc]
0e078436: ldr.w     r3, [r7, #0x818]
0e07843a: uxth.w    r8, r3
0e07843e: add.w     r3, r6, #0x9c
0e078442: str       r3, [sp, #0x18]

; loc_0e078444
0e078444: cmp.w     r8, #0
0e078448: bne.w     #0xe0785d0    ; -> 0xe0785d0
0e07844c: mov.w     r3, #0x40000
0e078450: str       r3, [r7, #0x14]

; loc_0e078452
0e078452: tst.w     fp, #0x10
0e078456: beq       #0xe0784a0    ; -> 0xe0784a0
0e078458: ldr       r3, [r4, #4]
0e07845a: ldr       r2, [r3, #0x10]
0e07845c: ldr       r3, [r2, #0x20]
0e07845e: and       r6, r3, #0xf
0e078462: ubfx      r5, r3, #4, #0xb
0e078466: ubfx      r3, r3, #0x11, #4
0e07846a: cmp       r3, #2
0e07846c: beq.w     #0xe07873a    ; -> 0xe07873a
0e078470: cmp       r3, #6
0e078472: bne       #0xe0784a0    ; -> 0xe0784a0
0e078474: cmp       r5, #8
0e078476: mov       r0, r5
0e078478: mov.w     r1, #0
0e07847c: it        hs
0e07847e: movs      r0, #8
0e078480: ldr       r3, [r4, #0x10]
0e078482: adds      r6, #1
0e078484: ldr.w     r3, [r3, #0xac]
0e078488: add.w     r6, r2, r6, lsl #12
0e07848c: add.w     r3, r3, #0x370

; loc_0e078490
0e078490: cmp       r1, r0
0e078492: add.w     r3, r3, #4
0e078496: blo.w     #0xe078716    ; -> 0xe078716

; loc_0e07849a
0e07849a: cmp       r5, r1
0e07849c: bhi.w     #0xe078734    ; -> 0xe078734

; loc_0e0784a0
0e0784a0: tst.w     fp, #0x80000
0e0784a4: beq       #0xe0784d6    ; -> 0xe0784d6
0e0784a6: ldr       r3, [r4, #4]
0e0784a8: ldr.w     r8, [r3, #0x10]
0e0784ac: ldr       r3, [r4, #0x10]
0e0784ae: ldr.w     sb, [r3, #0xac]
0e0784b2: ldr.w     r3, [r8, #0x814]
0e0784b6: str       r3, [sp, #0x18]
0e0784b8: ldr.w     r3, [r8, #0x818]
0e0784bc: lsrs      r3, r3, #0x10
0e0784be: str       r3, [sp, #0xc]
0e0784c0: add.w     r3, sb, #0x90
0e0784c4: str       r3, [sp, #0x1c]

; loc_0e0784c6
0e0784c6: ldr       r3, [sp, #0xc]
0e0784c8: cmp       r3, #0
0e0784ca: bne.w     #0xe0787e0    ; -> 0xe0787e0
0e0784ce: mov.w     r3, #0x80000
0e0784d2: str.w     r3, [r8, #0x14]

; loc_0e0784d6
0e0784d6: tst.w     fp, #0x100000
0e0784da: beq       #0xe078504    ; -> 0xe078504
0e0784dc: movs      r5, #0
0e0784de: mov.w     sl, #1
0e0784e2: ldr       r3, [r4, #4]
0e0784e4: ldr.w     sb, [r3, #0x10]
0e0784e8: ldr       r3, [r4, #0x10]
0e0784ea: ldr.w     r8, [r3, #0xac]
0e0784ee: ldrh.w    r7, [r8, #0x334]

; loc_0e0784f2
0e0784f2: cmp       r7, #0
0e0784f4: bne.w     #0xe078970    ; -> 0xe078970
0e0784f8: mov.w     r3, #0x100000
0e0784fc: strh.w    r5, [r8, #0x338]
0e078500: str.w     r3, [sb, #0x14]

; loc_0e078504
0e078504: tst.w     fp, #0x200000
0e078508: beq       #0xe078544    ; -> 0xe078544
0e07850a: movs      r6, #0
0e07850c: mov.w     sl, #1
0e078510: ldr       r3, [r4, #4]
0e078512: ldr       r3, [r3, #0x10]
0e078514: str       r3, [sp, #0xc]
0e078516: ldr       r3, [r4, #0x10]
0e078518: ldr.w     r8, [r3, #0xac]
0e07851c: ldrh.w    r5, [r8, #0x368]
0e078520: ldrh.w    r7, [r8, #0x336]
0e078524: lsls      r5, r5, #0x10
0e078526: and       r5, r5, #0x10000
0e07852a: orr       r5, r5, #0x80008000
0e07852e: orr       r5, r5, #0x40000

; loc_0e078532
0e078532: cmp       r7, #0
0e078534: bne.w     #0xe0789b6    ; -> 0xe0789b6
0e078538: mov.w     r3, #0x200000
0e07853c: ldr       r2, [sp, #0xc]
0e07853e: strh.w    r6, [r8, #0x33a]
0e078542: str       r3, [r2, #0x14]

; loc_0e078544
0e078544: tst.w     fp, #0x80
0e078548: beq       #0xe07858e    ; -> 0xe07858e
0e07854a: movs      r3, #0x80
0e07854c: ldr       r2, [sp, #4]
0e07854e: str       r3, [r2, #0x14]
0e078550: ldr       r3, [r4, #4]
0e078552: ldr       r6, [r3, #0x10]
0e078554: ldr       r3, [r4, #0x10]
0e078556: ldr.w     r5, [r3, #0xac]
0e07855a: mrs       r7, basepri
0e07855e: movs      r3, #0x60
0e078560: msr       basepri_max, r3
0e078564: isb       sy
0e078568: mov.w     sb, #1
0e07856c: add.w     r8, r5, #0x9c

; loc_0e078570
0e078570: ldrh.w    r0, [r5, #0x33c]
0e078574: cmp       r0, #0
0e078576: bne.w     #0xe0789f8    ; -> 0xe0789f8
0e07857a: ldr.w     r3, [r6, #0x804]
0e07857e: orr       r3, r3, #0x400
0e078582: str.w     r3, [r6, #0x804]
0e078586: msr       basepri, r7
0e07858a: isb       sy

; loc_0e07858e
0e07858e: tst.w     fp, #0x800
0e078592: beq.w     #0xe078348    ; -> 0xe078348
0e078596: mov.w     r3, #0x800
0e07859a: ldr       r2, [sp, #4]
0e07859c: movs      r1, #1
0e07859e: str       r3, [r2, #0x14]
0e0785a0: mov       r0, r4
0e0785a2: bl        #0xe082820    ; -> 0xe082820
0e0785a6: movs      r2, #0
0e0785a8: movs      r1, #3
0e0785aa: mov       r0, r4
0e0785ac: bl        #0xe0828fc    ; -> 0xe0828fc
0e0785b0: ldr       r3, [sp, #8]
0e0785b2: ldrb.w    r3, [r3, #0x36c]
0e0785b6: cmp       r3, #1
0e0785b8: bne.w     #0xe078348    ; -> 0xe078348
0e0785bc: ldr       r3, [sp, #8]
0e0785be: movs      r1, #0x20
0e0785c0: add.w     r0, r3, #0x90
0e0785c4: bl        #0xe083174    ; -> 0xe083174
0e0785c8: b         #0xe078348    ; -> 0xe078348

; loc_0e0785d0
0e0785d0: rbit      r5, r8
0e0785d4: clz       r5, r5
0e0785d8: add.w     r3, r7, r5, lsl #5
0e0785dc: ldr.w     r2, [r3, #0x908]
0e0785e0: ldr       r1, [sp, #0xc]
0e0785e2: and.w     sb, r1, r2
0e0785e6: tst.w     sb, #1
0e0785ea: str.w     sb, [r3, #0x908]
0e0785ee: beq       #0xe078618    ; -> 0xe078618
0e0785f0: ldr       r3, [r4, #0x10]
0e0785f2: orr       r1, r5, #0x80
0e0785f6: mov       r0, r4
0e0785f8: ldr.w     sl, [r3, #0xac]
0e0785fc: bl        #0xe08284e    ; -> 0xe08284e
0e078600: str       r0, [sp, #0x10]
0e078602: bl        #0xe0828d4    ; -> 0xe0828d4
0e078606: mov       r2, r0
0e078608: cmp       r0, #0
0e07860a: bne       #0xe0786b6    ; -> 0xe0786b6
0e07860c: mvn       r2, #0x68
0e078610: movs      r1, #7
0e078612: mov       r0, r4
0e078614: bl        #0xe0828fc    ; -> 0xe0828fc

; loc_0e078618
0e078618: tst.w     sb, #0x40
0e07861c: beq       #0xe078644    ; -> 0xe078644
0e07861e: add.w     r2, r7, r5, lsl #5
0e078622: ldr.w     r3, [r2, #0x900]
0e078626: lsls      r0, r3, #0xe
0e078628: bpl       #0xe078644    ; -> 0xe078644
0e07862a: cbnz      r5, #0xe078634    ; -> 0xe078634
0e07862c: ldrb.w    r1, [r6, #0x36b]
0e078630: lsls      r1, r1, #0x1e
0e078632: bmi       #0xe078644    ; -> 0xe078644

; loc_0e078634
0e078634: cmp       r3, #0
0e078636: bge       #0xe0786fe    ; -> 0xe0786fe
0e078638: bic       r3, r3, #0x80000000
0e07863c: orr       r3, r3, #0x40000000
0e078640: str.w     r3, [r2, #0x900]

; loc_0e078644
0e078644: movs      r3, #1
0e078646: tst.w     sb, #2
0e07864a: lsl.w     sl, r3, r5
0e07864e: beq       #0xe0786b0    ; -> 0xe0786b0
0e078650: add.w     r3, r5, #0x48
0e078654: lsls      r3, r3, #5
0e078656: ldr.w     sb, [r7, r3]
0e07865a: mov       r1, sl
0e07865c: ldr       r0, [sp, #0x18]
0e07865e: bl        #0xe083174    ; -> 0xe083174
0e078662: ubfx      r1, sb, #0x16, #4
0e078666: ldr       r0, [r4, #4]
0e078668: ubfx      sb, sb, #0x12, #2
0e07866c: bl        #0xe083094    ; -> 0xe083094
0e078670: cmp.w     sb, #1
0e078674: bne       #0xe0786b0    ; -> 0xe0786b0
0e078676: ldrh.w    r3, [r6, #0x338]
0e07867a: lsrs      r3, r5
0e07867c: lsls      r0, r3, #0x1f
0e07867e: bpl       #0xe0786b0    ; -> 0xe0786b0
0e078680: orr       r1, r5, #0x80
0e078684: mov       r0, r4
0e078686: bl        #0xe08284e    ; -> 0xe08284e
0e07868a: mov       r5, r0
0e07868c: bl        #0xe08289e    ; -> Software endpoint dequeue at simulated completion
0e078690: mov       r1, r0
0e078692: cbz       r0, #0xe07869c    ; -> 0xe07869c
0e078694: movs      r2, #0
0e078696: mov       r0, r4
0e078698: bl        #0xe082914    ; -> 0xe082914

; loc_0e07869c
0e07869c: mov       r1, r5
0e07869e: mov       r0, r4
0e0786a0: bl        #0xe0834d0    ; -> 0xe0834d0
0e0786a4: ldrh.w    r3, [r6, #0x338]
0e0786a8: bic.w     r3, r3, sl
0e0786ac: strh.w    r3, [r6, #0x338]

; loc_0e0786b0
0e0786b0: bic.w     r8, r8, sl
0e0786b4: b         #0xe078444    ; -> 0xe078444

; loc_0e0786b6
0e0786b6: add.w     r3, sl, r5, lsl #2
0e0786ba: ldr.w     r1, [r3, #0x2b4]
0e0786be: adds      r0, #0xc
0e0786c0: str       r2, [sp, #0x1c]
0e0786c2: bl        #0xe08147e    ; -> 0xe08147e
0e0786c6: ldr       r2, [sp, #0x1c]
0e0786c8: ldrh      r3, [r2, #0x10]
0e0786ca: cbnz      r3, #0xe0786f0    ; -> 0xe0786f0

; loc_0e0786cc
0e0786cc: mov       r1, r5
0e0786ce: add.w     r0, sl, #0xac
0e0786d2: bl        #0xe0831b0    ; -> 0xe0831b0
0e0786d6: movs      r3, #1
0e0786d8: add.w     r0, sl, #0x9c
0e0786dc: lsl.w     r1, r3, r5
0e0786e0: bl        #0xe083174    ; -> 0xe083174
0e0786e4: movs      r1, #8
0e0786e6: add.w     r0, sl, #0x90
0e0786ea: bl        #0xe083174    ; -> 0xe083174
0e0786ee: b         #0xe078618    ; -> 0xe078618

; loc_0e0786f0
0e0786f0: mov       r0, r4
0e0786f2: ldr       r1, [sp, #0x10]
0e0786f4: bl        #0xe07793c    ; -> 0xe07793c
0e0786f8: cmp       r0, #0
0e0786fa: bne       #0xe0786cc    ; -> 0xe0786cc
0e0786fc: b         #0xe078618    ; -> 0xe078618

; loc_0e0786fe
0e0786fe: ldrh.w    r3, [r6, #0x338]
0e078702: lsr.w     r2, r3, r5
0e078706: lsls      r2, r2, #0x1f
0e078708: itttt     mi
0e07870a: movs      r2, #1
0e07870c: lsls      r2, r5
0e07870e: bics      r3, r2
0e078710: strh.w    r3, [r6, #0x338]
0e078714: b         #0xe078644    ; -> 0xe078644

; loc_0e078716
0e078716: ldr       r2, [r6]
0e078718: adds      r1, #4
0e07871a: ubfx      r7, r2, #8, #8
0e07871e: strb      r2, [r3, #-0x4]
0e078722: lsrs      r2, r2, #0x10
0e078724: strb      r2, [r3, #-0x2]
0e078728: lsrs      r2, r2, #8
0e07872a: strb      r7, [r3, #-0x3]
0e07872e: strb      r2, [r3, #-0x1]
0e078732: b         #0xe078490    ; -> 0xe078490

; loc_0e078734
0e078734: ldr       r3, [r6]
0e078736: adds      r1, #4
0e078738: b         #0xe07849a    ; -> 0xe07849a

; loc_0e07873a
0e07873a: mov       r1, r6
0e07873c: mov       r0, r4
0e07873e: bl        #0xe08284e    ; -> 0xe08284e
0e078742: bl        #0xe0828d4    ; -> 0xe0828d4
0e078746: ldr       r3, [r4, #4]
0e078748: mov       r8, r0
0e07874a: ldr.w     sb, [r3, #0x10]
0e07874e: cbz       r0, #0xe0787c0    ; -> 0xe0787c0
0e078750: add.w     r7, r0, #0xc
0e078754: mov       r0, r7
0e078756: bl        #0xe08148e    ; -> 0xe08148e
0e07875a: cmp       r5, r0
0e07875c: blo       #0xe0787c4    ; -> 0xe0787c4
0e07875e: mov       r0, r7
0e078760: bl        #0xe08148e    ; -> 0xe08148e
0e078764: mov       r7, r0

; loc_0e078766
0e078766: movs      r3, #0
0e078768: adds      r6, #1
0e07876a: lsrs      r2, r7, #2
0e07876c: add.w     sl, sb, r6, lsl #12
0e078770: add.w     r0, r8, #0xc

; loc_0e078774
0e078774: cmp       r3, r2
0e078776: bne       #0xe0787c8    ; -> 0xe0787c8
0e078778: ands      r2, r7, #3
0e07877c: beq       #0xe0787a4    ; -> 0xe0787a4
0e07877e: lsls      r6, r6, #0xc
0e078780: ldr.w     r3, [sb, r6]
0e078784: movs      r6, #0
0e078786: str       r3, [sp, #0x2c]
0e078788: add.w     sb, sp, #0x2c
0e07878c: add.w     r8, r8, #0xc

; loc_0e078790
0e078790: mov       r0, r8
0e078792: ldrb      r1, [sb], #1
0e078796: str       r2, [sp, #0xc]
0e078798: bl        #0xe081436    ; -> 0xe081436
0e07879c: ldr       r2, [sp, #0xc]
0e07879e: adds      r6, #1
0e0787a0: cmp       r2, r6
0e0787a2: bne       #0xe078790    ; -> 0xe078790

; loc_0e0787a4
0e0787a4: cmp       r5, r7
0e0787a6: bls.w     #0xe0784a0    ; -> 0xe0784a0
0e0787aa: movs      r3, #0
0e0787ac: adds      r5, #3
0e0787ae: subs      r5, r5, r7
0e0787b0: lsrs      r5, r5, #2

; loc_0e0787b2
0e0787b2: cmp       r3, r5
0e0787b4: beq.w     #0xe0784a0    ; -> 0xe0784a0
0e0787b8: ldr.w     r2, [sl]
0e0787bc: adds      r3, #1
0e0787be: b         #0xe0787b2    ; -> 0xe0787b2

; loc_0e0787c0
0e0787c0: mov       r7, r0
0e0787c2: b         #0xe078766    ; -> 0xe078766

; loc_0e0787c4
0e0787c4: mov       r7, r5
0e0787c6: b         #0xe078766    ; -> 0xe078766

; loc_0e0787c8
0e0787c8: ldr.w     r1, [sl]
0e0787cc: str       r2, [sp, #0x18]
0e0787ce: str       r3, [sp, #0x10]
0e0787d0: str       r0, [sp, #0xc]
0e0787d2: bl        #0xe08145a    ; -> 0xe08145a
0e0787d6: ldr       r3, [sp, #0x10]
0e0787d8: ldr       r2, [sp, #0x18]
0e0787da: ldr       r0, [sp, #0xc]
0e0787dc: adds      r3, #1
0e0787de: b         #0xe078774    ; -> 0xe078774

; loc_0e0787e0
0e0787e0: ldr       r3, [sp, #0xc]
0e0787e2: ldr       r2, [sp, #0x18]
0e0787e4: rbit      r5, r3
0e0787e8: clz       r5, r5
0e0787ec: add.w     r3, r8, r5, lsl #5
0e0787f0: ldr.w     r6, [r3, #0xb08]
0e0787f4: ands      r6, r2
0e0787f6: lsls      r1, r6, #0x1c
0e0787f8: str.w     r6, [r3, #0xb08]
0e0787fc: bpl       #0xe078806    ; -> 0xe078806
0e0787fe: movs      r1, #4
0e078800: ldr       r0, [sp, #0x1c]
0e078802: bl        #0xe083174    ; -> 0xe083174

; loc_0e078806
0e078806: lsls      r2, r6, #0x1a
0e078808: bpl       #0xe078810    ; -> 0xe078810
0e07880a: ldr       r0, [r4, #4]
0e07880c: bl        #0xe083050    ; -> 0xe083050

; loc_0e078810
0e078810: lsls      r3, r6, #0x1f
0e078812: bpl       #0xe078854    ; -> 0xe078854
0e078814: mov       r1, r5
0e078816: mov       r0, r4
0e078818: bl        #0xe08284e    ; -> 0xe08284e
0e07881c: ldr       r3, [r4, #0x10]
0e07881e: ldrb      r2, [r0, #0x19]
0e078820: ldr.w     sl, [r3, #0xac]
0e078824: ldr       r3, [r4, #4]
0e078826: and       r2, r2, #3
0e07882a: ldr       r3, [r3, #0x10]
0e07882c: str       r2, [sp, #0x24]
0e07882e: add.w     r3, r3, r5, lsl #5
0e078832: ldr.w     r3, [r3, #0xb10]
0e078836: str       r0, [sp, #0x10]
0e078838: str       r3, [sp, #0x20]
0e07883a: bl        #0xe0828d4    ; -> 0xe0828d4
0e07883e: ldrd      r3, r2, [sp, #0x20]
0e078842: mov       r7, r0
0e078844: cmp       r0, #0
0e078846: bne       #0xe0788c8    ; -> 0xe0788c8
0e078848: mvn       r2, #0x68
0e07884c: movs      r1, #7
0e07884e: mov       r0, r4
0e078850: bl        #0xe0828fc    ; -> 0xe0828fc

; loc_0e078854
0e078854: lsls      r7, r6, #0x1e
0e078856: bpl       #0xe0788b8    ; -> 0xe0788b8
0e078858: add.w     r3, r5, #0x58
0e07885c: lsls      r3, r3, #5
0e07885e: ldr.w     r6, [r8, r3]
0e078862: movs      r3, #1
0e078864: add.w     r1, r5, #0x10
0e078868: lsl.w     r1, r3, r1
0e07886c: add.w     r0, sb, #0x9c
0e078870: ubfx      r6, r6, #0x12, #2
0e078874: bl        #0xe083174    ; -> 0xe083174
0e078878: cmp       r6, #1
0e07887a: bne       #0xe0788b8    ; -> 0xe0788b8
0e07887c: ldrh.w    r3, [sb, #0x33a]
0e078880: lsrs      r3, r5
0e078882: lsls      r6, r3, #0x1f
0e078884: bpl       #0xe0788b8    ; -> 0xe0788b8
0e078886: mov       r1, r5
0e078888: mov       r0, r4
0e07888a: bl        #0xe08284e    ; -> 0xe08284e
0e07888e: mov       r6, r0
0e078890: bl        #0xe08289e    ; -> Software endpoint dequeue at simulated completion
0e078894: mov       r1, r0
0e078896: cbz       r0, #0xe0788a0    ; -> 0xe0788a0
0e078898: movs      r2, #0
0e07889a: mov       r0, r4
0e07889c: bl        #0xe082914    ; -> 0xe082914

; loc_0e0788a0
0e0788a0: mov       r1, r6
0e0788a2: mov       r0, r4
0e0788a4: bl        #0xe0834d0    ; -> 0xe0834d0
0e0788a8: movs      r2, #1
0e0788aa: ldrh.w    r3, [sb, #0x33a]
0e0788ae: lsls      r2, r5
0e0788b0: bic.w     r3, r3, r2
0e0788b4: strh.w    r3, [sb, #0x33a]

; loc_0e0788b8
0e0788b8: movs      r3, #1
0e0788ba: lsl.w     r5, r3, r5
0e0788be: ldr       r3, [sp, #0xc]
0e0788c0: bic.w     r3, r3, r5
0e0788c4: str       r3, [sp, #0xc]
0e0788c6: b         #0xe0784c6    ; -> 0xe0784c6

; loc_0e0788c8
0e0788c8: add.w     r1, sl, r5, lsl #2
0e0788cc: ldr.w     r0, [r1, #0x2f4]
0e0788d0: cmp       r2, #1
0e0788d2: ubfx      ip, r0, #0, #0x13
0e0788d6: ubfx      r1, r3, #0, #0x13
0e0788da: sub.w     r1, ip, r1
0e0788de: beq       #0xe07890a    ; -> 0xe07890a
0e0788e0: cbnz      r1, #0xe078944    ; -> 0xe078944

; loc_0e0788e2
0e0788e2: add.w     r7, r5, #0x10
0e0788e6: mov       r1, r7
0e0788e8: add.w     r0, sl, #0xac
0e0788ec: bl        #0xe0831b0    ; -> 0xe0831b0
0e0788f0: movs      r3, #1
0e0788f2: add.w     r0, sl, #0x9c
0e0788f6: lsl.w     r1, r3, r7
0e0788fa: bl        #0xe083174    ; -> 0xe083174
0e0788fe: movs      r1, #8
0e078900: add.w     r0, sl, #0x90
0e078904: bl        #0xe083174    ; -> 0xe083174
0e078908: b         #0xe078854    ; -> 0xe078854

; loc_0e07890a
0e07890a: ubfx      r2, r3, #0x13, #0xa
0e07890e: ubfx      r3, r3, #0x1d, #2
0e078912: ubfx      r0, r0, #0x13, #0xa
0e078916: cmp       r3, #1
0e078918: sub.w     r0, r0, r2
0e07891c: beq       #0xe078940    ; -> 0xe078940
0e07891e: cmp       r3, #2
0e078920: beq       #0xe078932    ; -> 0xe078932
0e078922: cbnz      r3, #0xe078928    ; -> 0xe078928
0e078924: cmp       r0, #1
0e078926: beq       #0xe0788e2    ; -> 0xe0788e2

; loc_0e078928
0e078928: add.w     r0, r7, #0xc
0e07892c: bl        #0xe081470    ; -> 0xe081470
0e078930: b         #0xe0788e2    ; -> 0xe0788e2

; loc_0e078932
0e078932: cmp       r0, #2

; loc_0e078934
0e078934: ite       ne
0e078936: movs      r0, #0
0e078938: movs      r0, #1
0e07893a: cmp       r0, #0
0e07893c: bne       #0xe0788e2    ; -> 0xe0788e2
0e07893e: b         #0xe078928    ; -> 0xe078928

; loc_0e078940
0e078940: cmp       r0, #3
0e078942: b         #0xe078934    ; -> 0xe078934

; loc_0e078944
0e078944: ldr       r3, [sp, #0x10]
0e078946: ldrh      r3, [r3, #0x1a]
0e078948: ubfx      r3, r3, #0, #0xb
0e07894c: udiv      r2, r1, r3
0e078950: mls       r2, r3, r2, r1
0e078954: cmp       r2, #0
0e078956: bne       #0xe0788e2    ; -> 0xe0788e2
0e078958: add.w     r0, r7, #0xc
0e07895c: bl        #0xe08148e    ; -> 0xe08148e
0e078960: cmp       r0, #0
0e078962: beq       #0xe0788e2    ; -> 0xe0788e2
0e078964: mov       r1, r7
0e078966: mov       r0, r4
0e078968: ldr       r2, [sp, #0x10]
0e07896a: bl        #0xe077ba8    ; -> 0xe077ba8
0e07896e: b         #0xe078854    ; -> 0xe078854

; loc_0e078970
0e078970: rbit      r6, r7
0e078974: clz       r6, r6
0e078978: ldr       r0, [r4, #4]
0e07897a: orr       r1, r6, #0x80
0e07897e: bl        #0xe0830aa    ; -> 0xe0830aa
0e078982: ldr       r3, [r0]
0e078984: ldr       r2, [pc, #0xf0]
0e078986: bic       r3, r3, #0x7f007f00
0e07898a: bic       r3, r3, #0xf30000
0e07898e: bic       r3, r3, #0xff
0e078992: cmp       r3, r2
0e078994: lsl.w     r6, sl, r6
0e078998: bne       #0xe0789b0    ; -> 0xe0789b0
0e07899a: mov       r0, r4
0e07899c: bl        #0xe08284e    ; -> 0xe08284e
0e0789a0: movs      r3, #0
0e0789a2: mov       r1, r0
0e0789a4: mov       r2, r3
0e0789a6: mov       r0, r4
0e0789a8: bl        #0xe083900    ; -> 0xe083900
0e0789ac: orrs      r5, r6
0e0789ae: uxth      r5, r5

; loc_0e0789b0
0e0789b0: bic.w     r7, r7, r6
0e0789b4: b         #0xe0784f2    ; -> 0xe0784f2

; loc_0e0789b6
0e0789b6: rbit      r1, r7
0e0789ba: ldr       r0, [r4, #4]
0e0789bc: clz       r1, r1
0e0789c0: bl        #0xe0830aa    ; -> 0xe0830aa
0e0789c4: ldr       r3, [r0]
0e0789c6: lsl.w     sb, sl, r1
0e0789ca: bic       r3, r3, #0x7f007f00
0e0789ce: bic       r3, r3, #0xf20000
0e0789d2: bic       r3, r3, #0xff
0e0789d6: cmp       r5, r3
0e0789d8: bne       #0xe0789f2    ; -> 0xe0789f2
0e0789da: mov       r0, r4
0e0789dc: bl        #0xe08284e    ; -> 0xe08284e
0e0789e0: movs      r3, #0
0e0789e2: mov       r1, r0
0e0789e4: mov       r2, r3
0e0789e6: mov       r0, r4
0e0789e8: bl        #0xe083900    ; -> 0xe083900
0e0789ec: orr.w     r6, r6, sb
0e0789f0: uxth      r6, r6

; loc_0e0789f2
0e0789f2: bic.w     r7, r7, sb
0e0789f6: b         #0xe078532    ; -> 0xe078532

; loc_0e0789f8
0e0789f8: rbit      r2, r0
0e0789fc: clz       r2, r2
0e078a00: lsl.w     r3, sb, r2
0e078a04: mvns      r3, r3
0e078a06: uxth      r1, r3
0e078a08: ands      r3, r0
0e078a0a: strh.w    r3, [r5, #0x33c]
0e078a0e: add.w     ip, r6, r2, lsl #5
0e078a12: ldr.w     r3, [ip, #0xb00]
0e078a16: cmp       r3, #0
0e078a18: blt       #0xe078a6c    ; -> 0xe078a6c
0e078a1a: ldrh.w    r0, [r5, #0x33a]
0e078a1e: lsr.w     lr, r0, r2
0e078a22: tst.w     lr, #1
0e078a26: itt       ne
0e078a28: ands      r0, r1
0e078a2a: strh.w    r0, [r5, #0x33a]
0e078a2e: ldrh.w    r0, [r5, #0x33e]
0e078a32: lsrs      r0, r2
0e078a34: lsls      r0, r0, #0x1f
0e078a36: bpl.w     #0xe078570    ; -> 0xe078570

; loc_0e078a3a
0e078a3a: ldrh.w    r0, [r5, #0x33e]
0e078a3e: lsr.w     lr, r0, r2
0e078a42: tst.w     lr, #1
0e078a46: ittet     ne
0e078a48: orr       r3, r3, #0x200000
0e078a4c: ands      r1, r0
0e078a4e: orr       r3, r3, #0x8000000
0e078a52: strh.w    r1, [r5, #0x33e]
0e078a56: str.w     r3, [ip, #0xb00]
0e078a5a: cmp       r2, #0
0e078a5c: bne.w     #0xe078570    ; -> 0xe078570
0e078a60: mov.w     r1, #0x10000
0e078a64: mov       r0, r8
0e078a66: bl        #0xe083174    ; -> 0xe083174
0e078a6a: b         #0xe078570    ; -> 0xe078570

; loc_0e078a6c
0e078a6c: cmp       r2, #0
0e078a6e: beq       #0xe078a3a    ; -> 0xe078a3a
0e078a70: orr       r3, r3, #0x40000000
0e078a74: b         #0xe078a3a    ; -> 0xe078a3a
```

## `0xe07d2e8` — source_heap_init

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07d2e8`–`0xe07d30c`（36 B）；search_limit=`0xe07d3e0`；指令 12 条 / 28 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e07d2e8: push      {r3, r4, r5, lr}
0e07d2ea: ldr       r4, [pc, #0x18]
0e07d2ec: ldr       r5, [pc, #0x18]

; loc_0e07d2ee
0e07d2ee: cmp       r4, r5
0e07d2f0: blo       #0xe07d2f6    ; -> 0xe07d2f6
0e07d2f2: movs      r0, #0
0e07d2f4: pop       {r3, r4, r5, pc}

; loc_0e07d2f6
0e07d2f6: mov       r0, r4
0e07d2f8: ldrd      r1, r2, [r4, #4]
0e07d2fc: bl        #0xe0854f6    ; -> 0xe0854f6
0e07d300: adds      r4, #0x14
0e07d302: b         #0xe07d2ee    ; -> 0xe07d2ee
```

## `0xe07d3e0` — msgq_put

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07d3e0`–`0xe07d494`（180 B）；search_limit=`0xe07d494`；指令 67 条 / 174 B
- 调用 7 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e07d3e0: push.w    {r0, r1, r4, r5, r6, r7, r8, lr}
0e07d3e4: mov       r4, r0
0e07d3e6: mov       r6, r1
0e07d3e8: add.w     r8, r0, #8
0e07d3ec: mrs       r7, basepri
0e07d3f0: movs      r1, #0x60
0e07d3f2: msr       basepri_max, r1
0e07d3f6: isb       sy
0e07d3fa: ldr       r0, [r0, #0x20]
0e07d3fc: ldr       r1, [r4, #0xc]
0e07d3fe: cmp       r0, r1
0e07d400: bhs       #0xe07d46c    ; -> 0xe07d46c
0e07d402: ldr       r5, [r4]
0e07d404: cmp       r4, r5
0e07d406: beq       #0xe07d43e    ; -> 0xe07d43e
0e07d408: cbz       r5, #0xe07d43e    ; -> 0xe07d43e
0e07d40a: mov       r0, r5
0e07d40c: bl        #0xe0855e2    ; -> 0xe0855e2
0e07d410: add.w     r0, r5, #0x18
0e07d414: bl        #0xe085c28    ; -> ordinary_timeout_unlink_no_link_boundary
0e07d418: ldr       r2, [r4, #8]
0e07d41a: movs      r4, #0
0e07d41c: mov       r1, r6
0e07d41e: ldr       r0, [r5, #0x10]
0e07d420: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e07d424: mov       r0, r5
0e07d426: str.w     r4, [r5, #0x88]
0e07d42a: bl        #0xe085a66    ; -> 0xe085a66
0e07d42e: mov       r0, r8
0e07d430: mov       r1, r7
0e07d432: bl        #0xe07e098    ; -> 0xe07e098
0e07d436: mov       r0, r4

; loc_0e07d438
0e07d438: add       sp, #8
0e07d43a: pop.w     {r4, r5, r6, r7, r8, pc}

; loc_0e07d43e
0e07d43e: ldr       r2, [r4, #8]
0e07d440: mov       r1, r6
0e07d442: ldr       r0, [r4, #0x1c]
0e07d444: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e07d448: movs      r0, #0
0e07d44a: ldr       r3, [r4, #0x1c]
0e07d44c: ldr       r2, [r4, #8]
0e07d44e: add       r3, r2
0e07d450: ldr       r2, [r4, #0x14]
0e07d452: str       r3, [r4, #0x1c]
0e07d454: cmp       r3, r2
0e07d456: itt       eq
0e07d458: ldr       r3, [r4, #0x10]
0e07d45a: str       r3, [r4, #0x1c]
0e07d45c: ldr       r3, [r4, #0x20]
0e07d45e: adds      r3, #1
0e07d460: str       r3, [r4, #0x20]

; loc_0e07d462
0e07d462: msr       basepri, r7
0e07d466: isb       sy
0e07d46a: b         #0xe07d438    ; -> 0xe07d438

; loc_0e07d46c
0e07d46c: orrs.w    r1, r2, r3
0e07d470: beq       #0xe07d488    ; -> 0xe07d488
0e07d472: ldr       r1, [pc, #0x1c]
0e07d474: mov       r0, r8
0e07d476: ldr       r1, [r1, #8]
0e07d478: str       r6, [r1, #0x10]
0e07d47a: strd      r2, r3, [sp]
0e07d47e: mov       r1, r7
0e07d480: mov       r2, r4
0e07d482: bl        #0xe07df70    ; -> 0xe07df70
0e07d486: b         #0xe07d438    ; -> 0xe07d438

; loc_0e07d488
0e07d488: mvn       r0, #0x22
0e07d48c: b         #0xe07d462    ; -> 0xe07d462
```

## `0xe07d494` — msgq_get

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07d494`–`0xe07d55c`（200 B）；search_limit=`0xe07d55c`；指令 78 条 / 194 B
- 调用 7 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e07d494: push      {r0, r1, r2, r4, r5, r6, r7, lr}
0e07d496: mov       r4, r0
0e07d498: mov       r0, r1
0e07d49a: add.w     r7, r4, #8
0e07d49e: mrs       r6, basepri
0e07d4a2: movs      r1, #0x60
0e07d4a4: msr       basepri_max, r1
0e07d4a8: isb       sy
0e07d4ac: ldr       r1, [r4, #0x20]
0e07d4ae: cmp       r1, #0
0e07d4b0: beq       #0xe07d528    ; -> 0xe07d528
0e07d4b2: ldr       r2, [r4, #8]
0e07d4b4: ldr       r1, [r4, #0x18]
0e07d4b6: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e07d4ba: ldr       r3, [r4, #0x18]
0e07d4bc: ldr       r2, [r4, #8]
0e07d4be: ldr       r5, [r4]
0e07d4c0: add       r3, r2
0e07d4c2: ldr       r2, [r4, #0x14]
0e07d4c4: str       r3, [r4, #0x18]
0e07d4c6: cmp       r3, r2
0e07d4c8: itt       eq
0e07d4ca: ldr       r3, [r4, #0x10]
0e07d4cc: str       r3, [r4, #0x18]
0e07d4ce: ldr       r3, [r4, #0x20]
0e07d4d0: cmp       r4, r5
0e07d4d2: add.w     r3, r3, #-1
0e07d4d6: str       r3, [r4, #0x20]
0e07d4d8: beq       #0xe07d544    ; -> 0xe07d544
0e07d4da: mov       r0, r5
0e07d4dc: cmp       r5, #0
0e07d4de: beq       #0xe07d546    ; -> 0xe07d546
0e07d4e0: bl        #0xe0855e2    ; -> 0xe0855e2
0e07d4e4: add.w     r0, r5, #0x18
0e07d4e8: bl        #0xe085c28    ; -> ordinary_timeout_unlink_no_link_boundary
0e07d4ec: ldr       r2, [r4, #8]
0e07d4ee: ldr       r1, [r5, #0x10]
0e07d4f0: ldr       r0, [r4, #0x1c]
0e07d4f2: bl        #0xe0885fc    ; -> ordinary_forward_byte_copy
0e07d4f6: ldr       r3, [r4, #0x1c]
0e07d4f8: ldr       r2, [r4, #8]
0e07d4fa: mov       r0, r5
0e07d4fc: add       r3, r2
0e07d4fe: ldr       r2, [r4, #0x14]
0e07d500: str       r3, [r4, #0x1c]
0e07d502: cmp       r3, r2
0e07d504: itt       eq
0e07d506: ldr       r3, [r4, #0x10]
0e07d508: str       r3, [r4, #0x1c]
0e07d50a: ldr       r3, [r4, #0x20]
0e07d50c: adds      r3, #1
0e07d50e: str       r3, [r4, #0x20]
0e07d510: movs      r4, #0
0e07d512: str.w     r4, [r5, #0x88]
0e07d516: bl        #0xe085a66    ; -> 0xe085a66
0e07d51a: mov       r0, r7
0e07d51c: mov       r1, r6
0e07d51e: bl        #0xe07e098    ; -> 0xe07e098
0e07d522: mov       r0, r4

; loc_0e07d524
0e07d524: add       sp, #0xc
0e07d526: pop       {r4, r5, r6, r7, pc}

; loc_0e07d528
0e07d528: orrs.w    r1, r2, r3
0e07d52c: beq       #0xe07d550    ; -> 0xe07d550
0e07d52e: ldr       r1, [pc, #0x28]
0e07d530: ldr       r1, [r1, #8]
0e07d532: str       r0, [r1, #0x10]
0e07d534: strd      r2, r3, [sp]
0e07d538: mov       r1, r6
0e07d53a: mov       r2, r4
0e07d53c: mov       r0, r7
0e07d53e: bl        #0xe07df70    ; -> 0xe07df70
0e07d542: b         #0xe07d524    ; -> 0xe07d524

; loc_0e07d544
0e07d544: movs      r0, #0

; loc_0e07d546
0e07d546: msr       basepri, r6
0e07d54a: isb       sy
0e07d54e: b         #0xe07d524    ; -> 0xe07d524

; loc_0e07d550
0e07d550: mvn       r0, #0x22
0e07d554: b         #0xe07d546    ; -> 0xe07d546
```

## `0xe07d55c` — ordinary_USB_mutex_lock

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07d55c`–`0xe07d64c`（240 B）；search_limit=`0xe07d64c`；指令 88 条 / 232 B
- 调用 4 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e07d55c: push.w    {r0, r1, r4, r5, r6, r7, r8, lr}
0e07d560: mov       r4, r0
0e07d562: mov       r7, r2
0e07d564: mov       r6, r3
0e07d566: mrs       r8, basepri
0e07d56a: movs      r3, #0x60
0e07d56c: msr       basepri_max, r3
0e07d570: isb       sy
0e07d574: ldr       r3, [r0, #0xc]
0e07d576: ldr       r2, [pc, #0xcc]
0e07d578: cbz       r3, #0xe07d59a    ; -> 0xe07d59a
0e07d57a: ldr       r0, [r0, #8]
0e07d57c: ldr       r1, [r2, #8]
0e07d57e: cmp       r0, r1
0e07d580: beq       #0xe07d5b6    ; -> 0xe07d5b6
0e07d582: orrs.w    r3, r7, r6
0e07d586: bne       #0xe07d5ba    ; -> 0xe07d5ba
0e07d588: msr       basepri, r8
0e07d58c: isb       sy
0e07d590: mvn       r0, #0xf

; loc_0e07d594
0e07d594: add       sp, #8
0e07d596: pop.w     {r4, r5, r6, r7, r8, pc}

; loc_0e07d59a
0e07d59a: ldr       r1, [r2, #8]
0e07d59c: ldrsb.w   r1, [r1, #0xe]

; loc_0e07d5a0
0e07d5a0: adds      r3, #1
0e07d5a2: str       r3, [r4, #0xc]
0e07d5a4: ldr       r3, [r2, #8]
0e07d5a6: str       r1, [r4, #0x10]
0e07d5a8: str       r3, [r4, #8]
0e07d5aa: msr       basepri, r8
0e07d5ae: isb       sy

; loc_0e07d5b2
0e07d5b2: movs      r0, #0
0e07d5b4: b         #0xe07d594    ; -> 0xe07d594

; loc_0e07d5b6
0e07d5b6: ldr       r1, [r4, #0x10]
0e07d5b8: b         #0xe07d5a0    ; -> 0xe07d5a0

; loc_0e07d5ba
0e07d5ba: ldrsb.w   r1, [r1, #0xe]
0e07d5be: ldrsb.w   r3, [r0, #0xe]
0e07d5c2: mvn       r2, #0x7e
0e07d5c6: cmp       r1, r3
0e07d5c8: it        ge
0e07d5ca: mov       r1, r3
0e07d5cc: cmp       r1, r2
0e07d5ce: it        lt
0e07d5d0: mov       r1, r2
0e07d5d2: cmp       r3, r1
0e07d5d4: ble       #0xe07d632    ; -> 0xe07d632
0e07d5d6: bl        #0xe0856a0    ; -> 0xe0856a0
0e07d5da: mov       r5, r0

; loc_0e07d5dc
0e07d5dc: mov       r2, r4
0e07d5de: mov       r1, r8
0e07d5e0: strd      r7, r6, [sp]
0e07d5e4: ldr       r0, [pc, #0x60]
0e07d5e6: bl        #0xe07df70    ; -> 0xe07df70
0e07d5ea: cmp       r0, #0
0e07d5ec: beq       #0xe07d5b2    ; -> 0xe07d5b2
0e07d5ee: mrs       r6, basepri
0e07d5f2: movs      r3, #0x60
0e07d5f4: msr       basepri_max, r3
0e07d5f8: isb       sy
0e07d5fc: ldr       r0, [r4, #8]
0e07d5fe: cbz       r0, #0xe07d636    ; -> 0xe07d636
0e07d600: ldr       r3, [r4]
0e07d602: ldr       r1, [r4, #0x10]
0e07d604: cmp       r4, r3
0e07d606: beq       #0xe07d61e    ; -> 0xe07d61e
0e07d608: cbz       r3, #0xe07d61e    ; -> 0xe07d61e
0e07d60a: ldrsb.w   r3, [r3, #0xe]
0e07d60e: cmp       r1, r3
0e07d610: it        ge
0e07d612: mov       r1, r3
0e07d614: mvn       r3, #0x7e
0e07d618: cmp       r1, r3
0e07d61a: it        lt
0e07d61c: mov       r1, r3

; loc_0e07d61e
0e07d61e: bl        #0xe0856a0    ; -> 0xe0856a0
0e07d622: cbz       r0, #0xe07d636    ; -> 0xe07d636

; loc_0e07d624
0e07d624: mov       r1, r6
0e07d626: ldr       r0, [pc, #0x20]
0e07d628: bl        #0xe07e098    ; -> 0xe07e098

; loc_0e07d62c
0e07d62c: mvn       r0, #0xa
0e07d630: b         #0xe07d594    ; -> 0xe07d594

; loc_0e07d632
0e07d632: movs      r5, #0
0e07d634: b         #0xe07d5dc    ; -> 0xe07d5dc

; loc_0e07d636
0e07d636: cmp       r5, #0
0e07d638: bne       #0xe07d624    ; -> 0xe07d624
0e07d63a: msr       basepri, r6
0e07d63e: isb       sy
0e07d642: b         #0xe07d62c    ; -> 0xe07d62c
```

## `0xe07d64c` — ordinary_USB_mutex_unlock

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07d64c`–`0xe07d6ec`（160 B）；search_limit=`0xe07d6ec`；指令 58 条 / 152 B
- 调用 4 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e07d64c: push      {r3, r4, r5, r6, r7, lr}
0e07d64e: ldr       r3, [r0, #8]
0e07d650: mov       r5, r0
0e07d652: cmp       r3, #0
0e07d654: beq       #0xe07d6d8    ; -> 0xe07d6d8
0e07d656: ldr       r2, [pc, #0x8c]
0e07d658: ldr       r2, [r2, #8]
0e07d65a: cmp       r3, r2
0e07d65c: bne       #0xe07d6de    ; -> 0xe07d6de
0e07d65e: ldr       r3, [r0, #0xc]
0e07d660: cmp       r3, #1
0e07d662: bls       #0xe07d66c    ; -> 0xe07d66c
0e07d664: subs      r3, #1
0e07d666: str       r3, [r0, #0xc]

; loc_0e07d668
0e07d668: movs      r0, #0

; loc_0e07d66a
0e07d66a: pop       {r3, r4, r5, r6, r7, pc}

; loc_0e07d66c
0e07d66c: mrs       r7, basepri
0e07d670: movs      r3, #0x60
0e07d672: msr       basepri_max, r3
0e07d676: isb       sy
0e07d67a: ldr       r1, [r0, #0x10]
0e07d67c: ldr       r0, [r0, #8]
0e07d67e: bl        #0xe0856a0    ; -> 0xe0856a0
0e07d682: ldr       r4, [r5]
0e07d684: cmp       r5, r4
0e07d686: bne       #0xe07d698    ; -> 0xe07d698

; loc_0e07d688
0e07d688: movs      r3, #0
0e07d68a: strd      r3, r3, [r5, #8]
0e07d68e: msr       basepri, r7
0e07d692: isb       sy
0e07d696: b         #0xe07d668    ; -> 0xe07d668

; loc_0e07d698
0e07d698: cmp       r4, #0
0e07d69a: beq       #0xe07d688    ; -> 0xe07d688
0e07d69c: ldrd      r3, r2, [r4]
0e07d6a0: movs      r6, #0
0e07d6a2: str       r3, [r2]
0e07d6a4: str       r2, [r3, #4]
0e07d6a6: ldrb      r3, [r4, #0xd]
0e07d6a8: strd      r6, r6, [r4]
0e07d6ac: bic       r3, r3, #2
0e07d6b0: strb      r3, [r4, #0xd]
0e07d6b2: str       r6, [r4, #8]
0e07d6b4: add.w     r0, r4, #0x18
0e07d6b8: bl        #0xe085c28    ; -> ordinary_timeout_unlink_no_link_boundary
0e07d6bc: str       r4, [r5, #8]
0e07d6be: ldrsb.w   r3, [r4, #0xe]
0e07d6c2: mov       r0, r4
0e07d6c4: str       r3, [r5, #0x10]
0e07d6c6: str.w     r6, [r4, #0x88]
0e07d6ca: bl        #0xe085a66    ; -> 0xe085a66
0e07d6ce: mov       r1, r7
0e07d6d0: ldr       r0, [pc, #0x14]
0e07d6d2: bl        #0xe07e098    ; -> 0xe07e098
0e07d6d6: b         #0xe07d668    ; -> 0xe07d668

; loc_0e07d6d8
0e07d6d8: mvn       r0, #0x15
0e07d6dc: b         #0xe07d66a    ; -> 0xe07d66a

; loc_0e07d6de
0e07d6de: mov.w     r0, #-1
0e07d6e2: b         #0xe07d66a    ; -> 0xe07d66a
```

## `0xe07d6ec` — source_queue_get

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07d6ec`–`0xe07d750`（100 B）；search_limit=`0xe07d750`；指令 37 条 / 96 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`source_get`、`source_queue_get`

```asm
; ENTRY
0e07d6ec: push      {r0, r1, r2, r4, r5, lr}
0e07d6ee: mov       r1, r2
0e07d6f0: mrs       r5, basepri
0e07d6f4: movs      r2, #0x60
0e07d6f6: msr       basepri_max, r2
0e07d6fa: isb       sy
0e07d6fe: ldr       r4, [r0]
0e07d700: cbz       r4, #0xe07d72a    ; -> 0xe07d72a
0e07d702: ldr       r3, [r4]
0e07d704: ldr       r2, [r0, #4]
0e07d706: bic       r3, r3, #3
0e07d70a: cmp       r4, r2
0e07d70c: str       r3, [r0]
0e07d70e: it        eq
0e07d710: str       r3, [r0, #4]
0e07d712: movs      r1, #1
0e07d714: mov       r0, r4
0e07d716: bl        #0xe0857a8    ; -> 0xe0857a8
0e07d71a: mov       r4, r0

; loc_0e07d71c
0e07d71c: msr       basepri, r5
0e07d720: isb       sy

; loc_0e07d724
0e07d724: mov       r0, r4
0e07d726: add       sp, #0xc
0e07d728: pop       {r4, r5, pc}

; loc_0e07d72a
0e07d72a: orrs.w    r2, r1, r3
0e07d72e: beq       #0xe07d71c    ; -> 0xe07d71c
0e07d730: add.w     r2, r0, #8
0e07d734: strd      r1, r3, [sp]
0e07d738: mov       r0, r2
0e07d73a: mov       r1, r5
0e07d73c: bl        #0xe07df70    ; -> 0xe07df70
0e07d740: cmp       r0, #0
0e07d742: bne       #0xe07d724    ; -> 0xe07d724
0e07d744: ldr       r3, [pc, #4]
0e07d746: ldr       r3, [r3, #8]
0e07d748: ldr       r4, [r3, #0x10]
0e07d74a: b         #0xe07d724    ; -> 0xe07d724
```

## `0xe07d750` — ordinary_SPI_completion_sem_give

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07d750`–`0xe07d7b8`（104 B）；search_limit=`0xe07db68`；指令 35 条 / 100 B
- 调用 2 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e07d750: push      {r4, r5, r6, lr}
0e07d752: mrs       r6, basepri
0e07d756: movs      r3, #0x60
0e07d758: msr       basepri_max, r3
0e07d75c: isb       sy
0e07d760: ldr       r4, [r0]
0e07d762: cmp       r0, r4
0e07d764: beq       #0xe07d79e    ; -> 0xe07d79e
0e07d766: cbz       r4, #0xe07d79e    ; -> 0xe07d79e
0e07d768: ldrd      r3, r2, [r4]
0e07d76c: movs      r5, #0
0e07d76e: str       r3, [r2]
0e07d770: str       r2, [r3, #4]
0e07d772: ldrb      r3, [r4, #0xd]
0e07d774: strd      r5, r5, [r4]
0e07d778: bic       r3, r3, #2
0e07d77c: strb      r3, [r4, #0xd]
0e07d77e: str       r5, [r4, #8]
0e07d780: add.w     r0, r4, #0x18
0e07d784: bl        #0xe085c28    ; -> ordinary_timeout_unlink_no_link_boundary
0e07d788: mov       r0, r4
0e07d78a: str.w     r5, [r4, #0x88]
0e07d78e: bl        #0xe085a66    ; -> 0xe085a66
0e07d792: mov       r1, r6
0e07d794: pop.w     {r4, r5, r6, lr}
0e07d798: ldr       r0, [pc, #0x18]
0e07d79a: b.w       #0xe07e098    ; -> 0xe07e098

; loc_0e07d79e
0e07d79e: ldrd      r3, r2, [r0, #8]
0e07d7a2: cmp       r2, r3
0e07d7a4: it        ne
0e07d7a6: adds      r3, #1
0e07d7a8: str       r3, [r0, #8]
0e07d7aa: msr       basepri, r6
0e07d7ae: isb       sy
0e07d7b2: pop       {r4, r5, r6, pc}
```

## `0xe07db68` — ordinary_delayable_work_reschedule

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07db68`–`0xe07dbc4`（92 B）；search_limit=`0xe07dcfc`；指令 32 条 / 86 B
- 调用 3 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_work_timeout_submit`、`ordinary_delayable_work_reschedule`

```asm
; ENTRY
0e07db68: push      {r0, r1, r2, r4, r5, r6, r7, lr}
0e07db6a: mov       r4, r1
0e07db6c: mov       r6, r2
0e07db6e: mov       r5, r3
0e07db70: str       r0, [sp, #4]
0e07db72: mrs       r7, basepri
0e07db76: movs      r3, #0x60
0e07db78: msr       basepri_max, r3
0e07db7c: isb       sy
0e07db80: mov       r0, r1
0e07db82: bl        #0xe085830    ; -> ordinary_unschedule_helper
0e07db86: orrs.w    r3, r5, r6
0e07db8a: bne       #0xe07dba0    ; -> 0xe07dba0
0e07db8c: mov       r0, r4
0e07db8e: add       r1, sp, #4
0e07db90: bl        #0xe07d9c4    ; -> 0xe07d9c4

; loc_0e07db94
0e07db94: msr       basepri, r7
0e07db98: isb       sy
0e07db9c: add       sp, #0xc
0e07db9e: pop       {r4, r5, r6, r7, pc}

; loc_0e07dba0
0e07dba0: ldr       r3, [r4, #0xc]
0e07dba2: mov       r2, r6
0e07dba4: orr       r3, r3, #8
0e07dba8: str       r3, [r4, #0xc]
0e07dbaa: ldr       r3, [sp, #4]
0e07dbac: ldr       r1, [pc, #0x10]
0e07dbae: str       r3, [r4, #0x28]
0e07dbb0: add.w     r0, r4, #0x10
0e07dbb4: mov       r3, r5
0e07dbb6: bl        #0xe07e670    ; -> ordinary_kernel_timeout_insert_prefix
0e07dbba: movs      r0, #1
0e07dbbc: b         #0xe07db94    ; -> 0xe07db94
```

## `0xe07dcfc` — ready_list_select

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07dcfc`–`0xe07dd80`（132 B）；search_limit=`0xe07de80`；指令 56 条 / 128 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e07dcfc: push      {r4, r5, r6, lr}
0e07dcfe: ldrsb.w   r2, [r0, #0xd]
0e07dd02: ldrb      r3, [r0, #0xd]
0e07dd04: cmp       r2, #0
0e07dd06: blt       #0xe07dd76    ; -> 0xe07dd76
0e07dd08: lsls      r1, r3, #0x1b
0e07dd0a: bne       #0xe07dd76    ; -> 0xe07dd76
0e07dd0c: ldr       r4, [pc, #0x6c]
0e07dd0e: orn       r3, r3, #0x7f
0e07dd12: mov       r2, r4
0e07dd14: strb      r3, [r0, #0xd]
0e07dd16: ldr       r3, [r2, #0x1c]!
0e07dd1a: ldr       r1, [r4, #0x20]
0e07dd1c: cmp       r3, r2
0e07dd1e: bne       #0xe07dd30    ; -> 0xe07dd30

; loc_0e07dd20
0e07dd20: strd      r2, r1, [r0]
0e07dd24: str       r0, [r1]
0e07dd26: str       r0, [r4, #0x20]
0e07dd28: b         #0xe07dd4e    ; -> 0xe07dd4e

; loc_0e07dd2a
0e07dd2a: cmp       r1, r3
0e07dd2c: beq       #0xe07dd20    ; -> 0xe07dd20
0e07dd2e: ldr       r3, [r3]

; loc_0e07dd30
0e07dd30: cmp       r3, #0
0e07dd32: beq       #0xe07dd20    ; -> 0xe07dd20
0e07dd34: ldrsb.w   r5, [r0, #0xe]
0e07dd38: ldrsb.w   r6, [r3, #0xe]
0e07dd3c: cmp       r5, r6
0e07dd3e: beq       #0xe07dd2a    ; -> 0xe07dd2a
0e07dd40: cmp       r6, r5
0e07dd42: ble       #0xe07dd2a    ; -> 0xe07dd2a
0e07dd44: ldr       r1, [r3, #4]
0e07dd46: strd      r3, r1, [r0]
0e07dd4a: str       r0, [r1]
0e07dd4c: str       r0, [r3, #4]

; loc_0e07dd4e
0e07dd4e: ldr       r5, [r4, #0x1c]
0e07dd50: cmp       r5, r2
0e07dd52: beq       #0xe07dd56    ; -> 0xe07dd56
0e07dd54: cbnz      r5, #0xe07dd58    ; -> 0xe07dd58

; loc_0e07dd56
0e07dd56: ldr       r5, [r4, #0xc]

; loc_0e07dd58
0e07dd58: ldr       r3, [r4, #8]
0e07dd5a: ldrb      r2, [r3, #0xd]
0e07dd5c: lsls      r2, r2, #0x1b
0e07dd5e: bne       #0xe07dd6a    ; -> 0xe07dd6a
0e07dd60: ldrh      r2, [r3, #0xe]
0e07dd62: cmp       r2, #0x7f
0e07dd64: bls       #0xe07dd6a    ; -> 0xe07dd6a
0e07dd66: ldr       r2, [r5, #0x18]
0e07dd68: cbz       r2, #0xe07dd78    ; -> 0xe07dd78

; loc_0e07dd6a
0e07dd6a: cmp       r3, r5
0e07dd6c: beq       #0xe07dd74    ; -> 0xe07dd74
0e07dd6e: mov       r0, r5
0e07dd70: bl        #0xe07e528    ; -> 0xe07e528

; loc_0e07dd74
0e07dd74: str       r5, [r4, #0x18]

; loc_0e07dd76
0e07dd76: pop       {r4, r5, r6, pc}

; loc_0e07dd78
0e07dd78: str       r3, [r4, #0x18]
0e07dd7a: b         #0xe07dd76    ; -> 0xe07dd76
```

## `0xe07de80` — ordinary_thread_self_suspend_marker_prefix

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07de80`–`0xe07df70`（240 B）；search_limit=`0xe07e0bc`；指令 87 条 / 232 B
- 调用 4 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e07de80: push      {r3, r4, r5, r6, r7, lr}
0e07de82: ldr       r4, [pc, #0xe4]
0e07de84: mov       r7, r0
0e07de86: ldr       r2, [r4, #8]
0e07de88: cmp       r2, r0
0e07de8a: bne       #0xe07ded6    ; -> 0xe07ded6
0e07de8c: mrs       r3, ipsr
0e07de90: cbnz      r3, #0xe07ded6    ; -> 0xe07ded6
0e07de92: mrs       r6, basepri
0e07de96: movs      r3, #0x60
0e07de98: msr       basepri_max, r3
0e07de9c: isb       sy
0e07dea0: ldrb      r3, [r2, #0xd]
0e07dea2: and       r3, r3, #0x7f
0e07dea6: orr       r3, r3, #0x10
0e07deaa: strb      r3, [r2, #0xd]
0e07deac: bl        #0xe0859f2    ; -> 0xe0859f2
0e07deb0: mov       r3, r4
0e07deb2: ldr       r5, [r3, #0x1c]!
0e07deb6: cmp       r5, r3
0e07deb8: beq       #0xe07debc    ; -> 0xe07debc
0e07deba: cbnz      r5, #0xe07debe    ; -> 0xe07debe

; loc_0e07debc
0e07debc: ldr       r5, [r4, #0xc]

; loc_0e07debe
0e07debe: ldr       r3, [r4, #8]
0e07dec0: cmp       r5, r3
0e07dec2: beq       #0xe07deca    ; -> 0xe07deca
0e07dec4: mov       r0, r5
0e07dec6: bl        #0xe07e528    ; -> 0xe07e528

; loc_0e07deca
0e07deca: mov       r0, r6
0e07decc: str       r5, [r4, #0x18]

; loc_0e07dece
0e07dece: pop.w     {r3, r4, r5, r6, r7, lr}
0e07ded2: b.w       #0xe07dcc8    ; -> 0xe07dcc8

; loc_0e07ded6
0e07ded6: mrs       r5, basepri
0e07deda: movs      r3, #0x60
0e07dedc: msr       basepri_max, r3
0e07dee0: isb       sy
0e07dee4: ldrb      r3, [r7, #0xd]
0e07dee6: lsls      r1, r3, #0x1b
0e07dee8: bpl       #0xe07def4    ; -> 0xe07def4

; loc_0e07deea
0e07deea: msr       basepri, r5
0e07deee: isb       sy
0e07def2: pop       {r3, r4, r5, r6, r7, pc}

; loc_0e07def4
0e07def4: lsrs      r1, r3, #7
0e07def6: orr       r2, r3, #0x10
0e07defa: bne       #0xe07df30    ; -> 0xe07df30
0e07defc: strb      r2, [r7, #0xd]

; loc_0e07defe
0e07defe: ldr       r6, [r4, #0x1c]
0e07df00: ldr       r3, [pc, #0x68]
0e07df02: cmp       r6, r3
0e07df04: beq       #0xe07df08    ; -> 0xe07df08
0e07df06: cbnz      r6, #0xe07df0a    ; -> 0xe07df0a

; loc_0e07df08
0e07df08: ldr       r6, [r4, #0xc]

; loc_0e07df0a
0e07df0a: ldr       r3, [r4, #8]
0e07df0c: cmp       r3, r6
0e07df0e: beq       #0xe07df16    ; -> 0xe07df16
0e07df10: mov       r0, r6
0e07df12: bl        #0xe07e528    ; -> 0xe07e528

; loc_0e07df16
0e07df16: ldr       r3, [r4, #8]
0e07df18: str       r6, [r4, #0x18]
0e07df1a: cmp       r7, r3
0e07df1c: bne       #0xe07deea    ; -> 0xe07deea
0e07df1e: mrs       r3, ipsr
0e07df22: cmp       r3, #0
0e07df24: bne       #0xe07deea    ; -> 0xe07deea
0e07df26: ldrb      r2, [r7, #0xc]
0e07df28: lsls      r2, r2, #0x1f
0e07df2a: bmi       #0xe07df42    ; -> 0xe07df42
0e07df2c: mov       r0, r5
0e07df2e: b         #0xe07dece    ; -> 0xe07dece

; loc_0e07df30
0e07df30: and       r3, r3, #0x7f
0e07df34: orr       r3, r3, #0x10
0e07df38: mov       r0, r7
0e07df3a: strb      r3, [r7, #0xd]
0e07df3c: bl        #0xe0859f2    ; -> 0xe0859f2
0e07df40: b         #0xe07defe    ; -> 0xe07defe

; loc_0e07df42
0e07df42: msr       basepri, r5
0e07df46: isb       sy
0e07df4a: msr       basepri, r3
0e07df4e: isb       sy
0e07df52: movs      r3, #4
0e07df54: mov       r0, r3
0e07df56: svc       #2
0e07df58: mrs       r0, basepri
0e07df5c: movs      r3, #0x60
0e07df5e: msr       basepri_max, r3
0e07df62: isb       sy
0e07df66: b         #0xe07dece    ; -> 0xe07dece
```

## `0xe07e0bc` — ordinary_thread_resume_marker_prefix

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07e0bc`–`0xe07e0f8`（60 B）；search_limit=`0xe07e670`；指令 18 条 / 54 B
- 调用 1 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e07e0bc: push      {r4, lr}
0e07e0be: mrs       r4, basepri
0e07e0c2: movs      r2, #0x60
0e07e0c4: msr       basepri_max, r2
0e07e0c8: isb       sy
0e07e0cc: ldrb      r2, [r0, #0xd]
0e07e0ce: lsls      r1, r2, #0x1b
0e07e0d0: bmi       #0xe07e0dc    ; -> 0xe07e0dc
0e07e0d2: msr       basepri, r4
0e07e0d6: isb       sy
0e07e0da: pop       {r4, pc}

; loc_0e07e0dc
0e07e0dc: bic       r2, r2, #0x10
0e07e0e0: strb      r2, [r0, #0xd]
0e07e0e2: bl        #0xe07dcfc    ; -> ready_list_select
0e07e0e6: mov       r1, r4
0e07e0e8: pop.w     {r4, lr}
0e07e0ec: ldr       r0, [pc, #4]
0e07e0ee: b.w       #0xe07e098    ; -> 0xe07e098
```

## `0xe07e670` — ordinary_kernel_timeout_insert_prefix

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07e670`–`0xe07e794`（292 B）；search_limit=`0xe07ea68`；指令 94 条 / 278 B
- 调用 6 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e07e670: cmp.w     r3, #-1
0e07e674: it        eq
0e07e676: cmp.w     r2, #-1
0e07e67a: push.w    {r3, r4, r5, r6, r7, r8, sb, sl, fp, lr}
0e07e67e: mov       r4, r0
0e07e680: mov       sb, r3
0e07e682: mov       r5, r2
0e07e684: mov       r7, r3
0e07e686: beq       #0xe07e780    ; -> 0xe07e780
0e07e688: str       r1, [r0, #8]
0e07e68a: mrs       r8, basepri
0e07e68e: movs      r3, #0x60
0e07e690: msr       basepri_max, r3
0e07e694: isb       sy
0e07e698: adds      r2, #1
0e07e69a: sbcs      r3, sb, #-1
0e07e69e: ldr.w     sl, [pc, #0xe8]
0e07e6a2: blt       #0xe07e6e6    ; -> 0xe07e6e6
0e07e6a4: bl        #0xe07e624    ; -> 0xe07e624
0e07e6a8: ldrd      r2, r7, [sl]
0e07e6ac: adds      r5, #1
0e07e6ae: adc       sb, sb, #0
0e07e6b2: adds      r5, r5, r0
0e07e6b4: adc.w     r3, sb, r0, asr #31
0e07e6b8: mov       r6, r0
0e07e6ba: mov.w     sb, #1
0e07e6be: strd      r5, r3, [r4, #0x10]
0e07e6c2: adds      r5, r5, r2
0e07e6c4: adc.w     r7, r3, r7

; loc_0e07e6c8
0e07e6c8: bl        #0xe07e614    ; -> 0xe07e614
0e07e6cc: mov       r3, r0
0e07e6ce: ldr.w     lr, [pc, #0xbc]
0e07e6d2: ldr.w     sl, [lr, #4]

; loc_0e07e6d6
0e07e6d6: cbnz      r3, #0xe07e714    ; -> 0xe07e714

; loc_0e07e6d8
0e07e6d8: strd      lr, sl, [r4]
0e07e6dc: str.w     r4, [sl]
0e07e6e0: str.w     r4, [lr, #4]
0e07e6e4: b         #0xe07e738    ; -> 0xe07e738

; loc_0e07e6e6
0e07e6e6: mvn       r3, #1
0e07e6ea: ldrd      r1, r2, [sl]
0e07e6ee: subs      r3, r3, r1
0e07e6f0: mov.w     r1, #-1
0e07e6f4: sbc.w     r2, r1, r2
0e07e6f8: subs      r3, r3, r5
0e07e6fa: sbc.w     r2, r2, sb
0e07e6fe: cmp       r3, #1
0e07e700: sbcs      r1, r2, #0
0e07e704: itt       lt
0e07e706: movs      r3, #1
0e07e708: movs      r2, #0
0e07e70a: mov.w     sb, #0
0e07e70e: strd      r3, r2, [r0, #0x10]
0e07e712: b         #0xe07e6c8    ; -> 0xe07e6c8

; loc_0e07e714
0e07e714: ldrd      r1, ip, [r3, #0x10]
0e07e718: ldrd      r2, r0, [r4, #0x10]
0e07e71c: cmp       r2, r1
0e07e71e: sbcs.w    fp, r0, ip
0e07e722: bge       #0xe07e76e    ; -> 0xe07e76e
0e07e724: subs      r1, r1, r2
0e07e726: ldr       r2, [r3, #4]
0e07e728: sbc.w     r0, ip, r0
0e07e72c: strd      r1, r0, [r3, #0x10]
0e07e730: strd      r3, r2, [r4]
0e07e734: str       r4, [r2]
0e07e736: str       r4, [r3, #4]

; loc_0e07e738
0e07e738: bl        #0xe07e614    ; -> 0xe07e614
0e07e73c: cmp       r4, r0
0e07e73e: bne       #0xe07e75e    ; -> 0xe07e75e
0e07e740: ldr       r3, [pc, #0x4c]
0e07e742: ldr       r3, [r3]
0e07e744: cbnz      r3, #0xe07e75e    ; -> 0xe07e75e
0e07e746: cmp.w     sb, #0
0e07e74a: bne       #0xe07e752    ; -> 0xe07e752
0e07e74c: bl        #0xe07e624    ; -> 0xe07e624
0e07e750: mov       r6, r0

; loc_0e07e752
0e07e752: mov       r0, r6
0e07e754: bl        #0xe085bfa    ; -> 0xe085bfa
0e07e758: movs      r1, #0
0e07e75a: bl        #0xe07a3f0    ; -> 0xe07a3f0

; loc_0e07e75e
0e07e75e: msr       basepri, r8
0e07e762: isb       sy

; loc_0e07e766
0e07e766: mov       r0, r5
0e07e768: mov       r1, r7
0e07e76a: pop.w     {r3, r4, r5, r6, r7, r8, sb, sl, fp, pc}

; loc_0e07e76e
0e07e76e: subs      r2, r2, r1
0e07e770: sbc.w     r0, r0, ip
0e07e774: cmp       sl, r3
0e07e776: strd      r2, r0, [r4, #0x10]
0e07e77a: beq       #0xe07e6d8    ; -> 0xe07e6d8
0e07e77c: ldr       r3, [r3]
0e07e77e: b         #0xe07e6d6    ; -> 0xe07e6d6

; loc_0e07e780
0e07e780: movs      r5, #0
0e07e782: mov       r7, r5
0e07e784: b         #0xe07e766    ; -> 0xe07e766
```

## `0xe07ea68` — source_alloc

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07ea68`–`0xe07ea7c`（20 B）；search_limit=`0xe07eee0`；指令 5 条 / 12 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e07ea68: mov       r2, r0
0e07ea6a: movs      r1, #0
0e07ea6c: ldr       r3, [pc, #4]
0e07ea6e: ldr       r0, [pc, #8]
0e07ea70: b.w       #0xe085e5c    ; -> 0xe085e5c
```

## `0xe07eee0` — existing normal producer guard and shared side-byte store

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07eee0`–`0xe07ef64`（132 B）；search_limit=`0xe07ef64`；指令 45 条 / 102 B
- 调用 3 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`motion_producer`、`existing normal producer guard and shared side-byte store`

```asm
; ENTRY
0e07eee0: push      {r0, r1, r4, lr}
0e07eee2: ldr       r3, [pc, #0x64]
0e07eee4: mov       r4, r0
0e07eee6: ldrb      r3, [r3]
0e07eee8: cbz       r3, #0xe07ef3a    ; -> 0xe07ef3a
0e07eeea: cbz       r0, #0xe07ef3a    ; -> 0xe07ef3a
0e07eeec: cbz       r1, #0xe07ef3a    ; -> 0xe07ef3a
0e07eeee: movs      r1, #0
0e07eef0: ldr       r0, [pc, #0x58]
0e07eef2: bl        #0xe087d88    ; -> 0xe087d88
0e07eef6: ldrb      r2, [r4, #1]
0e07eef8: ldr       r3, [pc, #0x54]
0e07eefa: ldr       r1, [pc, #0x58]
0e07eefc: strb      r2, [r3]
0e07eefe: ldrb      r2, [r4]
0e07ef00: mvn.w     r3, r2, lsr #5
0e07ef04: and       r3, r3, #1
0e07ef08: strb      r3, [r1]
0e07ef0a: ldr       r3, [pc, #0x4c]
0e07ef0c: lsrs      r2, r2, #7
0e07ef0e: strb      r2, [r3]
0e07ef10: ldrb      r2, [r4]
0e07ef12: ubfx      r2, r2, #3, #1
0e07ef16: strb      r2, [r3, #1]
0e07ef18: ldrh      r2, [r4, #2]
0e07ef1a: strh      r2, [r3, #2]
0e07ef1c: ldrh      r2, [r4, #4]
0e07ef1e: strh      r2, [r3, #4]
0e07ef20: ldr       r3, [pc, #0x38]
0e07ef22: ldr       r3, [r3]
0e07ef24: cbz       r3, #0xe07ef3a    ; -> 0xe07ef3a
0e07ef26: movs      r3, #0xff
0e07ef28: ldr       r4, [pc, #0x34]
0e07ef2a: str       r3, [sp, #4]

; loc_0e07ef2c
0e07ef2c: movs      r2, #0
0e07ef2e: movs      r3, #0
0e07ef30: mov       r0, r4
0e07ef32: add       r1, sp, #4
0e07ef34: bl        #0xe087d84    ; -> 0xe087d84
0e07ef38: cbnz      r0, #0xe07ef3e    ; -> 0xe07ef3e

; loc_0e07ef3a
0e07ef3a: add       sp, #8
0e07ef3c: pop       {r4, pc}

; loc_0e07ef3e
0e07ef3e: mov       r0, r4
0e07ef40: bl        #0xe087d66    ; -> 0xe087d66
0e07ef44: b         #0xe07ef2c    ; -> 0xe07ef2c
```

## `0xe07ef64` — motion_worker

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07ef64`–`0xe07ef94`（48 B）；search_limit=`0xe07efbc`；指令 15 条 / 36 B
- 调用 1 条；返回点 0 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e07ef64: push      {r0, r1, r4, r5, r6, lr}
0e07ef66: ldr       r6, [pc, #0x20]
0e07ef68: ldr       r5, [pc, #0x20]
0e07ef6a: ldr       r4, [pc, #0x24]

; loc_0e07ef6c
0e07ef6c: mov.w     r3, #-1
0e07ef70: mov.w     r2, #-1
0e07ef74: mov       r0, r6
0e07ef76: add       r1, sp, #4
0e07ef78: bl        #0xe07d494    ; -> msgq_get
0e07ef7c: ldr       r3, [r5]
0e07ef7e: cmp       r3, #0
0e07ef80: beq       #0xe07ef6c    ; -> 0xe07ef6c
0e07ef82: mov       r0, r4
0e07ef84: blx       r3
0e07ef86: b         #0xe07ef6c    ; -> 0xe07ef6c
```

## `0xe07efbc` — ordinary_mode4_launch_prefix

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe07efbc`–`0xe07f078`（188 B）；search_limit=`0xe07f190`；指令 63 条 / 148 B
- 调用 4 条；返回点 1 个；尾转移 2 条；跳转表 0 个
- 历史别名：`mode4_launch`、`ordinary_mode4_launch_prefix`

```asm
; ENTRY
0e07efbc: push      {r3, r4, r5, lr}
0e07efbe: ldr       r5, [pc, #0x90]
0e07efc0: ldrb      r3, [r5]
0e07efc2: cmp       r3, #0
0e07efc4: beq       #0xe07f030    ; -> 0xe07f030
0e07efc6: ldr       r3, [pc, #0x8c]
0e07efc8: lda       r3, [r3]
0e07efcc: cbnz      r3, #0xe07f030    ; -> 0xe07f030
0e07efce: ldr       r3, [pc, #0x88]
0e07efd0: lda       r4, [r3]
0e07efd4: cbnz      r4, #0xe07f030    ; -> 0xe07f030
0e07efd6: ldr       r3, [pc, #0x84]
0e07efd8: ldrb      r3, [r3]
0e07efda: and       r3, r3, #0xf7
0e07efde: cmp       r3, #0xb7
0e07efe0: bne       #0xe07f002    ; -> 0xe07f002
0e07efe2: ldr       r3, [pc, #0x7c]
0e07efe4: ldrb      r3, [r3]
0e07efe6: cmp       r3, #1
0e07efe8: beq       #0xe07f002    ; -> 0xe07f002
0e07efea: movs      r1, #1
0e07efec: ldr       r0, [pc, #0x74]
0e07efee: bl        #0xe087d88    ; -> 0xe087d88
0e07eff2: movs      r1, #6
0e07eff4: movs      r0, #0x16
0e07eff6: bl        #0xe06dc34    ; -> spi_launch
0e07effa: ldr       r2, [pc, #0x6c]
0e07effc: cbz       r0, #0xe07f024    ; -> 0xe07f024
0e07effe: strb      r4, [r2]
0e07f000: b         #0xe07f030    ; -> 0xe07f030

; loc_0e07f002
0e07f002: ldr       r3, [pc, #0x68]
0e07f004: ldr       r3, [r3]
0e07f006: cbz       r3, #0xe07f00a    ; -> 0xe07f00a
0e07f008: blx       r3

; loc_0e07f00a
0e07f00a: movs      r1, #1
0e07f00c: ldr       r0, [pc, #0x48]
0e07f00e: bl        #0xe087d88    ; -> 0xe087d88
0e07f012: movs      r1, #0
0e07f014: ldr       r0, [pc, #0x4c]
0e07f016: bl        #0xe087d88    ; -> 0xe087d88
0e07f01a: strb      r1, [r5]
0e07f01c: pop.w     {r3, r4, r5, lr}
0e07f020: b.w       #0xe07eeb4    ; -> 0xe07eeb4

; loc_0e07f024
0e07f024: ldrb      r3, [r2]
0e07f026: adds      r3, #1
0e07f028: uxtb      r3, r3
0e07f02a: cmp       r3, #1
0e07f02c: bhi       #0xe07f032    ; -> 0xe07f032
0e07f02e: strb      r3, [r2]

; loc_0e07f030
0e07f030: pop       {r3, r4, r5, pc}

; loc_0e07f032
0e07f032: ldr       r3, [pc, #0x3c]
0e07f034: strb      r0, [r2]
0e07f036: ldr       r3, [r3]
0e07f038: cbz       r3, #0xe07f03c    ; -> 0xe07f03c
0e07f03a: blx       r3

; loc_0e07f03c
0e07f03c: ldr       r3, [pc, #0x34]
0e07f03e: ldr       r3, [r3]
0e07f040: cbz       r3, #0xe07f044    ; -> 0xe07f044
0e07f042: blx       r3

; loc_0e07f044
0e07f044: pop.w     {r3, r4, r5, lr}
0e07f048: movs      r1, #0
0e07f04a: ldr       r0, [pc, #0x18]
0e07f04c: b.w       #0xe087d88    ; -> 0xe087d88
```

## `0xe07f190` — motion_context_init

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`contains_other_catalogue_entry`
- 恢复范围：`0xe07f190`–`0xe07f310`（384 B）；search_limit=`0xe091ea4`；指令 106 条 / 278 B
- 调用 13 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 共享代码：本入口执行体包含 `0xe07f212`、`0xe07f244`

```asm
; ENTRY
0e07f190: push      {r4, r5, r6, r7, lr}
0e07f192: sub       sp, #0x24
0e07f194: cbnz      r0, #0xe07f19c    ; -> 0xe07f19c

; loc_0e07f196
0e07f196: movs      r0, #0

; loc_0e07f198
0e07f198: add       sp, #0x24
0e07f19a: pop       {r4, r5, r6, r7, pc}

; loc_0e07f19c
0e07f19c: mrs       r1, basepri
0e07f1a0: movs      r3, #0x60
0e07f1a2: msr       basepri_max, r3
0e07f1a6: isb       sy
0e07f1aa: ldr.w     r3, [r0, #9]
0e07f1ae: cbz       r3, #0xe07f1b4    ; -> 0xe07f1b4
0e07f1b0: ldr       r2, [pc, #0xf4]
0e07f1b2: str       r3, [r2]

; loc_0e07f1b4
0e07f1b4: ldr.w     r3, [r0, #0x11]
0e07f1b8: cbz       r3, #0xe07f1be    ; -> 0xe07f1be
0e07f1ba: ldr       r2, [pc, #0xf0]
0e07f1bc: str       r3, [r2]

; loc_0e07f1be
0e07f1be: ldr.w     r3, [r0, #0x15]
0e07f1c2: cbz       r3, #0xe07f1c8    ; -> 0xe07f1c8
0e07f1c4: ldr       r2, [pc, #0xe8]
0e07f1c6: str       r3, [r2]

; loc_0e07f1c8
0e07f1c8: ldr.w     r2, [r0, #0x19]
0e07f1cc: ldr       r3, [pc, #0xe4]
0e07f1ce: cbz       r2, #0xe07f1d2    ; -> 0xe07f1d2
0e07f1d0: str       r2, [r3]

; loc_0e07f1d2
0e07f1d2: ldr.w     r2, [r0, #0x1d]
0e07f1d6: cbz       r2, #0xe07f1dc    ; -> 0xe07f1dc
0e07f1d8: ldr       r4, [pc, #0xdc]
0e07f1da: str       r2, [r4]

; loc_0e07f1dc
0e07f1dc: ldr.w     r4, [r0, #1]
0e07f1e0: ldr       r2, [pc, #0xd8]
0e07f1e2: str       r4, [r2]
0e07f1e4: ldr.w     r0, [r0, #5]
0e07f1e8: ldr       r2, [pc, #0xd4]
0e07f1ea: str       r0, [r2]
0e07f1ec: msr       basepri, r1
0e07f1f0: isb       sy
0e07f1f4: ldr       r3, [r3]
0e07f1f6: cbz       r3, #0xe07f1fa    ; -> 0xe07f1fa
0e07f1f8: blx       r3

; loc_0e07f1fa
0e07f1fa: movs      r3, #0xa
0e07f1fc: movs      r2, #0xc
0e07f1fe: ldr       r1, [pc, #0xc4]
0e07f200: ldr       r0, [pc, #0xc4]
0e07f202: bl        #0xe0855fc    ; -> msgq_init
0e07f206: movs      r3, #8
0e07f208: movs      r2, #4
0e07f20a: ldr       r1, [pc, #0xc0]
0e07f20c: ldr       r0, [pc, #0xc0]
0e07f20e: bl        #0xe0855fc    ; -> msgq_init
0e07f212: movs      r6, #0
0e07f214: movs      r7, #0
0e07f216: movs      r4, #0
0e07f218: movs      r3, #7
0e07f21a: mov.w     r2, #0x400
0e07f21e: strd      r3, r4, [sp, #0xc]
0e07f222: strd      r6, r7, [sp, #0x18]
0e07f226: strd      r4, r4, [sp, #4]
0e07f22a: ldr       r3, [pc, #0xa8]
0e07f22c: ldr       r1, [pc, #0xa8]
0e07f22e: str       r4, [sp]
0e07f230: ldr       r0, [pc, #0xa8]
0e07f232: bl        #0xe07dc50    ; -> 0xe07dc50
0e07f236: ldr       r1, [pc, #0xa8]
0e07f238: ldr       r0, [pc, #0xa0]
0e07f23a: bl        #0xe0859ec    ; -> 0xe0859ec
0e07f23e: ldr       r0, [pc, #0x9c]
0e07f240: bl        #0xe07e31c    ; -> 0xe07e31c
0e07f244: movs      r3, #6
0e07f246: mov.w     r2, #0x400
0e07f24a: strd      r4, r3, [sp, #8]
0e07f24e: strd      r6, r7, [sp, #0x18]
0e07f252: strd      r4, r4, [sp]
0e07f256: ldr       r3, [pc, #0x8c]
0e07f258: ldr       r1, [pc, #0x8c]
0e07f25a: str       r4, [sp, #0x10]
0e07f25c: ldr       r0, [pc, #0x8c]
0e07f25e: bl        #0xe07dc50    ; -> 0xe07dc50
0e07f262: ldr       r1, [pc, #0x8c]
0e07f264: ldr       r0, [pc, #0x84]
0e07f266: bl        #0xe0859ec    ; -> 0xe0859ec
0e07f26a: ldr       r0, [pc, #0x80]
0e07f26c: bl        #0xe07e31c    ; -> 0xe07e31c
0e07f270: mov       r1, r4
0e07f272: ldr       r0, [pc, #0x80]
0e07f274: bl        #0xe087d88    ; -> 0xe087d88
0e07f278: bl        #0xe07f078    ; -> 0xe07f078
0e07f27c: cmp       r0, #0
0e07f27e: beq       #0xe07f196    ; -> 0xe07f196
0e07f280: movs      r5, #1
0e07f282: ldr       r3, [pc, #0x74]
0e07f284: mov       r1, r4
0e07f286: strb      r5, [r3]
0e07f288: ldr       r3, [pc, #0x70]
0e07f28a: ldr       r0, [pc, #0x74]
0e07f28c: strb      r4, [r3]
0e07f28e: ldr       r3, [pc, #0x74]
0e07f290: strb      r4, [r3]
0e07f292: bl        #0xe087d88    ; -> 0xe087d88
0e07f296: ldr       r0, [pc, #0x70]
0e07f298: bl        #0xe087d88    ; -> 0xe087d88
0e07f29c: ldr       r0, [pc, #0x6c]
0e07f29e: bl        #0xe087d88    ; -> 0xe087d88
0e07f2a2: mov       r0, r5
0e07f2a4: b         #0xe07f198    ; -> 0xe07f198
```

## `0xe07f212` — motion_queue_init

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`contains_other_catalogue_entry`
- 恢复范围：`0xe07f212`–`0xe07f310`（254 B）；search_limit=`0xe091ea4`；指令 55 条 / 148 B
- 调用 11 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 共享代码：本入口执行体包含 `0xe07f244`
- 被包含：本入口的起始字节也位于 `0xe07f190` 的执行体中

```asm
; ENTRY
0e07f212: movs      r6, #0
0e07f214: movs      r7, #0
0e07f216: movs      r4, #0
0e07f218: movs      r3, #7
0e07f21a: mov.w     r2, #0x400
0e07f21e: strd      r3, r4, [sp, #0xc]
0e07f222: strd      r6, r7, [sp, #0x18]
0e07f226: strd      r4, r4, [sp, #4]
0e07f22a: ldr       r3, [pc, #0xa8]
0e07f22c: ldr       r1, [pc, #0xa8]
0e07f22e: str       r4, [sp]
0e07f230: ldr       r0, [pc, #0xa8]
0e07f232: bl        #0xe07dc50    ; -> 0xe07dc50
0e07f236: ldr       r1, [pc, #0xa8]
0e07f238: ldr       r0, [pc, #0xa0]
0e07f23a: bl        #0xe0859ec    ; -> 0xe0859ec
0e07f23e: ldr       r0, [pc, #0x9c]
0e07f240: bl        #0xe07e31c    ; -> 0xe07e31c
0e07f244: movs      r3, #6
0e07f246: mov.w     r2, #0x400
0e07f24a: strd      r4, r3, [sp, #8]
0e07f24e: strd      r6, r7, [sp, #0x18]
0e07f252: strd      r4, r4, [sp]
0e07f256: ldr       r3, [pc, #0x8c]
0e07f258: ldr       r1, [pc, #0x8c]
0e07f25a: str       r4, [sp, #0x10]
0e07f25c: ldr       r0, [pc, #0x8c]
0e07f25e: bl        #0xe07dc50    ; -> 0xe07dc50
0e07f262: ldr       r1, [pc, #0x8c]
0e07f264: ldr       r0, [pc, #0x84]
0e07f266: bl        #0xe0859ec    ; -> 0xe0859ec
0e07f26a: ldr       r0, [pc, #0x80]
0e07f26c: bl        #0xe07e31c    ; -> 0xe07e31c
0e07f270: mov       r1, r4
0e07f272: ldr       r0, [pc, #0x80]
0e07f274: bl        #0xe087d88    ; -> 0xe087d88
0e07f278: bl        #0xe07f078    ; -> 0xe07f078
0e07f27c: cmp       r0, #0
0e07f27e: beq       #0xe07f196    ; -> 0xe07f196
0e07f280: movs      r5, #1
0e07f282: ldr       r3, [pc, #0x74]
0e07f284: mov       r1, r4
0e07f286: strb      r5, [r3]
0e07f288: ldr       r3, [pc, #0x70]
0e07f28a: ldr       r0, [pc, #0x74]
0e07f28c: strb      r4, [r3]
0e07f28e: ldr       r3, [pc, #0x74]
0e07f290: strb      r4, [r3]
0e07f292: bl        #0xe087d88    ; -> 0xe087d88
0e07f296: ldr       r0, [pc, #0x70]
0e07f298: bl        #0xe087d88    ; -> 0xe087d88
0e07f29c: ldr       r0, [pc, #0x6c]
0e07f29e: bl        #0xe087d88    ; -> 0xe087d88
0e07f2a2: mov       r0, r5
0e07f2a4: b         #0xe07f198    ; -> 0xe07f198
```

## `0xe07f244` — motion_thread_create

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`contained_in_another_entry`
- 恢复范围：`0xe07f244`–`0xe07f310`（204 B）；search_limit=`0xe08006a`；指令 37 条 / 98 B
- 调用 8 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 被包含：本入口的起始字节也位于 `0xe07f190`、`0xe07f212` 的执行体中

```asm
; ENTRY
0e07f244: movs      r3, #6
0e07f246: mov.w     r2, #0x400
0e07f24a: strd      r4, r3, [sp, #8]
0e07f24e: strd      r6, r7, [sp, #0x18]
0e07f252: strd      r4, r4, [sp]
0e07f256: ldr       r3, [pc, #0x8c]
0e07f258: ldr       r1, [pc, #0x8c]
0e07f25a: str       r4, [sp, #0x10]
0e07f25c: ldr       r0, [pc, #0x8c]
0e07f25e: bl        #0xe07dc50    ; -> 0xe07dc50
0e07f262: ldr       r1, [pc, #0x8c]
0e07f264: ldr       r0, [pc, #0x84]
0e07f266: bl        #0xe0859ec    ; -> 0xe0859ec
0e07f26a: ldr       r0, [pc, #0x80]
0e07f26c: bl        #0xe07e31c    ; -> 0xe07e31c
0e07f270: mov       r1, r4
0e07f272: ldr       r0, [pc, #0x80]
0e07f274: bl        #0xe087d88    ; -> 0xe087d88
0e07f278: bl        #0xe07f078    ; -> 0xe07f078
0e07f27c: cmp       r0, #0
0e07f27e: beq       #0xe07f196    ; -> 0xe07f196
0e07f280: movs      r5, #1
0e07f282: ldr       r3, [pc, #0x74]
0e07f284: mov       r1, r4
0e07f286: strb      r5, [r3]
0e07f288: ldr       r3, [pc, #0x70]
0e07f28a: ldr       r0, [pc, #0x74]
0e07f28c: strb      r4, [r3]
0e07f28e: ldr       r3, [pc, #0x74]
0e07f290: strb      r4, [r3]
0e07f292: bl        #0xe087d88    ; -> 0xe087d88
0e07f296: ldr       r0, [pc, #0x70]
0e07f298: bl        #0xe087d88    ; -> 0xe087d88
0e07f29c: ldr       r0, [pc, #0x6c]
0e07f29e: bl        #0xe087d88    ; -> 0xe087d88
0e07f2a2: mov       r0, r5
0e07f2a4: b         #0xe07f198    ; -> 0xe07f198
```

## `0xe08006a` — curve_interpolate

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe08006a`–`0xe08024a`（480 B）；search_limit=`0xe0802e6`；指令 165 条 / 480 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e08006a: mov       r3, r0
0e08006c: push.w    {r4, r5, r6, r7, r8, sb, sl, fp, lr}
0e080070: movs      r0, #0x64
0e080072: sub       sp, #0x24
0e080074: cbz       r3, #0xe080080    ; -> 0xe080080
0e080076: ldrh      r2, [r3, #8]
0e080078: muls      r2, r0, r2
0e08007a: cmp       r2, r1
0e08007c: blo       #0xe080086    ; -> 0xe080086
0e08007e: ldrh      r0, [r3, #0xa]

; loc_0e080080
0e080080: add       sp, #0x24
0e080082: pop.w     {r4, r5, r6, r7, r8, sb, sl, fp, pc}

; loc_0e080086
0e080086: ldrb      r4, [r3, #6]
0e080088: add.w     r2, r3, r4, lsl #2
0e08008c: ldrh      r5, [r2, #4]
0e08008e: muls      r5, r0, r5
0e080090: cmp       r5, r1
0e080092: bhi.w     #0xe080234    ; -> 0xe080234
0e080096: ldrh      r0, [r2, #6]
0e080098: b         #0xe080080    ; -> 0xe080080

; loc_0e08009a
0e08009a: adds      r5, r6, #1
0e08009c: ldrh.w    r8, [r7, r5, lsl #2]
0e0800a0: mul       r2, r0, r8
0e0800a4: cmp       r1, r2
0e0800a6: bhi.w     #0xe080246    ; -> 0xe080246
0e0800aa: add.w     r6, r3, r6, lsl #2
0e0800ae: ldrh      r5, [r6, #8]
0e0800b0: movs      r3, #0
0e0800b2: muls      r0, r5, r0
0e0800b4: subs      r1, r1, r0
0e0800b6: subs      r2, r2, r0
0e0800b8: lsls      r0, r1, #0x10
0e0800ba: lsrs      r1, r1, #0x10
0e0800bc: bl        #0xe068208    ; -> signed_divide64
0e0800c0: mul       r2, r1, r0
0e0800c4: mov       r3, r0
0e0800c6: umull     r4, r7, r0, r0
0e0800ca: add.w     r7, r7, r2, lsl #1
0e0800ce: lsrs      r4, r4, #0x10
0e0800d0: orr.w     r4, r4, r7, lsl #16
0e0800d4: asrs      r7, r7, #0x10
0e0800d6: mul       r2, r7, r0
0e0800da: umull     r0, ip, r0, r4
0e0800de: mla       r2, r4, r1, r2
0e0800e2: lsrs      r0, r0, #0x10
0e0800e4: add       r2, ip
0e0800e6: orr.w     r0, r0, r2, lsl #16
0e0800ea: str       r1, [sp, #4]
0e0800ec: asrs      r2, r2, #0x10
0e0800ee: adds      r1, r0, r0
0e0800f0: str       r1, [sp, #0x10]
0e0800f2: lsl.w     lr, r4, #2
0e0800f6: adc.w     r1, r2, r2
0e0800fa: lsl.w     ip, r7, #2
0e0800fe: str       r1, [sp, #0x14]
0e080100: orr.w     ip, ip, r4, lsr #30
0e080104: subs.w    r1, r4, lr
0e080108: str       r1, [sp, #0x18]
0e08010a: sbc.w     r1, r7, ip
0e08010e: adds.w    ip, r4, r4
0e080112: str       r1, [sp, #0x1c]
0e080114: adc.w     lr, r7, r7
0e080118: subs.w    r1, r0, ip
0e08011c: sbc.w     r2, r2, lr
0e080120: ldr       r0, [r6, #0x1c]
0e080122: str       r2, [sp, #0xc]
0e080124: subs.w    r2, r8, r5
0e080128: sbc.w     r5, r5, r5
0e08012c: mul       r8, r0, r5
0e080130: asr.w     fp, r0, #0x1f
0e080134: mla       r8, r2, fp, r8
0e080138: umull     r0, fp, r0, r2
0e08013c: str       r1, [sp, #8]
0e08013e: add       fp, r8
0e080140: adds.w    r8, r1, r3
0e080144: ldr       r3, [sp, #4]
0e080146: ldr       r1, [sp, #0xc]
0e080148: ldrh.w    lr, [r6, #0xa]
0e08014c: adc.w     r1, r1, r3
0e080150: muls      r1, r0, r1
0e080152: umull     r3, r0, r0, r8
0e080156: mla       r1, r8, fp, r1
0e08015a: str       r3, [sp, #4]
0e08015c: add       r1, r0
0e08015e: ldr       r3, [sp, #0x18]
0e080160: ldr       r0, [sp, #0x10]
0e080162: ldr.w     r8, [sp, #0x1c]
0e080166: adds      r0, r0, r3
0e080168: ldr       r3, [sp, #0x14]
0e08016a: lsl.w     lr, lr, #0x10
0e08016e: adc.w     fp, r3, r8
0e080172: adds.w    r0, r0, #0x10000
0e080176: umull     r0, r8, r0, lr
0e08017a: adc       fp, fp, #0
0e08017e: mla       r8, lr, fp, r8
0e080182: ldr       r3, [sp, #4]
0e080184: ldr.w     fp, [sp, #0x18]
0e080188: adds      r3, r3, r0
0e08018a: adc.w     r8, r1, r8
0e08018e: ldr       r1, [sp, #0x10]
0e080190: ldr       r0, [sp, #0x14]
0e080192: mov.w     sl, #0
0e080196: ldrh.w    ip, [r6, #0xe]
0e08019a: rsbs      r1, r1, #0
0e08019c: sbc.w     r0, r0, r0, lsl #1
0e0801a0: subs.w    r1, r1, fp
0e0801a4: ldr.w     fp, [sp, #0x1c]
0e0801a8: lsl.w     ip, ip, #0x10
0e0801ac: sbc.w     r0, r0, fp
0e0801b0: umull     r1, fp, r1, ip
0e0801b4: mla       fp, ip, r0, fp
0e0801b8: ldr       r0, [r6, #0x20]
0e0801ba: adds      r1, r3, r1
0e0801bc: mul       r5, r0, r5
0e0801c0: asr.w     r6, r0, #0x1f
0e0801c4: mla       r5, r2, r6, r5
0e0801c8: umull     r2, r0, r0, r2
0e0801cc: add       r5, r0
0e0801ce: ldr       r0, [sp, #8]
0e0801d0: adc.w     r3, fp, r8
0e0801d4: adds      r0, r0, r4
0e0801d6: ldr       r4, [sp, #0xc]
0e0801d8: adc.w     fp, r4, r7
0e0801dc: mul       fp, r2, fp
0e0801e0: mla       fp, r0, r5, fp
0e0801e4: umull     r2, r0, r2, r0
0e0801e8: adds      r1, r1, r2
0e0801ea: add       fp, r0
0e0801ec: adc.w     fp, fp, r3
0e0801f0: cmp       ip, lr
0e0801f2: sbcs.w    r2, sl, sl
0e0801f6: mov       r0, lr
0e0801f8: it        lt
0e0801fa: mov       r0, ip
0e0801fc: mov       r3, sl
0e0801fe: lsrs      r1, r1, #0x10
0e080200: orr.w     r1, r1, fp, lsl #16
0e080204: cmp       r1, r0
0e080206: asr.w     fp, fp, #0x10
0e08020a: sbcs.w    r3, fp, r3
0e08020e: blt       #0xe08022c    ; -> 0xe08022c
0e080210: cmp       lr, ip
0e080212: sbcs.w    r2, sl, sl
0e080216: mov       r0, lr
0e080218: it        lt
0e08021a: mov       r0, ip
0e08021c: mov       r3, sl
0e08021e: it        lt
0e080220: mov       r3, sl
0e080222: cmp       r1, r0
0e080224: sbcs.w    fp, fp, r3
0e080228: it        lt
0e08022a: mov       r0, r1

; loc_0e08022c
0e08022c: adds.w    r0, r0, #0x8000
0e080230: lsrs      r0, r0, #0x10
0e080232: b         #0xe080080    ; -> 0xe080080

; loc_0e080234
0e080234: movs      r6, #0
0e080236: subs      r4, #1
0e080238: add.w     r7, r3, #8

; loc_0e08023c
0e08023c: cmp       r4, r6
0e08023e: bhi.w     #0xe08009a    ; -> 0xe08009a
0e080242: movs      r0, #0x64
0e080244: b         #0xe080080    ; -> 0xe080080

; loc_0e080246
0e080246: mov       r6, r5
0e080248: b         #0xe08023c    ; -> 0xe08023c
```

## `0xe0802e6` — ordinary_button_state_atomic_get

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0802e6`–`0xe0802ec`（6 B）；search_limit=`0xe080306`；指令 2 条 / 6 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0802e6: lda       r0, [r0]
0e0802ea: bx        lr
```

## `0xe080306` — ordinary_button_state_atomic_set

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe080306`–`0xe080314`（14 B）；search_limit=`0xe08047c`；指令 5 条 / 14 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e080306: ldaex     r3, [r0]
0e08030a: stlex     r2, r1, [r0]
0e08030e: cmp       r2, #0
0e080310: bne       #0xe080306    ; -> ordinary_button_state_atomic_set
0e080312: bx        lr
```

## `0xe08047c` — ordinary_source_gate_atomic_store

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe08047c`–`0xe08048a`（14 B）；search_limit=`0xe08048a`；指令 5 条 / 14 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e08047c: ldaex     r3, [r0]
0e080480: stlex     r2, r1, [r0]
0e080484: cmp       r2, #0
0e080486: bne       #0xe08047c    ; -> ordinary_source_gate_atomic_store
0e080488: bx        lr
```

## `0xe08048a` — Original report ring initialization/reset

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe08048a`–`0xe08049c`（18 B）；search_limit=`0xe08053c`；指令 8 条 / 18 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`usb_ring_init`、`Original report ring initialization/reset`

```asm
; ENTRY
0e08048a: push      {r4, lr}
0e08048c: movs      r4, #0

; loc_0e08048e
0e08048e: uxtb      r0, r4
0e080490: adds      r4, #1
0e080492: bl        #0xe06e98c    ; -> 0xe06e98c
0e080496: cmp       r4, #6
0e080498: bne       #0xe08048e    ; -> 0xe08048e
0e08049a: pop       {r4, pc}
```

## `0xe08053c` — ordinary_registered_iface_ready_callback

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe08053c`–`0xe08055a`（30 B）；search_limit=`0xe080596`；指令 11 条 / 30 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e08053c: push      {r4, lr}
0e08053e: mov       r4, r1
0e080540: bl        #0xe0731a8    ; -> ordinary_mouse_class_ready_record_lookup
0e080544: ldrb.w    r3, [r0, #0x5a]
0e080548: cmp       r3, r4
0e08054a: beq       #0xe080558    ; -> 0xe080558
0e08054c: strb.w    r4, [r0, #0x5a]
0e080550: cbz       r4, #0xe080558    ; -> 0xe080558
0e080552: movs      r3, #1
0e080554: strb.w    r3, [r0, #0x58]

; loc_0e080558
0e080558: pop       {r4, pc}
```

## `0xe080596` — ordinary_mouse_class_sof_callback

- V5 类型：V5: 完整单指令返回
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe080596`–`0xe080598`（2 B）；search_limit=`0xe08059a`；指令 1 条 / 2 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`mouse_sof_noop`、`Mouse user software SOF callback`、`ordinary_mouse_class_sof_callback`

```asm
; ENTRY
0e080596: bx        lr
```

## `0xe08059a` — ordinary_aux_IN_completion_veneer

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe08059a`–`0xe08059e`（4 B）；search_limit=`0xe081384`；指令 1 条 / 4 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e08059a: b.w       #0xe06e034    ; -> ordinary_aux_IN_completion_direct_target_boundary
```

## `0xe081384` — descriptor_buffer_a

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe081384`–`0xe0813aa`（38 B）；search_limit=`0xe08140c`；指令 16 条 / 38 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e081384: push      {r4, r5, r6, lr}
0e081386: mov       r5, r1
0e081388: mov       r6, r2
0e08138a: ldrd      r2, r3, [sp, #0x10]
0e08138e: movs      r1, #0
0e081390: bl        #0xe075e98    ; -> 0xe075e98
0e081394: mov       r4, r0
0e081396: cbz       r0, #0xe0813a6    ; -> 0xe0813a6
0e081398: mov       r2, r6
0e08139a: mov       r1, r5
0e08139c: adds      r0, #0xc
0e08139e: bl        #0xe08140c    ; -> descriptor_buffer_b
0e0813a2: movs      r3, #1
0e0813a4: strb      r3, [r4, #9]

; loc_0e0813a6
0e0813a6: mov       r0, r4
0e0813a8: pop       {r4, r5, r6, pc}
```

## `0xe08140c` — descriptor_buffer_b

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe08140c`–`0xe081418`（12 B）；search_limit=`0xe0816f2`；指令 6 条 / 12 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e08140c: uxth      r2, r2
0e08140e: str       r1, [r0, #8]
0e081410: str       r1, [r0]
0e081412: strh      r2, [r0, #6]
0e081414: strh      r2, [r0, #4]
0e081416: bx        lr
```

## `0xe0816f2` — usbd_is_suspended

- V5 类型：V5: 完整三指令 getter
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0816f2`–`0xe0816fc`（10 B）；search_limit=`0xe081a80`；指令 3 条 / 10 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0816f2: ldrb.w    r0, [r0, #0x70]
0e0816f6: ubfx      r0, r0, #2, #1
0e0816fa: bx        lr
```

## `0xe081a80` — usbd_class_bcast_event

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe081a80`–`0xe081ac4`（68 B）；search_limit=`0xe082000`；指令 32 条 / 68 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`sof_dispatch`、`Ordinary SOF class iteration`、`usbd_class_bcast_event`

```asm
; ENTRY
0e081a80: push      {r3, r4, r5, lr}
0e081a82: ldrb.w    r3, [r0, #0x34]
0e081a86: mov       r5, r1
0e081a88: cmp       r3, #2
0e081a8a: bne       #0xe081a96    ; -> 0xe081a96
0e081a8c: bl        #0xe081daa    ; -> 0xe081daa
0e081a90: cbz       r0, #0xe081a96    ; -> 0xe081a96
0e081a92: ldr       r4, [r0, #0xc]

; loc_0e081a94
0e081a94: cbnz      r4, #0xe081a98    ; -> 0xe081a98

; loc_0e081a96
0e081a96: pop       {r3, r4, r5, pc}

; loc_0e081a98
0e081a98: ldrb      r3, [r5]
0e081a9a: cmp       r3, #3
0e081a9c: beq       #0xe081aae    ; -> 0xe081aae
0e081a9e: cmp       r3, #5
0e081aa0: beq       #0xe081abc    ; -> 0xe081abc
0e081aa2: cmp       r3, #2
0e081aa4: bne       #0xe081ab8    ; -> 0xe081ab8
0e081aa6: ldr       r0, [r4, #4]
0e081aa8: ldr       r3, [r0, #8]
0e081aaa: ldr       r3, [r3, #0x18]
0e081aac: b         #0xe081ab4    ; -> 0xe081ab4

; loc_0e081aae
0e081aae: ldr       r0, [r4, #4]
0e081ab0: ldr       r3, [r0, #8]
0e081ab2: ldr       r3, [r3, #0x14]

; loc_0e081ab4
0e081ab4: cbz       r3, #0xe081ab8    ; -> 0xe081ab8
0e081ab6: blx       r3

; loc_0e081ab8
0e081ab8: ldr       r4, [r4]
0e081aba: b         #0xe081a94    ; -> 0xe081a94

; loc_0e081abc
0e081abc: ldr       r0, [r4, #4]
0e081abe: ldr       r3, [r0, #8]
0e081ac0: ldr       r3, [r3, #0x1c]
0e081ac2: b         #0xe081ab4    ; -> 0xe081ab4
```

## `0xe082000` — usbd_class_handle_xfer

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe082000`–`0xe082012`（18 B）；search_limit=`0xe082086`；指令 7 条 / 18 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`in_complete_dispatch`、`Route completed IN descriptor`、`usbd_class_handle_xfer`

```asm
; ENTRY
0e082000: ldr.w     r0, [r1, #0x1a]
0e082004: ldr       r3, [r0, #8]
0e082006: ldr       r3, [r3, #0x10]
0e082008: cbz       r3, #0xe08200c    ; -> 0xe08200c
0e08200a: bx        r3

; loc_0e08200c
0e08200c: mvn       r0, #0x85
0e082010: bx        lr
```

## `0xe082086` — usbd_register_class

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe082086`–`0xe082116`（144 B）；search_limit=`0xe0823c6`；指令 53 条 / 144 B
- 调用 4 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`Attach class to configured software list`、`usbd_register_class`

```asm
; ENTRY
0e082086: push.w    {r3, r4, r5, r6, r7, r8, sb, lr}
0e08208a: mov       r5, r0
0e08208c: mov       r0, r1
0e08208e: mov       r1, r2
0e082090: mov       r6, r2
0e082092: mov       r8, r3
0e082094: bl        #0xe077534    ; -> 0xe077534
0e082098: mov       r4, r0
0e08209a: cbz       r0, #0xe082110    ; -> 0xe082110
0e08209c: mov       r0, r5
0e08209e: bl        #0xe081f92    ; -> 0xe081f92
0e0820a2: ldrb.w    r3, [r5, #0x70]
0e0820a6: lsls      r2, r3, #0x1f
0e0820a8: bpl       #0xe0820ba    ; -> 0xe0820ba

; loc_0e0820aa
0e0820aa: mvn       r4, #0xf

; loc_0e0820ae
0e0820ae: adds      r0, r5, #4
0e0820b0: bl        #0xe07d64c    ; -> ordinary_USB_mutex_unlock

; loc_0e0820b4
0e0820b4: mov       r0, r4
0e0820b6: pop.w     {r3, r4, r5, r6, r7, r8, sb, pc}

; loc_0e0820ba
0e0820ba: ldr.w     sb, [r4, #4]
0e0820be: add.w     r7, r4, #0x14
0e0820c2: lda       r3, [r7]
0e0820c6: lsls      r3, r3, #0x1f
0e0820c8: bmi       #0xe0820aa    ; -> 0xe0820aa
0e0820ca: ldr.w     r3, [sb, #4]
0e0820ce: cbz       r3, #0xe0820d4    ; -> 0xe0820d4
0e0820d0: cmp       r5, r3
0e0820d2: bne       #0xe0820aa    ; -> 0xe0820aa

; loc_0e0820d4
0e0820d4: mov       r2, r8
0e0820d6: mov       r1, r6
0e0820d8: mov       r0, r5
0e0820da: bl        #0xe081d82    ; -> 0xe081d82
0e0820de: cbz       r0, #0xe08210a    ; -> 0xe08210a
0e0820e0: movs      r3, #0
0e0820e2: str       r3, [r4]
0e0820e4: ldr       r3, [r0, #0x10]
0e0820e6: cbnz      r3, #0xe082104    ; -> 0xe082104
0e0820e8: strd      r4, r4, [r0, #0xc]

; loc_0e0820ec
0e0820ec: ldaex     r3, [r7]
0e0820f0: orr       r3, r3, #1
0e0820f4: stlex     r2, r3, [r7]
0e0820f8: cmp       r2, #0
0e0820fa: bne       #0xe0820ec    ; -> 0xe0820ec
0e0820fc: movs      r4, #0
0e0820fe: str.w     r5, [sb, #4]
0e082102: b         #0xe0820ae    ; -> 0xe0820ae

; loc_0e082104
0e082104: str       r4, [r3]
0e082106: str       r4, [r0, #0x10]
0e082108: b         #0xe0820ec    ; -> 0xe0820ec

; loc_0e08210a
0e08210a: mvn       r4, #0x3c
0e08210e: b         #0xe0820ae    ; -> 0xe0820ae

; loc_0e082110
0e082110: mvn       r4, #0x12
0e082114: b         #0xe0820b4    ; -> 0xe0820b4
```

## `0xe0823c6` — usbd_ep_enqueue

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0823c6`–`0xe0823f6`（48 B）；search_limit=`0xe0824a6`；指令 18 条 / 48 B
- 调用 1 条；返回点 1 个；尾转移 1 条；跳转表 0 个
- 历史别名：`class_metadata`、`usbd_ep_enqueue`

```asm
; ENTRY
0e0823c6: push      {r4, r5, r6, lr}
0e0823c8: ldrsb.w   r3, [r1, #0x18]
0e0823cc: mov       r5, r0
0e0823ce: cmp       r3, #0
0e0823d0: mov       r4, r1
0e0823d2: ldr       r6, [r0, #4]
0e0823d4: blt       #0xe0823e6    ; -> 0xe0823e6

; loc_0e0823d6
0e0823d6: str.w     r5, [r4, #0x1a]
0e0823da: mov       r1, r4
0e0823dc: ldr       r0, [r6, #0x18]
0e0823de: pop.w     {r4, r5, r6, lr}
0e0823e2: b.w       #0xe082bac    ; -> udc_ep_enqueue

; loc_0e0823e6
0e0823e6: mov       r0, r6
0e0823e8: bl        #0xe0816f2    ; -> usbd_is_suspended
0e0823ec: cmp       r0, #0
0e0823ee: beq       #0xe0823d6    ; -> 0xe0823d6
0e0823f0: mov.w     r0, #-1
0e0823f4: pop       {r4, r5, r6, pc}
```

## `0xe0824a6` — usbd_hid_sof

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0824a6`–`0xe0824b4`（14 B）；search_limit=`0xe0824b4`；指令 7 条 / 14 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`class_sof_wrapper`、`HID class SOF wrapper`、`usbd_hid_sof`

```asm
; ENTRY
0e0824a6: ldr       r0, [r0, #0x10]
0e0824a8: ldr       r3, [r0, #0x10]
0e0824aa: ldr       r3, [r3, #4]
0e0824ac: ldr       r3, [r3, #0x20]
0e0824ae: cbz       r3, #0xe0824b2    ; -> 0xe0824b2
0e0824b0: bx        r3

; loc_0e0824b2
0e0824b2: bx        lr
```

## `0xe0824b4` — usbd_hid_suspended

- V5 类型：V5: 完整单指令返回
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0824b4`–`0xe0824b6`（2 B）；search_limit=`0xe0824b6`；指令 1 条 / 2 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_generic_class_suspended_noop`、`usbd_hid_suspended`

```asm
; ENTRY
0e0824b4: bx        lr
```

## `0xe0824b6` — usbd_hid_get_desc

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0824b6`–`0xe0824c6`（16 B）；search_limit=`0xe0824ec`；指令 7 条 / 16 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`Select speed-specific descriptor array`、`usbd_hid_get_desc`

```asm
; ENTRY
0e0824b6: ldr       r3, [r0, #0x10]
0e0824b8: ldr       r3, [r3, #4]
0e0824ba: ldrd      r0, r3, [r3, #0x14]
0e0824be: cmp       r1, #1
0e0824c0: it        eq
0e0824c2: mov       r0, r3
0e0824c4: bx        lr
```

## `0xe0824ec` — usbd_hid_request

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0824ec`–`0xe082582`（150 B）；search_limit=`0xe082582`；指令 54 条 / 150 B
- 调用 4 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`class_complete`、`HID class completion wrapper`、`usbd_hid_request`

```asm
; ENTRY
0e0824ec: push.w    {r0, r1, r2, r4, r5, r6, r7, r8, sb, sl, fp, lr}
0e0824f0: ldr       r6, [r0, #0x10]
0e0824f2: ldr.w     sb, [r0, #4]
0e0824f6: ldr       r3, [r6, #4]
0e0824f8: ldr       r7, [r6, #0x10]
0e0824fa: mov       r5, r0
0e0824fc: mov       r0, sb
0e0824fe: ldr.w     fp, [r3]
0e082502: ldrb.w    r8, [r1, #0x18]
0e082506: str       r2, [sp, #4]
0e082508: mov       r4, r1
0e08250a: ldr.w     sl, [r7, #4]
0e08250e: bl        #0xe081632    ; -> 0xe081632
0e082512: cmp       r0, #1
0e082514: ite       eq
0e082516: ldrb.w    r3, [fp, #0x29]
0e08251a: ldrb.w    r3, [fp, #0x22]
0e08251e: ldr       r2, [sp, #4]
0e082520: cmp       r8, r3
0e082522: bne       #0xe08253c    ; -> 0xe08253c
0e082524: ldr.w     r3, [sl, #0x1c]
0e082528: cbz       r3, #0xe08253c    ; -> 0xe08253c
0e08252a: cbnz      r2, #0xe082534    ; -> 0xe082534
0e08252c: mov       r0, r6
0e08252e: ldr       r2, [r4, #0xc]
0e082530: ldrh      r1, [r4, #0x10]
0e082532: blx       r3

; loc_0e082534
0e082534: add.w     r0, r7, #0x24
0e082538: bl        #0xe07da7c    ; -> 0xe07da7c

; loc_0e08253c
0e08253c: ldr       r3, [r5, #0x10]
0e08253e: ldr       r0, [r5, #4]
0e082540: ldr       r3, [r3, #4]
0e082542: ldrb.w    fp, [r4, #0x18]
0e082546: ldr.w     r8, [r3]
0e08254a: bl        #0xe081632    ; -> 0xe081632
0e08254e: cmp       r0, #1
0e082550: ite       eq
0e082552: ldrb.w    r3, [r8, #0x1b]
0e082556: ldrb.w    r3, [r8, #0x14]
0e08255a: cmp       fp, r3
0e08255c: bne       #0xe08256a    ; -> 0xe08256a
0e08255e: ldr.w     r3, [sl, #0x18]
0e082562: cbz       r3, #0xe082578    ; -> 0xe082578
0e082564: mov       r0, r6
0e082566: ldr       r1, [r4, #0x14]
0e082568: blx       r3

; loc_0e08256a
0e08256a: mov       r1, r4
0e08256c: mov       r0, sb
0e08256e: add       sp, #0xc
0e082570: pop.w     {r4, r5, r6, r7, r8, sb, sl, fp, lr}
0e082574: b.w       #0xe0823f6    ; -> 0xe0823f6

; loc_0e082578
0e082578: add.w     r0, r7, #0x14
0e08257c: bl        #0xe07d750    ; -> ordinary_SPI_completion_sem_give
0e082580: b         #0xe08256a    ; -> 0xe08256a
```

## `0xe082582` — usbd_hid_disable

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe082582`–`0xe0825a4`（34 B）；search_limit=`0xe0825a4`；指令 14 条 / 34 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_generic_class_disable`、`usbd_hid_disable`

```asm
; ENTRY
0e082582: ldr       r0, [r0, #0x10]
0e082584: ldr       r3, [r0, #0x10]
0e082586: ldr       r2, [r3, #4]
0e082588: adds      r3, #0x10

; loc_0e08258a
0e08258a: ldaex     ip, [r3]
0e08258e: bic       ip, ip, #1
0e082592: stlex     r1, ip, [r3]
0e082596: cmp       r1, #0
0e082598: bne       #0xe08258a    ; -> 0xe08258a
0e08259a: ldr       r3, [r2]
0e08259c: cbz       r3, #0xe0825a2    ; -> 0xe0825a2
0e08259e: movs      r1, #0
0e0825a0: bx        r3

; loc_0e0825a2
0e0825a2: bx        lr
```

## `0xe0825a4` — usbd_hid_enable

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0825a4`–`0xe0825e4`（64 B）；search_limit=`0xe0825e6`；指令 23 条 / 64 B
- 调用 0 条；返回点 1 个；尾转移 1 条；跳转表 0 个
- 历史别名：`ordinary_generic_class_enable_prefix`、`usbd_hid_enable`

```asm
; ENTRY
0e0825a4: push      {r3, r4, r5, lr}
0e0825a6: ldr       r0, [r0, #0x10]
0e0825a8: ldr       r4, [r0, #0x10]
0e0825aa: ldr       r3, [r0, #4]
0e0825ac: ldr       r2, [r4, #4]
0e0825ae: ldr       r5, [r3]
0e0825b0: add.w     r3, r4, #0x10

; loc_0e0825b4
0e0825b4: ldaex     ip, [r3]
0e0825b8: orr       ip, ip, #1
0e0825bc: stlex     r1, ip, [r3]
0e0825c0: cmp       r1, #0
0e0825c2: bne       #0xe0825b4    ; -> 0xe0825b4
0e0825c4: movs      r1, #1
0e0825c6: strb.w    r1, [r4, #0x35]
0e0825ca: ldr       r3, [r2]
0e0825cc: cbz       r3, #0xe0825d0    ; -> 0xe0825d0
0e0825ce: blx       r3

; loc_0e0825d0
0e0825d0: ldrb.w    r3, [r5, #0x20]
0e0825d4: cbz       r3, #0xe0825e2    ; -> 0xe0825e2
0e0825d6: add.w     r0, r4, #0x24
0e0825da: pop.w     {r3, r4, r5, lr}
0e0825de: b.w       #0xe07da7c    ; -> 0xe07da7c

; loc_0e0825e2
0e0825e2: pop       {r3, r4, r5, pc}
```

## `0xe0825e6` — usbd_hid_resumed

- V5 类型：V5: 完整单指令返回
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0825e6`–`0xe0825e8`（2 B）；search_limit=`0xe082684`；指令 1 条 / 2 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_generic_class_resumed_noop`、`usbd_hid_resumed`

```asm
; ENTRY
0e0825e6: bx        lr
```

## `0xe082684` — hid_dev_submit_report

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe082684`–`0xe082718`（148 B）；search_limit=`0xe082718`；指令 52 条 / 148 B
- 调用 5 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`desc_prepare`、`Ordinary HID application send boundary`、`hid_dev_submit_report`

```asm
; ENTRY
0e082684: push.w    {r0, r1, r4, r5, r6, r7, r8, sb, sl, lr}
0e082688: ldr.w     sl, [r0, #4]
0e08268c: ldr       r6, [r0, #0x10]
0e08268e: mov       r8, r1
0e082690: mov       r5, r2
0e082692: ldr       r7, [r6, #4]
0e082694: ldr.w     r4, [sl, #4]
0e082698: add.w     r3, r6, #0x10
0e08269c: lda       r3, [r3]
0e0826a0: lsls      r3, r3, #0x1f
0e0826a2: bpl       #0xe082712    ; -> 0xe082712
0e0826a4: ldr       r3, [r4, #0x10]
0e0826a6: ldr       r0, [r4, #4]
0e0826a8: ldr       r3, [r3, #4]
0e0826aa: ldr.w     sb, [r3]
0e0826ae: bl        #0xe081632    ; -> 0xe081632
0e0826b2: movs      r2, #0
0e0826b4: movs      r3, #0
0e0826b6: cmp       r0, #1
0e0826b8: mov       r1, r5
0e0826ba: ite       eq
0e0826bc: ldrb.w    sb, [sb, #0x1b]
0e0826c0: ldrb.w    sb, [sb, #0x14]
0e0826c4: ldr.w     r0, [sl, #0xc]
0e0826c8: strd      r2, r3, [sp]
0e0826cc: mov       r2, r8
0e0826ce: bl        #0xe081384    ; -> descriptor_buffer_a
0e0826d2: mov       r5, r0
0e0826d4: cbnz      r0, #0xe0826e2    ; -> 0xe0826e2
0e0826d6: mvn       r4, #0xb

; loc_0e0826da
0e0826da: mov       r0, r4
0e0826dc: add       sp, #8
0e0826de: pop.w     {r4, r5, r6, r7, r8, sb, sl, pc}

; loc_0e0826e2
0e0826e2: mov       r1, r0
0e0826e4: strb.w    sb, [r0, #0x18]
0e0826e8: mov       r0, r4
0e0826ea: bl        #0xe0823c6    ; -> usbd_ep_enqueue
0e0826ee: mov       r4, r0
0e0826f0: cbz       r0, #0xe0826fa    ; -> 0xe0826fa
0e0826f2: mov       r0, r5
0e0826f4: bl        #0xe075f94    ; -> Ordinary driver free boundary
0e0826f8: b         #0xe0826da    ; -> 0xe0826da

; loc_0e0826fa
0e0826fa: ldr       r3, [r7, #0x18]
0e0826fc: cmp       r3, #0
0e0826fe: bne       #0xe0826da    ; -> 0xe0826da
0e082700: mov.w     r2, #-1
0e082704: mov.w     r3, #-1
0e082708: add.w     r0, r6, #0x14
0e08270c: bl        #0xe07d7b8    ; -> 0xe07d7b8
0e082710: b         #0xe0826da    ; -> 0xe0826da

; loc_0e082712
0e082712: mvn       r4, #0xc
0e082716: b         #0xe0826da    ; -> 0xe0826da
```

## `0xe082718` — hid_submit

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe082718`–`0xe08271e`（6 B）；search_limit=`0xe08271e`；指令 3 条 / 6 B
- 调用 0 条；返回点 0 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e082718: ldr       r3, [r0, #8]
0e08271a: ldr       r3, [r3, #4]
0e08271c: bx        r3
```

## `0xe08271e` — hid_dev_register

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe08271e`–`0xe08272a`（12 B）；search_limit=`0xe08289e`；指令 6 条 / 12 B
- 调用 0 条；返回点 0 个；尾转移 0 条；跳转表 0 个
- 历史别名：`Register HID class/report descriptors`、`hid_dev_register`

```asm
; ENTRY
0e08271e: push      {r4}
0e082720: ldr       r4, [r0, #8]
0e082722: ldr       r4, [r4, #8]
0e082724: mov       ip, r4
0e082726: pop       {r4}
0e082728: bx        ip
```

## `0xe08289e` — Software endpoint dequeue at simulated completion

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe08289e`–`0xe0828a6`（8 B）；search_limit=`0xe082a30`；指令 3 条 / 8 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`ep_dequeue`、`Software endpoint dequeue at simulated completion`

```asm
; ENTRY
0e08289e: movs      r2, #0
0e0828a0: movs      r3, #0
0e0828a2: b.w       #0xe07d6ec    ; -> source_queue_get
```

## `0xe082a30` — Register normal interrupt endpoint

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe082a30`–`0xe082a82`（82 B）；search_limit=`0xe082bac`；指令 31 条 / 82 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e082a30: push.w    {r0, r1, r4, r5, r6, r7, r8, lr}
0e082a34: mov       r7, r3
0e082a36: lsls      r3, r1, #0x19
0e082a38: mov       r4, r0
0e082a3a: mov       r5, r1
0e082a3c: mov       r6, r2
0e082a3e: ldr.w     r8, [r0, #8]
0e082a42: beq       #0xe082a7c    ; -> 0xe082a7c
0e082a44: ldr.w     r3, [r8, #0x3c]
0e082a48: blx       r3
0e082a4a: ldr       r0, [r4, #0x10]
0e082a4c: bl        #0xe082814    ; -> 0xe082814
0e082a50: cbz       r0, #0xe082a76    ; -> 0xe082a76
0e082a52: ldrb.w    r3, [sp, #0x20]
0e082a56: mov       r1, r5
0e082a58: str       r3, [sp]
0e082a5a: mov       r2, r6
0e082a5c: mov       r3, r7
0e082a5e: mov       r0, r4
0e082a60: bl        #0xe0829cc    ; -> 0xe0829cc
0e082a64: mov       r5, r0

; loc_0e082a66
0e082a66: mov       r0, r4
0e082a68: ldr.w     r3, [r8, #0x40]
0e082a6c: blx       r3

; loc_0e082a6e
0e082a6e: mov       r0, r5
0e082a70: add       sp, #8
0e082a72: pop.w     {r4, r5, r6, r7, r8, pc}

; loc_0e082a76
0e082a76: mov.w     r5, #-1
0e082a7a: b         #0xe082a66    ; -> 0xe082a66

; loc_0e082a7c
0e082a7c: mvn       r5, #0x15
0e082a80: b         #0xe082a6e    ; -> 0xe082a6e
```

## `0xe082bac` — udc_ep_enqueue

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe082bac`–`0xe082bfc`（80 B）；search_limit=`0xe082c8a`；指令 35 条 / 80 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`Controller enqueue wrapper`、`udc_ep_enqueue`

```asm
; ENTRY
0e082bac: push      {r4, r5, r6, lr}
0e082bae: mov       r5, r0
0e082bb0: ldr       r6, [r0, #8]
0e082bb2: mov       r4, r1
0e082bb4: ldr       r3, [r6, #0x3c]
0e082bb6: blx       r3
0e082bb8: ldr       r0, [r5, #0x10]
0e082bba: bl        #0xe082814    ; -> 0xe082814
0e082bbe: cbz       r0, #0xe082bf0    ; -> 0xe082bf0
0e082bc0: ldrb      r1, [r4, #0x18]
0e082bc2: cbz       r1, #0xe082bf0    ; -> 0xe082bf0
0e082bc4: mov       r0, r5
0e082bc6: bl        #0xe08284e    ; -> 0xe08284e
0e082bca: mov       r1, r0
0e082bcc: cbz       r0, #0xe082bf6    ; -> 0xe082bf6
0e082bce: ldrb      r3, [r0, #0x14]
0e082bd0: lsls      r3, r3, #0x1f
0e082bd2: bpl       #0xe082bf6    ; -> 0xe082bf6
0e082bd4: ldrb      r3, [r4, #0x19]
0e082bd6: mov       r2, r4
0e082bd8: bfc       r3, #0, #1
0e082bdc: strb      r3, [r4, #0x19]
0e082bde: mov       r0, r5
0e082be0: ldr       r3, [r6, #4]
0e082be2: blx       r3
0e082be4: mov       r4, r0

; loc_0e082be6
0e082be6: mov       r0, r5
0e082be8: ldr       r3, [r6, #0x40]
0e082bea: blx       r3
0e082bec: mov       r0, r4
0e082bee: pop       {r4, r5, r6, pc}

; loc_0e082bf0
0e082bf0: mov.w     r4, #-1
0e082bf4: b         #0xe082be6    ; -> 0xe082be6

; loc_0e082bf6
0e082bf6: mvn       r4, #0x12
0e082bfa: b         #0xe082be6    ; -> 0xe082be6
```

## `0xe082c8a` — udc_enable

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe082c8a`–`0xe082cdc`（82 B）；search_limit=`0xe082d1c`；指令 33 条 / 82 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`Software controller enable wrapper`、`udc_enable`

```asm
; ENTRY
0e082c8a: push      {r3, r4, r5, r6, r7, lr}
0e082c8c: mov       r4, r0
0e082c8e: ldr       r7, [r0, #8]
0e082c90: ldr       r6, [r0, #0x10]
0e082c92: ldr       r3, [r7, #0x3c]
0e082c94: blx       r3
0e082c96: ldr       r0, [r4, #0x10]
0e082c98: bl        #0xe082808    ; -> 0xe082808
0e082c9c: cbz       r0, #0xe082cd0    ; -> 0xe082cd0
0e082c9e: ldr       r0, [r4, #0x10]
0e082ca0: bl        #0xe082814    ; -> 0xe082814
0e082ca4: cbnz      r0, #0xe082cd6    ; -> 0xe082cd6
0e082ca6: str.w     r0, [r6, #0xa4]
0e082caa: ldr       r3, [r7, #0x2c]
0e082cac: mov       r0, r4
0e082cae: blx       r3
0e082cb0: mov       r5, r0
0e082cb2: cbnz      r0, #0xe082cc6    ; -> 0xe082cc6
0e082cb4: adds      r6, #0xa0

; loc_0e082cb6
0e082cb6: ldaex     r3, [r6]
0e082cba: orr       r3, r3, #2
0e082cbe: stlex     r2, r3, [r6]
0e082cc2: cmp       r2, #0
0e082cc4: bne       #0xe082cb6    ; -> 0xe082cb6

; loc_0e082cc6
0e082cc6: mov       r0, r4
0e082cc8: ldr       r3, [r7, #0x40]
0e082cca: blx       r3
0e082ccc: mov       r0, r5
0e082cce: pop       {r3, r4, r5, r6, r7, pc}

; loc_0e082cd0
0e082cd0: mov.w     r5, #-1
0e082cd4: b         #0xe082cc6    ; -> 0xe082cc6

; loc_0e082cd6
0e082cd6: mvn       r5, #0x77
0e082cda: b         #0xe082cc6    ; -> 0xe082cc6
```

## `0xe082d1c` — udc_init

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe082d1c`–`0xe082d7a`（94 B）；search_limit=`0xe083034`；指令 34 条 / 94 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`Bind software controller notification`、`udc_init`

```asm
; ENTRY
0e082d1c: push.w    {r4, r5, r6, r7, r8, lr}
0e082d20: mov       r5, r0
0e082d22: mov       r4, r2
0e082d24: mov       r7, r1
0e082d26: ldr.w     r8, [r0, #8]
0e082d2a: ldr       r6, [r0, #0x10]
0e082d2c: cbz       r1, #0xe082d74    ; -> 0xe082d74
0e082d2e: cbz       r2, #0xe082d74    ; -> 0xe082d74
0e082d30: ldr.w     r3, [r8, #0x3c]
0e082d34: blx       r3
0e082d36: ldr       r0, [r5, #0x10]
0e082d38: bl        #0xe082808    ; -> 0xe082808
0e082d3c: cbnz      r0, #0xe082d6e    ; -> 0xe082d6e
0e082d3e: strd      r7, r4, [r6, #0x98]
0e082d42: mov       r0, r5
0e082d44: ldr.w     r3, [r8, #0x34]
0e082d48: blx       r3
0e082d4a: mov       r4, r0
0e082d4c: cbnz      r0, #0xe082d60    ; -> 0xe082d60
0e082d4e: adds      r6, #0xa0

; loc_0e082d50
0e082d50: ldaex     r3, [r6]
0e082d54: orr       r3, r3, #1
0e082d58: stlex     r2, r3, [r6]
0e082d5c: cmp       r2, #0
0e082d5e: bne       #0xe082d50    ; -> 0xe082d50

; loc_0e082d60
0e082d60: mov       r0, r5
0e082d62: ldr.w     r3, [r8, #0x40]
0e082d66: blx       r3

; loc_0e082d68
0e082d68: mov       r0, r4
0e082d6a: pop.w     {r4, r5, r6, r7, r8, pc}

; loc_0e082d6e
0e082d6e: mvn       r4, #0x77
0e082d72: b         #0xe082d60    ; -> 0xe082d60

; loc_0e082d74
0e082d74: mvn       r4, #0x15
0e082d78: b         #0xe082d68    ; -> 0xe082d68
```

## `0xe083034` — ordinary_USB_registered_lock_callback

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe083034`–`0xe083050`（28 B）；search_limit=`0xe083162`；指令 9 条 / 28 B
- 调用 1 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e083034: push      {r4, lr}
0e083036: mov       r4, r0
0e083038: bl        #0xe07e120    ; -> 0xe07e120
0e08303c: ldr       r0, [r4, #0x10]
0e08303e: adds      r0, #0x84
0e083040: mov.w     r2, #-1
0e083044: pop.w     {r4, lr}
0e083048: mov.w     r3, #-1
0e08304c: b.w       #0xe07d55c    ; -> ordinary_USB_mutex_lock
```

## `0xe083162` — ordinary_USB_registered_unlock_callback

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe083162`–`0xe083174`（18 B）；search_limit=`0xe08326a`；指令 6 条 / 18 B
- 调用 1 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e083162: push      {r3, lr}
0e083164: ldr       r0, [r0, #0x10]
0e083166: adds      r0, #0x84
0e083168: bl        #0xe07d64c    ; -> ordinary_USB_mutex_unlock
0e08316c: pop.w     {r3, lr}
0e083170: b.w       #0xe07e148    ; -> 0xe07e148
```

## `0xe08326a` — Low-level software enqueue

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe08326a`–`0xe0832aa`（64 B）；search_limit=`0xe0832aa`；指令 24 条 / 64 B
- 调用 3 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ep_enqueue`、`Low-level software enqueue`

```asm
; ENTRY
0e08326a: push      {r3, r4, r5, lr}
0e08326c: mov       r4, r1
0e08326e: ldr       r3, [r0, #0x10]
0e083270: mov       r1, r2
0e083272: mov       r0, r4
0e083274: ldr.w     r5, [r3, #0xac]
0e083278: bl        #0xe0828d8    ; -> 0xe0828d8
0e08327c: ldrb      r3, [r4, #0x14]
0e08327e: lsls      r3, r3, #0x1e
0e083280: bmi       #0xe0832a6    ; -> 0xe0832a6
0e083282: ldrsb.w   r2, [r4, #0x18]
0e083286: ldrb      r3, [r4, #0x18]
0e083288: cmp       r2, #0
0e08328a: itet      ge
0e08328c: adds      r3, #0x10
0e08328e: bic       r1, r3, #0x80
0e083292: uxtb      r1, r3
0e083294: add.w     r0, r5, #0xa8
0e083298: bl        #0xe0831b0    ; -> 0xe0831b0
0e08329c: movs      r1, #2
0e08329e: add.w     r0, r5, #0x90
0e0832a2: bl        #0xe083174    ; -> 0xe083174

; loc_0e0832a6
0e0832a6: movs      r0, #0
0e0832a8: pop       {r3, r4, r5, pc}
```

## `0xe0832aa` — Initialize software controller state

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0832aa`–`0xe0834d0`（550 B）；search_limit=`0xe0855fc`；指令 184 条 / 550 B
- 调用 8 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0832aa: push.w    {r0, r1, r2, r4, r5, r6, r7, r8, sb, sl, fp, lr}
0e0832ae: ldr       r7, [r0, #0x10]
0e0832b0: mov       r6, r0
0e0832b2: ldr       r4, [r0, #4]
0e0832b4: ldr.w     r5, [r7, #0xac]
0e0832b8: add.w     r0, r7, #0x84
0e0832bc: bl        #0xe0856b0    ; -> 0xe0856b0
0e0832c0: add.w     r0, r5, #0x90
0e0832c4: bl        #0xe085e32    ; -> 0xe085e32
0e0832c8: add.w     r0, r5, #0xa8
0e0832cc: bl        #0xe083020    ; -> 0xe083020
0e0832d0: add.w     r0, r5, #0xac
0e0832d4: bl        #0xe083020    ; -> 0xe083020
0e0832d8: add.w     r8, r5, #0x9c
0e0832dc: mov       r0, r8
0e0832de: bl        #0xe085e32    ; -> 0xe085e32
0e0832e2: mov.w     r1, #-1
0e0832e6: mov       r0, r8
0e0832e8: bl        #0xe085e42    ; -> 0xe085e42
0e0832ec: movs      r2, #0
0e0832ee: mov.w     fp, #3
0e0832f2: str.w     r2, [r5, #0x33c]
0e0832f6: str.w     r2, [r5, #0x334]
0e0832fa: mov       sl, r2
0e0832fc: mov       r5, r2
0e0832fe: movs      r2, #0x40
0e083300: ldrb.w    r3, [r7, #0x80]
0e083304: bic       r3, r3, #0x6a
0e083308: orr       r3, r3, #0x6a
0e08330c: strb.w    r3, [r7, #0x80]
0e083310: ldr       r1, [r6, #0x10]
0e083312: ldrb.w    r3, [r1, #0x80]
0e083316: bic       r3, r3, #0x11
0e08331a: orr       r3, r3, #0x11
0e08331e: strb.w    r3, [r1, #0x80]
0e083322: ldr       r3, [r4, #0x30]
0e083324: ldrb.w    sb, [r7, #0x80]
0e083328: str       r3, [sp, #4]
0e08332a: ldr       r3, [r4, #0x2c]
0e08332c: and       sb, sb, #1
0e083330: ubfx      r3, r3, #0xa, #4
0e083334: addw      sb, sb, #0x3ff
0e083338: add.w     r8, r3, #1

; loc_0e08333c
0e08333c: lsl.w     ip, r5, #1
0e083340: ldr       r0, [r4, #0x28]
0e083342: lsl.w     r1, fp, ip
0e083346: ands      r1, r0
0e083348: lsr.w     r1, r1, ip
0e08334c: bics      r3, r1, #2
0e083350: bne       #0xe0833a4    ; -> 0xe0833a4
0e083352: ldr       r0, [r4, #0xc]
0e083354: lsl.w     r1, sl, #5
0e083358: add.w     r0, r0, sl, lsl #5
0e08335c: ldrb.w    ip, [r0, #0x12]
0e083360: cmp       r5, #0
0e083362: bne       #0xe083444    ; -> 0xe083444
0e083364: orr       ip, ip, #1
0e083368: strb.w    ip, [r0, #0x12]
0e08336c: ldr       r0, [r4, #0xc]
0e08336e: add       r0, r1
0e083370: strh      r2, [r0, #0x10]

; loc_0e083372
0e083372: ldr       r0, [r4, #0xc]
0e083374: add       r0, r1
0e083376: ldrb.w    ip, [r0, #0x12]
0e08337a: orr       ip, ip, #0x40
0e08337e: strb.w    ip, [r0, #0x12]
0e083382: ldr       r0, [r4, #0xc]
0e083384: add       r0, r1
0e083386: strb      r5, [r0, #0x18]
0e083388: ldr       r0, [r4, #0xc]
0e08338a: add       r1, r0
0e08338c: mov       r0, r6
0e08338e: bl        #0xe082872    ; -> 0xe082872
0e083392: cmp       r0, #0
0e083394: bne       #0xe08343e    ; -> 0xe08343e
0e083396: ldr       r1, [r4, #4]
0e083398: add.w     sl, sl, #1
0e08339c: cmp       r1, sl
0e08339e: mov.w     r2, #0x40
0e0833a2: bls       #0xe0833aa    ; -> 0xe0833aa

; loc_0e0833a4
0e0833a4: adds      r5, #1
0e0833a6: cmp       r8, r5
0e0833a8: bhi       #0xe08333c    ; -> 0xe08333c

; loc_0e0833aa
0e0833aa: movs      r5, #0
0e0833ac: ldr       r3, [sp, #4]
0e0833ae: mov       sl, r5
0e0833b0: ubfx      fp, r3, #0x1a, #4
0e0833b4: movs      r2, #3
0e0833b6: movs      r3, #0x40
0e0833b8: add.w     fp, fp, #1

; loc_0e0833bc
0e0833bc: lsl.w     ip, r5, #1
0e0833c0: ldr       r0, [r4, #0x28]
0e0833c2: lsl.w     r1, r2, ip
0e0833c6: ands      r1, r0
0e0833c8: lsr.w     r1, r1, ip
0e0833cc: cmp       r1, #1
0e0833ce: bhi       #0xe083430    ; -> 0xe083430
0e0833d0: ldr       r0, [r4, #8]
0e0833d2: lsl.w     r1, sl, #5
0e0833d6: add.w     r0, r0, sl, lsl #5
0e0833da: ldrb.w    ip, [r0, #0x12]
0e0833de: cmp       r5, #0
0e0833e0: bne       #0xe08348a    ; -> 0xe08348a
0e0833e2: orr       ip, ip, #1
0e0833e6: strb.w    ip, [r0, #0x12]
0e0833ea: ldr       r0, [r4, #8]
0e0833ec: add       r0, r1
0e0833ee: strh      r3, [r0, #0x10]

; loc_0e0833f0
0e0833f0: ldr       r0, [r4, #8]
0e0833f2: add       r0, r1
0e0833f4: ldrb.w    ip, [r0, #0x12]
0e0833f8: orr       ip, ip, #0x20
0e0833fc: strb.w    ip, [r0, #0x12]
0e083400: ldr       r0, [r4, #8]
0e083402: orn       ip, r5, #0x7f
0e083406: add       r0, r1
0e083408: strb.w    ip, [r0, #0x18]
0e08340c: ldr       r0, [r4, #8]
0e08340e: add       r1, r0
0e083410: mov       r0, r6
0e083412: bl        #0xe082872    ; -> 0xe082872
0e083416: cbnz      r0, #0xe08343e    ; -> 0xe08343e
0e083418: ldr       r1, [r4]
0e08341a: add.w     sl, sl, #1
0e08341e: cmp       r1, fp
0e083420: it        hs
0e083422: mov       r1, fp
0e083424: cmp       r1, sl
0e083426: mov.w     r2, #3
0e08342a: mov.w     r3, #0x40
0e08342e: bls       #0xe083436    ; -> 0xe083436

; loc_0e083430
0e083430: adds      r5, #1
0e083432: cmp       r8, r5
0e083434: bhi       #0xe0833bc    ; -> 0xe0833bc

; loc_0e083436
0e083436: mov       r0, r6
0e083438: ldr       r3, [r4, #0x1c]
0e08343a: blx       r3
0e08343c: movs      r0, #0

; loc_0e08343e
0e08343e: add       sp, #0xc
0e083440: pop.w     {r4, r5, r6, r7, r8, sb, sl, fp, pc}

; loc_0e083444
0e083444: orr       ip, ip, #4
0e083448: strb.w    ip, [r0, #0x12]
0e08344c: ldr       r0, [r4, #0xc]
0e08344e: add       r0, r1
0e083450: ldrb.w    ip, [r0, #0x12]
0e083454: orr       ip, ip, #2
0e083458: strb.w    ip, [r0, #0x12]
0e08345c: ldr       r0, [r4, #0xc]
0e08345e: add       r0, r1
0e083460: ldrb.w    ip, [r0, #0x12]
0e083464: orr       ip, ip, #8
0e083468: strb.w    ip, [r0, #0x12]
0e08346c: ldr       r0, [r4, #0xc]
0e08346e: ldrb.w    ip, [r7, #0x80]
0e083472: add       r0, r1
0e083474: ldrb.w    lr, [r0, #0x12]
0e083478: bfi       lr, ip, #4, #1
0e08347c: strb.w    lr, [r0, #0x12]
0e083480: ldr       r0, [r4, #0xc]
0e083482: add       r0, r1
0e083484: strh.w    sb, [r0, #0x10]
0e083488: b         #0xe083372    ; -> 0xe083372

; loc_0e08348a
0e08348a: orr       ip, ip, #4
0e08348e: strb.w    ip, [r0, #0x12]
0e083492: ldr       r0, [r4, #8]
0e083494: add       r0, r1
0e083496: ldrb.w    ip, [r0, #0x12]
0e08349a: orr       ip, ip, #2
0e08349e: strb.w    ip, [r0, #0x12]
0e0834a2: ldr       r0, [r4, #8]
0e0834a4: add       r0, r1
0e0834a6: ldrb.w    ip, [r0, #0x12]
0e0834aa: orr       ip, ip, #8
0e0834ae: strb.w    ip, [r0, #0x12]
0e0834b2: ldr       r0, [r4, #8]
0e0834b4: ldrb.w    ip, [r7, #0x80]
0e0834b8: add       r0, r1
0e0834ba: ldrb.w    lr, [r0, #0x12]
0e0834be: bfi       lr, ip, #4, #1
0e0834c2: strb.w    lr, [r0, #0x12]
0e0834c6: ldr       r0, [r4, #8]
0e0834c8: add       r0, r1
0e0834ca: strh.w    sb, [r0, #0x10]
0e0834ce: b         #0xe0833f0    ; -> 0xe0833f0
```

## `0xe0855fc` — msgq_init

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0855fc`–`0xe08561a`（30 B）；search_limit=`0xe08561a`；指令 10 条 / 30 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0855fc: strd      r2, r3, [r0, #8]
0e085600: mla       r2, r3, r2, r1
0e085604: movs      r3, #0
0e085606: strd      r2, r1, [r0, #0x14]
0e08560a: strd      r0, r0, [r0]
0e08560e: str       r1, [r0, #0x10]
0e085610: str       r1, [r0, #0x1c]
0e085612: str       r3, [r0, #0x20]
0e085614: strb.w    r3, [r0, #0x24]
0e085618: bx        lr
```

## `0xe08561a` — msgq_purge

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe08561a`–`0xe0856a0`（134 B）；search_limit=`0xe0857d0`；指令 50 条 / 134 B
- 调用 5 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e08561a: push      {r3, r4, r5, r6, r7, lr}
0e08561c: mov       r4, r0
0e08561e: mrs       r6, basepri
0e085622: movs      r3, #0x60
0e085624: msr       basepri_max, r3
0e085628: isb       sy
0e08562c: ldr       r5, [r0]
0e08562e: cmp       r0, r5
0e085630: beq       #0xe085696    ; -> 0xe085696
0e085632: cbz       r5, #0xe085680    ; -> 0xe085680
0e085634: mov       r0, r5
0e085636: bl        #0xe0855e2    ; -> 0xe0855e2
0e08563a: add.w     r0, r5, #0x18
0e08563e: bl        #0xe085c28    ; -> ordinary_timeout_unlink_no_link_boundary
0e085642: mvn       r7, #0x22

; loc_0e085646
0e085646: mov       r0, r5
0e085648: str.w     r7, [r5, #0x88]
0e08564c: bl        #0xe085a66    ; -> 0xe085a66
0e085650: ldr       r5, [r4]
0e085652: cmp       r4, r5
0e085654: bne       #0xe08566c    ; -> 0xe08566c
0e085656: movs      r3, #0
0e085658: str       r3, [r4, #0x20]
0e08565a: ldr       r3, [r4, #0x1c]
0e08565c: str       r3, [r4, #0x18]

; loc_0e08565e
0e08565e: mov       r1, r6
0e085660: add.w     r0, r4, #8
0e085664: pop.w     {r3, r4, r5, r6, r7, lr}
0e085668: b.w       #0xe07e098    ; -> 0xe07e098

; loc_0e08566c
0e08566c: cbz       r5, #0xe08567e    ; -> 0xe08567e
0e08566e: mov       r0, r5
0e085670: bl        #0xe0855e2    ; -> 0xe0855e2
0e085674: add.w     r0, r5, #0x18
0e085678: bl        #0xe085c28    ; -> ordinary_timeout_unlink_no_link_boundary
0e08567c: b         #0xe085646    ; -> 0xe085646

; loc_0e08567e
0e08567e: movs      r5, #1

; loc_0e085680
0e085680: movs      r3, #0
0e085682: str       r3, [r4, #0x20]
0e085684: ldr       r3, [r4, #0x1c]
0e085686: str       r3, [r4, #0x18]
0e085688: cmp       r5, #0
0e08568a: bne       #0xe08565e    ; -> 0xe08565e

; loc_0e08568c
0e08568c: msr       basepri, r6
0e085690: isb       sy
0e085694: pop       {r3, r4, r5, r6, r7, pc}

; loc_0e085696
0e085696: movs      r3, #0
0e085698: str       r3, [r0, #0x20]
0e08569a: ldr       r3, [r0, #0x1c]
0e08569c: str       r3, [r0, #0x18]
0e08569e: b         #0xe08568c    ; -> 0xe08568c
```

## `0xe0857d0` — source_queue_append

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0857d0`–`0xe0857e6`（22 B）；search_limit=`0xe0857fa`；指令 9 条 / 22 B
- 调用 1 条；返回点 0 个；尾转移 0 条；跳转表 0 个
- 历史别名：`source_enqueue`、`source_queue_append`

```asm
; ENTRY
0e0857d0: movs      r3, #1
0e0857d2: push      {r0, r1, r2, lr}
0e0857d4: str       r3, [sp]
0e0857d6: movs      r3, #0
0e0857d8: mov       r2, r1
0e0857da: mov       r1, r3
0e0857dc: bl        #0xe0856d8    ; -> 0xe0856d8
0e0857e0: add       sp, #0xc
0e0857e2: ldr       pc, [sp], #4
```

## `0xe0857fa` — source_queue_peek

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0857fa`–`0xe085802`（8 B）；search_limit=`0xe085830`；指令 3 条 / 8 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`source_peek`、`source_queue_peek`

```asm
; ENTRY
0e0857fa: movs      r1, #0
0e0857fc: ldr       r0, [r0]
0e0857fe: b.w       #0xe0857a8    ; -> 0xe0857a8
```

## `0xe085830` — ordinary_unschedule_helper

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe085830`–`0xe08584e`（30 B）；search_limit=`0xe08585c`；指令 11 条 / 30 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_timeout_cancel_prefix`、`ordinary_unschedule_helper`

```asm
; ENTRY
0e085830: push      {r4, lr}
0e085832: movs      r1, #3
0e085834: mov       r4, r0
0e085836: adds      r0, #0xc
0e085838: bl        #0xe08581a    ; -> 0xe08581a
0e08583c: cbz       r0, #0xe08584c    ; -> 0xe08584c
0e08583e: add.w     r0, r4, #0x10
0e085842: bl        #0xe085c28    ; -> ordinary_timeout_unlink_no_link_boundary
0e085846: clz       r0, r0
0e08584a: lsrs      r0, r0, #5

; loc_0e08584c
0e08584c: pop       {r4, pc}
```

## `0xe08585c` — ordinary_queued_work_cancel_prefix

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe08585c`–`0xe0858c2`（102 B）；search_limit=`0xe08599e`；指令 40 条 / 102 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e08585c: push      {r4, r5, r6, lr}
0e08585e: ldr       r3, [r0, #0xc]
0e085860: mov       r4, r0
0e085862: ubfx      r6, r3, #1, #1
0e085866: lsls      r3, r3, #0x1e
0e085868: bmi       #0xe085898    ; -> 0xe085898
0e08586a: ldr       r5, [r0, #8]
0e08586c: movs      r1, #2
0e08586e: adds      r0, #0xc
0e085870: bl        #0xe08581a    ; -> 0xe08581a
0e085874: cbz       r0, #0xe085898    ; -> 0xe085898
0e085876: ldr.w     r2, [r5, #0x94]

; loc_0e08587a
0e08587a: cbz       r2, #0xe085898    ; -> 0xe085898
0e08587c: cmp       r4, r2
0e08587e: bne       #0xe0858bc    ; -> 0xe0858bc
0e085880: ldr       r2, [r4]
0e085882: cbnz      r6, #0xe0858ac    ; -> 0xe0858ac
0e085884: ldr.w     r3, [r5, #0x98]
0e085888: str.w     r2, [r5, #0x94]
0e08588c: cmp       r4, r3
0e08588e: bne       #0xe085894    ; -> 0xe085894
0e085890: str.w     r2, [r5, #0x98]

; loc_0e085894
0e085894: movs      r3, #0
0e085896: str       r3, [r4]

; loc_0e085898
0e085898: ldr       r3, [r4, #0xc]
0e08589a: ands      r0, r3, #0x1f
0e08589e: ittt      ne
0e0858a0: orr       r3, r3, #2
0e0858a4: str       r3, [r4, #0xc]
0e0858a6: orr       r0, r0, #2
0e0858aa: pop       {r4, r5, r6, pc}

; loc_0e0858ac
0e0858ac: str       r2, [r6]
0e0858ae: ldr.w     r2, [r5, #0x98]
0e0858b2: cmp       r4, r2
0e0858b4: it        eq
0e0858b6: str.w     r6, [r5, #0x98]
0e0858ba: b         #0xe085894    ; -> 0xe085894

; loc_0e0858bc
0e0858bc: mov       r6, r2
0e0858be: ldr       r2, [r2]
0e0858c0: b         #0xe08587a    ; -> 0xe08587a
```

## `0xe08599e` — ordinary_delayable_work_init

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe08599e`–`0xe0859b6`（24 B）；search_limit=`0xe0859ba`；指令 10 条 / 24 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_work_init`、`ordinary_delayable_work_init`

```asm
; ENTRY
0e08599e: push      {r3, r4, r5, lr}
0e0859a0: movs      r2, #0x30
0e0859a2: mov       r5, r1
0e0859a4: movs      r1, #0
0e0859a6: mov       r4, r0
0e0859a8: bl        #0xe08864a    ; -> ordinary_byte_fill
0e0859ac: mov.w     r3, #0x100
0e0859b0: str       r5, [r4, #4]
0e0859b2: str       r3, [r4, #0xc]
0e0859b4: pop       {r3, r4, r5, pc}
```

## `0xe0859ba` — ordinary_async_delayable_cancel

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0859ba`–`0xe0859e0`（38 B）；search_limit=`0xe085c28`；指令 12 条 / 38 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_work_cancel`、`ordinary_async_delayable_cancel`

```asm
; ENTRY
0e0859ba: push      {r3, r4, r5, lr}
0e0859bc: mov       r4, r0
0e0859be: mrs       r5, basepri
0e0859c2: movs      r3, #0x60
0e0859c4: msr       basepri_max, r3
0e0859c8: isb       sy
0e0859cc: bl        #0xe085830    ; -> ordinary_unschedule_helper
0e0859d0: mov       r0, r4
0e0859d2: bl        #0xe08585c    ; -> ordinary_queued_work_cancel_prefix
0e0859d6: msr       basepri, r5
0e0859da: isb       sy
0e0859de: pop       {r3, r4, r5, pc}
```

## `0xe085c28` — ordinary_timeout_unlink_no_link_boundary

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe085c28`–`0xe085c78`（80 B）；search_limit=`0xe085e8c`；指令 27 条 / 80 B
- 调用 5 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e085c28: mov       r2, r0
0e085c2a: push      {r3, r4, r5, lr}
0e085c2c: mrs       r5, basepri
0e085c30: movs      r3, #0x60
0e085c32: msr       basepri_max, r3
0e085c36: isb       sy
0e085c3a: ldr       r3, [r0]
0e085c3c: cbz       r3, #0xe085c72    ; -> 0xe085c72
0e085c3e: bl        #0xe07e614    ; -> 0xe07e614
0e085c42: mov       r4, r0
0e085c44: mov       r0, r2
0e085c46: bl        #0xe07e638    ; -> 0xe07e638
0e085c4a: movs      r2, #0
0e085c4c: mov.w     r3, #-0x80000000
0e085c50: cmp       r4, r0
0e085c52: strd      r2, r3, [r0, #0x10]
0e085c56: bne       #0xe085c66    ; -> 0xe085c66
0e085c58: bl        #0xe07e624    ; -> 0xe07e624
0e085c5c: bl        #0xe085bfa    ; -> 0xe085bfa
0e085c60: movs      r1, #0
0e085c62: bl        #0xe07a3f0    ; -> 0xe07a3f0

; loc_0e085c66
0e085c66: movs      r0, #0

; loc_0e085c68
0e085c68: msr       basepri, r5
0e085c6c: isb       sy
0e085c70: pop       {r3, r4, r5, pc}

; loc_0e085c72
0e085c72: mvn       r0, #0x15
0e085c76: b         #0xe085c68    ; -> 0xe085c68
```

## `0xe085e8c` — source_free

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe085e8c`–`0xe085e9a`（14 B）；search_limit=`0xe0885fc`；指令 5 条 / 14 B
- 调用 0 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e085e8c: cbz       r0, #0xe085e98    ; -> 0xe085e98
0e085e8e: subs      r1, r0, #4
0e085e90: ldr       r0, [r0, #-0x4]
0e085e94: b.w       #0xe085506    ; -> 0xe085506

; loc_0e085e98
0e085e98: bx        lr
```

## `0xe0885fc` — ordinary_forward_byte_copy

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe0885fc`–`0xe088616`（26 B）；search_limit=`0xe08864a`；指令 11 条 / 26 B
- 调用 0 条；返回点 2 个；尾转移 0 条；跳转表 0 个
- 历史别名：`forward_copy`、`known_ordinary_forward_copy`、`ordinary_forward_byte_copy`

```asm
; ENTRY
0e0885fc: add       r2, r1
0e0885fe: subs      r3, r0, #1
0e088600: cmp       r1, r2
0e088602: bne       #0xe088606    ; -> 0xe088606
0e088604: bx        lr

; loc_0e088606
0e088606: push      {r4, lr}

; loc_0e088608
0e088608: ldrb      r4, [r1], #1
0e08860c: cmp       r1, r2
0e08860e: strb      r4, [r3, #1]!
0e088612: bne       #0xe088608    ; -> 0xe088608
0e088614: pop       {r4, pc}
```

## `0xe08864a` — ordinary_byte_fill

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0xe08864a`–`0xe08865a`（16 B）；search_limit=`0xe088808`；指令 7 条 / 16 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e08864a: add       r2, r0
0e08864c: mov       r3, r0

; loc_0e08864e
0e08864e: cmp       r3, r2
0e088650: bne       #0xe088654    ; -> 0xe088654
0e088652: bx        lr

; loc_0e088654
0e088654: strb      r1, [r3], #1
0e088658: b         #0xe08864e    ; -> 0xe08864e
```

## `0xe088808` — radio_dispatch_boundary

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe088808`–`0xe088810`（8 B）；search_limit=`0x23001c60`；指令 1 条 / 4 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e088808: ldr.w     pc, [pc, #-0x0]
```

## `0x23001c60` — button_continuation_schedule

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0x23001c60`–`0x23001e20`（448 B）；search_limit=`0x23001e20`；指令 151 条 / 382 B
- 调用 6 条；返回点 1 个；尾转移 1 条；跳转表 0 个
- 历史别名：`ordinary_button_continuation_schedule`、`button_continuation_schedule`

```asm
; ENTRY
23001c60: push      {r4, lr}
23001c62: ldr       r2, [pc, #0x17c]
23001c64: mov       r3, r0
23001c66: ldr       r2, [r2]
23001c68: mov       r0, r1
23001c6a: cbz       r2, #0x23001c82    ; -> 0x23001c82
23001c6c: ldrb      r2, [r2, #6]
23001c6e: cmp       r2, r3
23001c70: bne       #0x23001c82    ; -> 0x23001c82
23001c72: ldr       r3, [pc, #0x170]

; loc_23001c74
23001c74: ldr       r3, [r3]
23001c76: cmp       r3, #0
23001c78: beq.w     #0x23001ddc    ; -> 0x23001ddc
23001c7c: pop.w     {r4, lr}
23001c80: bx        r3

; loc_23001c82
23001c82: ldr       r2, [pc, #0x164]
23001c84: ldr       r2, [r2]
23001c86: cbz       r2, #0x23001c92    ; -> 0x23001c92
23001c88: ldrb      r2, [r2, #6]
23001c8a: cmp       r2, r3
23001c8c: bne       #0x23001c92    ; -> 0x23001c92
23001c8e: ldr       r3, [pc, #0x15c]
23001c90: b         #0x23001c74    ; -> 0x23001c74

; loc_23001c92
23001c92: ldr       r2, [pc, #0x15c]
23001c94: ldr       r2, [r2]
23001c96: ldrb      r2, [r2, #6]
23001c98: cmp       r2, r3
23001c9a: bne       #0x23001cce    ; -> 0x23001cce
23001c9c: cbnz      r0, #0x23001cb0    ; -> 0x23001cb0
23001c9e: movs      r2, #0
23001ca0: movs      r3, #0

; loc_23001ca2
23001ca2: ldr       r1, [pc, #0x150]
23001ca4: sub.w     r0, r1, #0x140

; loc_23001ca8
23001ca8: pop.w     {r4, lr}
23001cac: b.w       #0x23006950    ; -> 0x23006950

; loc_23001cb0
23001cb0: movw      r3, #0x7a12
23001cb4: umull     r1, r0, r0, r3
23001cb8: mov.w     r2, #0x3e8
23001cbc: movs      r3, #0
23001cbe: addw      r0, r1, #0x3e7
23001cc2: movs      r1, #0
23001cc4: bl        #0x23006898    ; -> 0x23006898
23001cc8: mov       r2, r0
23001cca: mov       r3, r1
23001ccc: b         #0x23001ca2    ; -> 0x23001ca2

; loc_23001cce
23001cce: ldr       r2, [pc, #0x128]
23001cd0: ldr       r2, [r2]
23001cd2: ldrb      r2, [r2, #6]
23001cd4: cmp       r2, r3
23001cd6: bne       #0x23001d04    ; -> 0x23001d04
23001cd8: cbnz      r0, #0x23001ce6    ; -> 0x23001ce6
23001cda: movs      r2, #0
23001cdc: movs      r3, #0

; loc_23001cde
23001cde: ldr       r1, [pc, #0x11c]
23001ce0: sub.w     r0, r1, #0x170
23001ce4: b         #0x23001ca8    ; -> 0x23001ca8

; loc_23001ce6
23001ce6: movw      r3, #0x7a12
23001cea: umull     r1, r0, r0, r3
23001cee: mov.w     r2, #0x3e8
23001cf2: movs      r3, #0
23001cf4: addw      r0, r1, #0x3e7
23001cf8: movs      r1, #0
23001cfa: bl        #0x23006898    ; -> 0x23006898
23001cfe: mov       r2, r0
23001d00: mov       r3, r1
23001d02: b         #0x23001cde    ; -> 0x23001cde

; loc_23001d04
23001d04: ldr       r2, [pc, #0xf8]
23001d06: ldr       r2, [r2]
23001d08: ldrb      r2, [r2, #6]
23001d0a: cmp       r2, r3
23001d0c: bne       #0x23001d3a    ; -> 0x23001d3a
23001d0e: cbnz      r0, #0x23001d1c    ; -> 0x23001d1c
23001d10: movs      r2, #0
23001d12: movs      r3, #0

; loc_23001d14
23001d14: ldr       r1, [pc, #0xec]
23001d16: sub.w     r0, r1, #0x200
23001d1a: b         #0x23001ca8    ; -> 0x23001ca8

; loc_23001d1c
23001d1c: movw      r3, #0x7a12
23001d20: umull     r1, r0, r0, r3
23001d24: mov.w     r2, #0x3e8
23001d28: movs      r3, #0
23001d2a: addw      r0, r1, #0x3e7
23001d2e: movs      r1, #0
23001d30: bl        #0x23006898    ; -> 0x23006898
23001d34: mov       r2, r0
23001d36: mov       r3, r1
23001d38: b         #0x23001d14    ; -> 0x23001d14

; loc_23001d3a
23001d3a: ldr       r2, [pc, #0xcc]
23001d3c: ldr       r2, [r2]
23001d3e: ldrb      r2, [r2, #6]
23001d40: cmp       r2, r3
23001d42: bne       #0x23001d70    ; -> 0x23001d70
23001d44: cbnz      r0, #0x23001d52    ; -> 0x23001d52
23001d46: movs      r2, #0
23001d48: movs      r3, #0

; loc_23001d4a
23001d4a: ldr       r1, [pc, #0xc0]
23001d4c: sub.w     r0, r1, #0x230
23001d50: b         #0x23001ca8    ; -> 0x23001ca8

; loc_23001d52
23001d52: movw      r3, #0x7a12
23001d56: umull     r1, r0, r0, r3
23001d5a: mov.w     r2, #0x3e8
23001d5e: movs      r3, #0
23001d60: addw      r0, r1, #0x3e7
23001d64: movs      r1, #0
23001d66: bl        #0x23006898    ; -> 0x23006898
23001d6a: mov       r2, r0
23001d6c: mov       r3, r1
23001d6e: b         #0x23001d4a    ; -> 0x23001d4a

; loc_23001d70
23001d70: ldr       r2, [pc, #0x9c]
23001d72: ldr       r2, [r2]
23001d74: ldrb      r2, [r2, #6]
23001d76: cmp       r2, r3
23001d78: bne       #0x23001da6    ; -> 0x23001da6
23001d7a: cbnz      r0, #0x23001d88    ; -> 0x23001d88
23001d7c: movs      r2, #0
23001d7e: movs      r3, #0

; loc_23001d80
23001d80: ldr       r1, [pc, #0x90]
23001d82: sub.w     r0, r1, #0x260
23001d86: b         #0x23001ca8    ; -> 0x23001ca8

; loc_23001d88
23001d88: movw      r3, #0x7a12
23001d8c: umull     r1, r0, r0, r3
23001d90: mov.w     r2, #0x3e8
23001d94: movs      r3, #0
23001d96: addw      r0, r1, #0x3e7
23001d9a: movs      r1, #0
23001d9c: bl        #0x23006898    ; -> 0x23006898
23001da0: mov       r2, r0
23001da2: mov       r3, r1
23001da4: b         #0x23001d80    ; -> 0x23001d80

; loc_23001da6
23001da6: ldr       r2, [pc, #0x70]
23001da8: ldr       r2, [r2]
23001daa: ldrb      r2, [r2, #6]
23001dac: cmp       r2, r3
23001dae: bne       #0x23001ddc    ; -> 0x23001ddc
23001db0: cbnz      r0, #0x23001dbe    ; -> 0x23001dbe
23001db2: movs      r2, #0
23001db4: movs      r3, #0

; loc_23001db6
23001db6: ldr       r1, [pc, #0x64]
23001db8: sub.w     r0, r1, #0x290
23001dbc: b         #0x23001ca8    ; -> 0x23001ca8

; loc_23001dbe
23001dbe: movw      r3, #0x7a12
23001dc2: umull     r0, r3, r0, r3
23001dc6: mov.w     r2, #0x3e8
23001dca: movs      r3, #0
23001dcc: movs      r1, #0
23001dce: addw      r0, r0, #0x3e7
23001dd2: bl        #0x23006898    ; -> 0x23006898
23001dd6: mov       r2, r0
23001dd8: mov       r3, r1
23001dda: b         #0x23001db6    ; -> 0x23001db6

; loc_23001ddc
23001ddc: pop       {r4, pc}
```

## `0x23001e20` — button_edge_state

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0x23001e20`–`0x23001fe0`（448 B）；search_limit=`0x23001fe0`；指令 170 条 / 416 B
- 调用 14 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_button_edge_state`、`button_edge_state`

```asm
; ENTRY
23001e20: push.w    {r4, r5, r6, r7, r8, lr}
23001e24: mov       r4, r0
23001e26: ldr       r0, [pc, #0x198]
23001e28: bl        #0x23006910    ; -> 0x23006910
23001e2c: cmp       r0, #1
23001e2e: mov       r8, r1
23001e30: mov       r1, r0
23001e32: bne       #0x23001e3a    ; -> 0x23001e3a
23001e34: ldr       r0, [pc, #0x18c]
23001e36: bl        #0x23006988    ; -> 0x23006988

; loc_23001e3a
23001e3a: lsls      r3, r4, #0x18
23001e3c: it        pl
23001e3e: mov       r5, r4
23001e40: mov.w     r3, #0xc
23001e44: it        mi
23001e46: and       r5, r4, #0x7f
23001e4a: muls      r3, r5, r3
23001e4c: ldr       r7, [pc, #0x178]
23001e4e: adds      r2, r7, r3
23001e50: ldrb      r1, [r2, #0xa]
23001e52: and       r6, r1, #0xff
23001e56: cmp       r1, #0
23001e58: bne.w     #0x23001fb4    ; -> 0x23001fb4
23001e5c: ldrb      r2, [r2, #1]
23001e5e: cmp.w     r8, #0
23001e62: bne       #0x23001f0c    ; -> 0x23001f0c
23001e64: cmp       r2, #0
23001e66: bne.w     #0x23001fb8    ; -> 0x23001fb8
23001e6a: ldrb      r2, [r7, r3]
23001e6c: cmp       r2, #1
23001e6e: uxtb      r6, r2
23001e70: bne       #0x23001ef6    ; -> 0x23001ef6
23001e72: strb.w    r8, [r7, r3]
23001e76: bl        #0x230069b0    ; -> 0x230069b0
23001e7a: cbz       r0, #0x23001eb0    ; -> 0x23001eb0
23001e7c: ldr       r3, [pc, #0x14c]
23001e7e: ldr       r3, [r3]
23001e80: ldrb      r3, [r3, #6]
23001e82: cmp       r3, r4
23001e84: bne       #0x23001e96    ; -> 0x23001e96
23001e86: movs      r1, #0xe9
23001e88: ldr       r3, [pc, #0x144]
23001e8a: ldrb      r2, [r3, #4]
23001e8c: mla       r3, r1, r2, r3
23001e90: ldrb      r3, [r3, #0x17]
23001e92: cmp       r3, #1
23001e94: beq       #0x23001eb0    ; -> 0x23001eb0

; loc_23001e96
23001e96: ldr       r3, [pc, #0x13c]
23001e98: ldr       r3, [r3]
23001e9a: ldrb      r3, [r3, #6]
23001e9c: cmp       r3, r4
23001e9e: bne       #0x23001efc    ; -> 0x23001efc
23001ea0: movs      r1, #0xe9
23001ea2: ldr       r3, [pc, #0x12c]
23001ea4: ldrb      r2, [r3, #4]
23001ea6: mla       r3, r1, r2, r3
23001eaa: ldrb      r3, [r3, #0x18]
23001eac: cmp       r3, #1
23001eae: bne       #0x23001efc    ; -> 0x23001efc

; loc_23001eb0
23001eb0: ldr       r3, [pc, #0x124]
23001eb2: movs      r1, #4
23001eb4: ldrb      r2, [r3]
23001eb6: movs      r3, #7
23001eb8: smlabb    r3, r3, r2, r1
23001ebc: ldr       r1, [pc, #0x11c]
23001ebe: rsb       r2, r2, r2, lsl #3
23001ec2: add.w     r0, r2, r5, lsl #4
23001ec6: add       r0, r1
23001ec8: add.w     r3, r3, r5, lsl #4
23001ecc: add       r3, r1
23001ece: mov       r2, r5
23001ed0: movs      r1, #1
23001ed2: ldrb      r0, [r0, #2]
23001ed4: bl        #0x230027f0    ; -> ordinary_wheel_map_queue_prefix
23001ed8: movs      r3, #0xc
23001eda: movs      r2, #1
23001edc: mla       r3, r3, r5, r7
23001ee0: strb      r2, [r3, #1]
23001ee2: strb      r2, [r3, #0xa]
23001ee4: bl        #0x230069c0    ; -> 0x230069c0
23001ee8: mov       r1, r0
23001eea: mov       r0, r4
23001eec: bl        #0x23001c60    ; -> button_continuation_schedule

; loc_23001ef0
23001ef0: mov       r0, r6
23001ef2: pop.w     {r4, r5, r6, r7, r8, pc}

; loc_23001ef6
23001ef6: ldrb      r3, [r7, r3]
23001ef8: cmp       r3, #0
23001efa: bne       #0x23001fb8    ; -> 0x23001fb8

; loc_23001efc
23001efc: bl        #0x230069b0    ; -> 0x230069b0
23001f00: mov       r1, r0
23001f02: mov       r0, r4
23001f04: bl        #0x23001c60    ; -> button_continuation_schedule
23001f08: movs      r6, #5
23001f0a: b         #0x23001ef0    ; -> 0x23001ef0

; loc_23001f0c
23001f0c: and       r1, r2, #0xff
23001f10: cmp       r2, #0
23001f12: beq       #0x23001fbc    ; -> 0x23001fbc
23001f14: ldrb      r2, [r7, r3]
23001f16: cmp       r2, #0
23001f18: bne       #0x23001f9e    ; -> 0x23001f9e
23001f1a: movs      r2, #1
23001f1c: strb      r2, [r7, r3]
23001f1e: bl        #0x23006878    ; -> 0x23006878
23001f22: cbz       r0, #0x23001f58    ; -> 0x23001f58
23001f24: ldr       r3, [pc, #0xa4]
23001f26: ldr       r3, [r3]
23001f28: ldrb      r3, [r3, #6]
23001f2a: cmp       r3, r4
23001f2c: bne       #0x23001f3e    ; -> 0x23001f3e
23001f2e: movs      r1, #0xe9
23001f30: ldr       r3, [pc, #0x9c]
23001f32: ldrb      r2, [r3, #4]
23001f34: mla       r3, r1, r2, r3
23001f38: ldrb      r3, [r3, #0x17]
23001f3a: cmp       r3, #1
23001f3c: beq       #0x23001f58    ; -> 0x23001f58

; loc_23001f3e
23001f3e: ldr       r3, [pc, #0x94]
23001f40: ldr       r3, [r3]
23001f42: ldrb      r3, [r3, #6]
23001f44: cmp       r3, r4
23001f46: bne       #0x23001fa4    ; -> 0x23001fa4
23001f48: movs      r1, #0xe9
23001f4a: ldr       r3, [pc, #0x84]
23001f4c: ldrb      r2, [r3, #4]
23001f4e: mla       r3, r1, r2, r3
23001f52: ldrb      r3, [r3, #0x18]
23001f54: cmp       r3, #1
23001f56: bne       #0x23001fa4    ; -> 0x23001fa4

; loc_23001f58
23001f58: ldr       r3, [pc, #0x7c]
23001f5a: movs      r1, #4
23001f5c: ldrb      r2, [r3]
23001f5e: movs      r3, #7
23001f60: smlabb    r3, r3, r2, r1
23001f64: ldr       r1, [pc, #0x74]
23001f66: rsb       r2, r2, r2, lsl #3
23001f6a: add.w     r0, r2, r5, lsl #4
23001f6e: add.w     r3, r3, r5, lsl #4
23001f72: add       r0, r1
23001f74: mov       r2, r5
23001f76: add       r3, r1
23001f78: ldrb      r0, [r0, #2]
23001f7a: movs      r1, #0
23001f7c: bl        #0x230027f0    ; -> ordinary_wheel_map_queue_prefix
23001f80: movs      r3, #0xc
23001f82: mla       r5, r3, r5, r7
23001f86: movs      r3, #0
23001f88: strb      r3, [r5, #1]
23001f8a: movs      r3, #1
23001f8c: strb      r3, [r5, #0xa]
23001f8e: bl        #0x230068d0    ; -> 0x230068d0
23001f92: mov       r1, r0
23001f94: mov       r0, r4
23001f96: bl        #0x23001c60    ; -> button_continuation_schedule
23001f9a: movs      r6, #2
23001f9c: b         #0x23001ef0    ; -> 0x23001ef0

; loc_23001f9e
23001f9e: ldrb      r3, [r7, r3]
23001fa0: cmp       r3, #1
23001fa2: bne       #0x23001ef0    ; -> 0x23001ef0

; loc_23001fa4
23001fa4: bl        #0x23006878    ; -> 0x23006878
23001fa8: mov       r1, r0
23001faa: mov       r0, r4
23001fac: bl        #0x23001c60    ; -> button_continuation_schedule
23001fb0: movs      r6, #4
23001fb2: b         #0x23001ef0    ; -> 0x23001ef0

; loc_23001fb4
23001fb4: movs      r6, #3
23001fb6: b         #0x23001ef0    ; -> 0x23001ef0

; loc_23001fb8
23001fb8: mov       r6, r8
23001fba: b         #0x23001ef0    ; -> 0x23001ef0

; loc_23001fbc
23001fbc: mov       r6, r1
23001fbe: b         #0x23001ef0    ; -> 0x23001ef0
```

## `0x23001fe0` — button_continuation_state

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0x23001fe0`–`0x23002180`（416 B）；search_limit=`0x230027f0`；指令 159 条 / 388 B
- 调用 12 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`ordinary_button_continuation_state`、`button_continuation_state`

```asm
; ENTRY
23001fe0: lsls      r3, r0, #0x18
23001fe2: push.w    {r4, r5, r6, r7, r8, lr}
23001fe6: mov.w     r3, #0xc
23001fea: ite       pl
23001fec: mov       r4, r0
23001fee: and       r4, r0, #0x7f
23001ff2: muls      r3, r4, r3
23001ff4: ldr       r7, [pc, #0x16c]
23001ff6: mov       r6, r0
23001ff8: adds      r5, r7, r3
23001ffa: ldrb      r2, [r5, #0xa]
23001ffc: and       r8, r2, #0xff
23002000: cbz       r2, #0x23002022    ; -> 0x23002022
23002002: movs      r1, #0
23002004: ldr       r0, [pc, #0x160]
23002006: strb      r1, [r5, #0xa]
23002008: bl        #0x23006988    ; -> 0x23006988
2300200c: ldrb      r3, [r5, #1]
2300200e: cmp       r3, #0
23002010: bne.w     #0x23002160    ; -> 0x23002160
23002014: ldrb      r0, [r5, #1]
23002016: eor       r0, r0, #1
2300201a: lsls      r0, r0, #2
2300201c: uxtb      r0, r0

; loc_2300201e
2300201e: pop.w     {r4, r5, r6, r7, r8, pc}

; loc_23002022
23002022: ldrb      r2, [r5, #1]
23002024: cbnz      r1, #0x2300207c    ; -> 0x2300207c
23002026: cbnz      r2, #0x23002072    ; -> 0x23002072
23002028: ldrb      r2, [r7, r3]
2300202a: cmp       r2, #1
2300202c: beq       #0x23002106    ; -> 0x23002106
2300202e: ldrb      r3, [r7, r3]
23002030: cmp       r3, #0
23002032: bne       #0x23002106    ; -> 0x23002106
23002034: ldr       r3, [pc, #0x134]
23002036: movs      r1, #4
23002038: ldrb      r2, [r3]
2300203a: movs      r3, #7
2300203c: smlabb    r3, r3, r2, r1
23002040: rsb       r2, r2, r2, lsl #3
23002044: add.w     r0, r2, r4, lsl #4
23002048: add.w     r3, r3, r4, lsl #4
2300204c: mov       r2, r4
2300204e: movs      r4, #1
23002050: ldr       r1, [pc, #0x11c]
23002052: add       r0, r1
23002054: add       r3, r1
23002056: ldrb      r0, [r0, #2]
23002058: movs      r1, #1
2300205a: bl        #0x230027f0    ; -> ordinary_wheel_map_queue_prefix
2300205e: strb      r4, [r5, #1]
23002060: strb      r4, [r5, #0xa]
23002062: bl        #0x230069c0    ; -> 0x230069c0
23002066: mov       r1, r0
23002068: mov       r0, r6
2300206a: bl        #0x23001c60    ; -> button_continuation_schedule
2300206e: mov       r0, r4
23002070: b         #0x2300201e    ; -> 0x2300201e

; loc_23002072
23002072: ldrb      r3, [r5, #1]
23002074: cmp       r3, #0
23002076: beq       #0x23002106    ; -> 0x23002106
23002078: movs      r0, #5
2300207a: b         #0x2300201e    ; -> 0x2300201e

; loc_2300207c
2300207c: cmp       r2, #0
2300207e: beq       #0x23002156    ; -> 0x23002156
23002080: ldrb      r2, [r7, r3]
23002082: cmp       r2, #0
23002084: bne       #0x23002110    ; -> 0x23002110
23002086: movs      r2, #1
23002088: strb      r2, [r7, r3]
2300208a: bl        #0x23006878    ; -> 0x23006878
2300208e: cbz       r0, #0x230020c4    ; -> 0x230020c4
23002090: ldr       r3, [pc, #0xe0]
23002092: ldr       r3, [r3]
23002094: ldrb      r3, [r3, #6]
23002096: cmp       r3, r6
23002098: bne       #0x230020aa    ; -> 0x230020aa
2300209a: movs      r1, #0xe9
2300209c: ldr       r3, [pc, #0xd8]
2300209e: ldrb      r2, [r3, #4]
230020a0: mla       r3, r1, r2, r3
230020a4: ldrb      r3, [r3, #0x17]
230020a6: cmp       r3, #1
230020a8: beq       #0x230020c4    ; -> 0x230020c4

; loc_230020aa
230020aa: ldr       r3, [pc, #0xd0]
230020ac: ldr       r3, [r3]
230020ae: ldrb      r3, [r3, #6]
230020b0: cmp       r3, r6
230020b2: bne       #0x2300210a    ; -> 0x2300210a
230020b4: movs      r1, #0xe9
230020b6: ldr       r3, [pc, #0xc0]
230020b8: ldrb      r2, [r3, #4]
230020ba: mla       r3, r1, r2, r3
230020be: ldrb      r3, [r3, #0x18]
230020c0: cmp       r3, #1
230020c2: bne       #0x2300210a    ; -> 0x2300210a

; loc_230020c4
230020c4: ldr       r3, [pc, #0xa4]
230020c6: movs      r1, #4
230020c8: ldrb      r2, [r3]
230020ca: movs      r3, #7
230020cc: smlabb    r3, r3, r2, r1
230020d0: ldr       r1, [pc, #0x9c]
230020d2: rsb       r2, r2, r2, lsl #3
230020d6: add.w     r0, r2, r4, lsl #4
230020da: add       r0, r1
230020dc: add.w     r3, r3, r4, lsl #4
230020e0: add       r3, r1
230020e2: mov       r2, r4
230020e4: movs      r1, #0
230020e6: ldrb      r0, [r0, #2]
230020e8: bl        #0x230027f0    ; -> ordinary_wheel_map_queue_prefix
230020ec: movs      r3, #0xc
230020ee: movs      r2, #0
230020f0: mla       r3, r3, r4, r7
230020f4: strb      r2, [r3, #1]
230020f6: movs      r2, #1
230020f8: strb      r2, [r3, #0xa]
230020fa: bl        #0x230068d0    ; -> 0x230068d0

; loc_230020fe
230020fe: mov       r1, r0
23002100: mov       r0, r6
23002102: bl        #0x23001c60    ; -> button_continuation_schedule

; loc_23002106
23002106: movs      r0, #0
23002108: b         #0x2300201e    ; -> 0x2300201e

; loc_2300210a
2300210a: bl        #0x23006878    ; -> 0x23006878
2300210e: b         #0x230020fe    ; -> 0x230020fe

; loc_23002110
23002110: ldrb      r3, [r7, r3]
23002112: cmp       r3, #1
23002114: uxtb      r7, r3
23002116: bne       #0x23002106    ; -> 0x23002106
23002118: ldr       r3, [pc, #0x50]
2300211a: movs      r1, #4
2300211c: ldrb      r2, [r3]
2300211e: movs      r3, #7
23002120: smlabb    r3, r3, r2, r1
23002124: ldr       r1, [pc, #0x48]
23002126: rsb       r2, r2, r2, lsl #3
2300212a: add.w     r0, r2, r4, lsl #4
2300212e: add       r0, r1
23002130: add.w     r3, r3, r4, lsl #4
23002134: add       r3, r1
23002136: mov       r2, r4
23002138: mov       r1, r8
2300213a: ldrb      r0, [r0, #2]
2300213c: bl        #0x230027f0    ; -> ordinary_wheel_map_queue_prefix
23002140: strb.w    r8, [r5, #1]
23002144: strb      r7, [r5, #0xa]
23002146: bl        #0x230068d0    ; -> 0x230068d0
2300214a: mov       r1, r0
2300214c: mov       r0, r6
2300214e: bl        #0x23001c60    ; -> button_continuation_schedule
23002152: movs      r0, #2
23002154: b         #0x2300201e    ; -> 0x2300201e

; loc_23002156
23002156: ldrb      r3, [r5, #1]
23002158: cmp       r3, #0
2300215a: bne       #0x23002106    ; -> 0x23002106
2300215c: movs      r0, #6
2300215e: b         #0x2300201e    ; -> 0x2300201e

; loc_23002160
23002160: movs      r0, #3
23002162: b         #0x2300201e    ; -> 0x2300201e
```

## `0x230027f0` — ordinary_wheel_map_queue_prefix

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0x230027f0`–`0x230029cc`（476 B）；search_limit=`0x23002a18`；指令 165 条 / 450 B
- 调用 24 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`button_wheel_map`、`ordinary_wheel_map_queue_prefix`

```asm
; ENTRY
230027f0: push.w    {r4, r5, r6, r7, r8, sb, sl, lr}
230027f4: ldrb      r4, [r3]
230027f6: mov       r5, r3
230027f8: cmp       r1, #1
230027fa: sub.w     r3, r4, #0x10
230027fe: mov       r6, r0
23002800: mov       r7, r1
23002802: mov       r8, r2
23002804: sub       sp, #0x48
23002806: uxtb      r3, r3
23002808: bne.w     #0x23002928    ; -> 0x23002928
2300280c: cmp       r3, #1
2300280e: bhi       #0x23002868    ; -> 0x23002868

; loc_23002810
23002810: ldr       r3, [pc, #0x1a0]
23002812: ldrb      r2, [r3, #1]
23002814: cmp       r2, #0
23002816: beq.w     #0x2300291e    ; -> 0x2300291e

; loc_2300281a
2300281a: ldrb      r3, [r5]
2300281c: ldr       r4, [pc, #0x198]
2300281e: strb.w    r3, [sp, #8]
23002822: ldrb      r3, [r5, #1]
23002824: strb.w    r6, [sp, #5]
23002828: strb.w    r3, [sp, #9]
2300282c: ldrb      r3, [r5, #2]
2300282e: strb.w    r7, [sp, #4]
23002832: strb.w    r3, [sp, #0xa]
23002836: ldrb      r3, [r5, #3]
23002838: strh.w    r8, [sp, #6]
2300283c: strb.w    r3, [sp, #0xb]
23002840: ldrb      r3, [r5, #4]
23002842: strb.w    r3, [sp, #0xc]

; loc_23002846
23002846: movs      r2, #0
23002848: movs      r3, #0
2300284a: mov       r0, r4
2300284c: add       r1, sp, #4
2300284e: bl        #0x230068a8    ; -> 0x230068a8
23002852: cmp       r0, #0
23002854: bne.w     #0x230029aa    ; -> 0x230029aa
23002858: ldr       r3, [pc, #0x160]
2300285a: mov       r1, r7
2300285c: ldrh      r0, [r3]
2300285e: bl        #0x230069a8    ; -> 0x230069a8
23002862: add       sp, #0x48
23002864: pop.w     {r4, r5, r6, r7, r8, sb, sl, pc}

; loc_23002868
23002868: cmp       r0, #1
2300286a: bne       #0x230028b0    ; -> 0x230028b0
2300286c: subs      r4, #1
2300286e: ldr.w     sb, [pc, #0x150]
23002872: lsl.w     r4, r0, r4

; loc_23002876
23002876: ldaex     r3, [sb]
2300287a: orrs      r3, r4
2300287c: stlex     r2, r3, [sb]
23002880: cmp       r2, #0
23002882: bne       #0x23002876    ; -> 0x23002876
23002884: bl        #0x23006930    ; -> 0x23006930
23002888: cmp       r0, #1
2300288a: bne       #0x230028c8    ; -> 0x230028c8
2300288c: bl        #0x23003f48    ; -> 0x23003f48
23002890: cmp       r0, #7
23002892: beq       #0x230028b0    ; -> 0x230028b0
23002894: mov       r0, sb
23002896: bl        #0x230069d0    ; -> 0x230069d0
2300289a: mov       r3, r0
2300289c: ldr       r0, [pc, #0x124]
2300289e: bl        #0x230069d0    ; -> 0x230069d0
230028a2: add       r1, sp, #4
230028a4: orrs      r3, r0
230028a6: movs      r0, #7
230028a8: strb.w    r3, [sp, #6]
230028ac: bl        #0x23003fd0    ; -> 0x23003fd0

; loc_230028b0
230028b0: movs      r3, #1
230028b2: ldr       r2, [pc, #0x108]
230028b4: lsl.w     r3, r3, r8
230028b8: ldrh      r1, [r2]
230028ba: orrs      r3, r1
230028bc: strh      r3, [r2]
230028be: ldrb      r3, [r5]
230028c0: subs      r3, #0x10
230028c2: cmp       r3, #1
230028c4: bhi       #0x2300281a    ; -> 0x2300281a
230028c6: b         #0x23002810    ; -> 0x23002810

; loc_230028c8
230028c8: bl        #0x23006930    ; -> 0x23006930
230028cc: cmp       r0, #0
230028ce: bne       #0x230028b0    ; -> 0x230028b0
230028d0: mov       r0, sb
230028d2: bl        #0x230069d0    ; -> 0x230069d0
230028d6: mov       r3, r0
230028d8: ldr       r0, [pc, #0xe8]
230028da: bl        #0x230069d0    ; -> 0x230069d0
230028de: orrs      r3, r0
230028e0: mov       r0, r6
230028e2: strb.w    r3, [sp, #3]
230028e6: bl        #0x23006980    ; -> 0x23006980
230028ea: cbnz      r0, #0x23002910    ; -> 0x23002910
230028ec: ldrb.w    r3, [sp, #3]
230028f0: strb.w    r0, [sp, #5]
230028f4: strh.w    r0, [sp, #6]
230028f8: str       r0, [sp, #8]
230028fa: movs      r1, #8
230028fc: add       r0, sp, #4
230028fe: strb.w    r3, [sp, #4]
23002902: bl        #0x230068c0    ; -> 0x230068c0
23002906: ldrb.w    r0, [sp, #3]
2300290a: bl        #0x23006998    ; -> 0x23006998
2300290e: b         #0x230028b0    ; -> 0x230028b0

; loc_23002910
23002910: mov       r2, r6
23002912: add.w     r1, sp, #3
23002916: movs      r0, #2
23002918: bl        #0x230068b8    ; -> 0x230068b8
2300291c: b         #0x230028b0    ; -> 0x230028b0

; loc_2300291e
2300291e: movs      r2, #1
23002920: ldr       r1, [pc, #0xa4]
23002922: strb      r2, [r3, #1]
23002924: strb      r2, [r1]
23002926: b         #0x2300281a    ; -> 0x2300281a

; loc_23002928
23002928: cmp       r3, #1
2300292a: bls       #0x23002970    ; -> 0x23002970
2300292c: mov.w     sl, #1
23002930: subs      r4, #1
23002932: lsl.w     r4, sl, r4
23002936: mvns      r4, r4
23002938: ldr.w     sb, [pc, #0x84]

; loc_2300293c
2300293c: ldaex     r3, [sb]
23002940: ands      r3, r4
23002942: stlex     r2, r3, [sb]
23002946: cmp       r2, #0
23002948: bne       #0x2300293c    ; -> 0x2300293c
2300294a: bl        #0x23006930    ; -> 0x23006930
2300294e: cmp       r0, sl
23002950: bne       #0x23002982    ; -> 0x23002982
23002952: bl        #0x23003f48    ; -> 0x23003f48
23002956: cmp       r0, #7
23002958: beq       #0x2300296c    ; -> 0x2300296c
2300295a: mov       r0, sb
2300295c: bl        #0x230069d0    ; -> 0x230069d0
23002960: add       r1, sp, #4
23002962: strb.w    r0, [sp, #6]
23002966: movs      r0, #7
23002968: bl        #0x23003fd0    ; -> 0x23003fd0

; loc_2300296c
2300296c: bl        #0x230069a0    ; -> 0x230069a0

; loc_23002970
23002970: movs      r2, #1
23002972: ldr       r1, [pc, #0x48]
23002974: lsl.w     r2, r2, r8
23002978: ldrh      r3, [r1]
2300297a: bic.w     r3, r3, r2
2300297e: strh      r3, [r1]
23002980: b         #0x2300281a    ; -> 0x2300281a

; loc_23002982
23002982: bl        #0x23006930    ; -> 0x23006930
23002986: cmp       r0, #0
23002988: bne       #0x23002970    ; -> 0x23002970
2300298a: mov       r0, sb
2300298c: bl        #0x230069d0    ; -> 0x230069d0
23002990: mov       r3, r0
23002992: ldr       r0, [pc, #0x30]
23002994: bl        #0x230069d0    ; -> 0x230069d0
23002998: mov       r2, sl
2300299a: orrs      r3, r0
2300299c: add       r1, sp, #4
2300299e: movs      r0, #2
230029a0: strb.w    r3, [sp, #4]
230029a4: bl        #0x230068b8    ; -> 0x230068b8
230029a8: b         #0x23002970    ; -> 0x23002970

; loc_230029aa
230029aa: mov       r0, r4
230029ac: bl        #0x230068a0    ; -> 0x230068a0
230029b0: b         #0x23002846    ; -> 0x23002846
```

## `0x23002a18` — report_build

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0x23002a18`–`0x23002c5c`（580 B）；search_limit=`0x23002c5c`；指令 197 条 / 550 B
- 调用 9 条；返回点 1 个；尾转移 0 条；跳转表 1 个
- 跳转表：
  - `0x23002a2a` tbh bound=8 cases=9 table=`0x23002a2e`–`0x23002a40`

```asm
; ENTRY
23002a18: push.w    {r4, r5, r6, r7, r8, sb, sl, fp, lr}
23002a1c: subs      r0, #2
23002a1e: mov       r6, r1
23002a20: mov       r5, r2
23002a22: sub       sp, #0x14
23002a24: cmp       r0, #8
23002a26: bhi.w     #0x23002c16    ; -> 0x23002c16
23002a2a: tbh       [pc, r0, lsl #1]

; loc_23002a40
23002a40: mov.w     r8, #0xc
23002a44: movs      r7, #1

; loc_23002a46
23002a46: add.w     r3, r5, r8
23002a4a: subs      r3, #1
23002a4c: udiv      r3, r3, r8
23002a50: mov.w     sl, #0
23002a54: subs      r3, #1
23002a56: uxth      r4, r3

; loc_23002a58
23002a58: movs      r2, #0xf
23002a5a: movs      r1, #0
23002a5c: add.w     r0, sp, #1
23002a60: bl        #0x23006978    ; -> 0x23006978
23002a64: uxth.w    r3, sl
23002a68: cmp       r4, r3
23002a6a: bne.w     #0x23002c3a    ; -> 0x23002c3a
23002a6e: mov       fp, r5
23002a70: mov       sb, r5
23002a72: mov       r2, r5
23002a74: mov       r1, r6
23002a76: add.w     r0, sp, #2
23002a7a: bl        #0x23006860    ; -> 0x23006860
23002a7e: orn       r3, r7, #0x7f
23002a82: strb.w    r3, [sp]

; loc_23002a86
23002a86: add.w     r3, sb, #2
23002a8a: movs      r2, #0x10
23002a8c: mov       r1, sp
23002a8e: movs      r0, #5
23002a90: strb.w    r3, [sp, #0xe]
23002a94: bl        #0x23006940    ; -> 0x23006940
23002a98: cmp       r0, #0
23002a9a: beq.w     #0x23002c16    ; -> 0x23002c16
23002a9e: add.w     sl, sl, #1
23002aa2: uxth.w    r3, sl
23002aa6: sub.w     sb, r5, sb
23002aaa: cmp       r4, r3
23002aac: add       r6, fp
23002aae: uxth.w    r5, sb
23002ab2: bhs       #0x23002a58    ; -> 0x23002a58
23002ab4: b         #0x23002bae    ; -> 0x23002bae

; loc_23002ab6
23002ab6: ldrb      r3, [r1]
23002ab8: ldr       r4, [pc, #0x194]
23002aba: movs      r0, #1
23002abc: strb      r3, [r4]
23002abe: bl        #0x23006840    ; -> 0x23006840
23002ac2: cmp       r0, #0
23002ac4: beq       #0x23002bae    ; -> 0x23002bae
23002ac6: movs      r2, #0xf
23002ac8: movs      r1, #0
23002aca: add.w     r0, sp, #1
23002ace: bl        #0x23006978    ; -> 0x23006978
23002ad2: movs      r3, #3
23002ad4: strb.w    r3, [sp]
23002ad8: ldrb      r3, [r4]
23002ada: movs      r2, #0x10
23002adc: strb.w    r3, [sp, #2]
23002ae0: movs      r3, #0xa
23002ae2: mov       r1, sp
23002ae4: movs      r0, #1
23002ae6: strb.w    r3, [sp, #0xe]
23002aea: bl        #0x23006940    ; -> 0x23006940

; loc_23002aee
23002aee: add       sp, #0x14
23002af0: pop.w     {r4, r5, r6, r7, r8, sb, sl, fp, pc}

; loc_23002af4
23002af4: movs      r2, #0xf
23002af6: movs      r1, #0
23002af8: add.w     r0, sp, #1
23002afc: bl        #0x23006978    ; -> 0x23006978
23002b00: movs      r3, #3
23002b02: strb.w    r3, [sp]
23002b06: ldr.w     r3, [r6, #1]
23002b0a: ldr       r5, [pc, #0x144]
23002b0c: str.w     r3, [sp, #3]
23002b10: ldrh.w    r3, [r6, #5]
23002b14: movs      r2, #0x10
23002b16: strh.w    r3, [sp, #7]
23002b1a: ldrb      r3, [r6, #7]
23002b1c: mov       r1, sp
23002b1e: strb.w    r3, [sp, #9]
23002b22: ldrb      r3, [r5]
23002b24: movs      r0, #1
23002b26: strb.w    r3, [sp, #2]
23002b2a: movs      r3, #0xa
23002b2c: strb.w    r3, [sp, #0xe]
23002b30: bl        #0x23006940    ; -> 0x23006940
23002b34: cmp       r0, #0
23002b36: bne       #0x23002bae    ; -> 0x23002bae
23002b38: mrs       r4, basepri
23002b3c: movs      r3, #0x60
23002b3e: msr       basepri_max, r3
23002b42: isb       sy
23002b46: ldr       r6, [pc, #0x10c]
23002b48: ldrb.w    r2, [r6, #0x281]
23002b4c: ldrb.w    r3, [r6, #0x282]
23002b50: cbz       r2, #0x23002bb2    ; -> 0x23002bb2
23002b52: movs      r2, #0x19
23002b54: mov       r5, sp
23002b56: mla       r2, r2, r3, r6
23002b5a: add.w     ip, sp, #0x10
23002b5e: addw      r2, r2, #0x28e

; loc_23002b62
23002b62: mov       r7, r5
23002b64: ldm       r7!, {r0, r1}
23002b66: cmp       r7, ip
23002b68: str       r0, [r2]
23002b6a: str       r1, [r2, #4]
23002b6c: mov       r5, r7
23002b6e: add.w     r2, r2, #8
23002b72: bne       #0x23002b62    ; -> 0x23002b62
23002b74: movs      r2, #0x19
23002b76: movs      r1, #0x10
23002b78: mla       r2, r2, r3, r6
23002b7c: adds      r3, #1
23002b7e: strb.w    r1, [r2, #0x28c]
23002b82: ldrb.w    r2, [r6, #0x284]
23002b86: uxtb      r3, r3
23002b88: cmp       r2, r3
23002b8a: it        ls
23002b8c: movs      r3, #0
23002b8e: ldrb.w    r2, [r6, #0x283]
23002b92: strb.w    r3, [r6, #0x282]
23002b96: cmp       r2, r3
23002b98: itt       eq
23002b9a: movs      r3, #1
23002b9c: strb.w    r3, [r6, #0x280]
23002ba0: movs      r3, #0
23002ba2: strb.w    r3, [r6, #0x281]

; loc_23002ba6
23002ba6: msr       basepri, r4
23002baa: isb       sy

; loc_23002bae
23002bae: movs      r0, #1
23002bb0: b         #0x23002aee    ; -> 0x23002aee

; loc_23002bb2
23002bb2: cbnz      r3, #0x23002bb8    ; -> 0x23002bb8
23002bb4: ldrb.w    r3, [r6, #0x284]

; loc_23002bb8
23002bb8: movw      r1, #0x28e
23002bbc: movs      r2, #0x19
23002bbe: subs      r3, #1
23002bc0: uxtb      r3, r3
23002bc2: smlabb    r3, r2, r3, r1
23002bc6: adds      r1, r6, r3
23002bc8: ldrb      r3, [r6, r3]
23002bca: and       r3, r3, #0x3f
23002bce: cmp       r3, #3
23002bd0: bne       #0x23002c0e    ; -> 0x23002c0e
23002bd2: ldrsh.w   r3, [r1, #6]
23002bd6: ldrsh.w   r2, [sp, #6]
23002bda: ldr       r6, [pc, #0x7c]
23002bdc: add       r3, r2
23002bde: cmp       r3, r6
23002be0: movw      r0, #0x7fff
23002be4: it        lt
23002be6: mov       r3, r6
23002be8: ldrsh.w   r2, [r1, #4]
23002bec: ldrsh.w   r7, [sp, #4]
23002bf0: cmp       r3, r0
23002bf2: add       r2, r7
23002bf4: it        ge
23002bf6: mov       r3, r0
23002bf8: cmp       r2, r6
23002bfa: it        lt
23002bfc: mov       r2, r6
23002bfe: cmp       r2, r0
23002c00: it        ge
23002c02: mov       r2, r0
23002c04: strh      r3, [r1, #6]
23002c06: ldrb      r3, [r5]
23002c08: strh      r2, [r1, #4]
23002c0a: strb      r3, [r1, #2]
23002c0c: b         #0x23002ba6    ; -> 0x23002ba6

; loc_23002c0e
23002c0e: msr       basepri, r4
23002c12: isb       sy

; loc_23002c16
23002c16: movs      r0, #0
23002c18: b         #0x23002aee    ; -> 0x23002aee

; loc_23002c1a
23002c1a: mov.w     r8, #8
23002c1e: movs      r7, #5
23002c20: b         #0x23002a46    ; -> 0x23002a46

; loc_23002c22
23002c22: mov.w     r8, #8
23002c26: movs      r7, #4
23002c28: b         #0x23002a46    ; -> 0x23002a46

; loc_23002c2a
23002c2a: mov.w     r8, #8
23002c2e: movs      r7, #6
23002c30: b         #0x23002a46    ; -> 0x23002a46

; loc_23002c32
23002c32: mov.w     r8, #0xc
23002c36: movs      r7, #7
23002c38: b         #0x23002a46    ; -> 0x23002a46

; loc_23002c3a
23002c3a: mov       r2, r8
23002c3c: mov       r1, r6
23002c3e: add.w     r0, sp, #2
23002c42: mov       sb, r8
23002c44: mov       fp, r8
23002c46: strb.w    r7, [sp]
23002c4a: bl        #0x23006860    ; -> 0x23006860
23002c4e: b         #0x23002a86    ; -> 0x23002a86
```

## `0x23002c5c` — Ordinary mouse application completion (copied code)

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0x23002c5c`–`0x23002cbc`（96 B）；search_limit=`0x23002cbc`；指令 36 条 / 86 B
- 调用 6 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`app_complete`、`Ordinary mouse application completion (copied code)`

```asm
; ENTRY
23002c5c: push      {r4, lr}
23002c5e: sub       sp, #0x20
23002c60: ldr       r3, [pc, #0x50]
23002c62: lda       r4, [r3]
23002c66: cmp       r4, #1
23002c68: bne       #0x23002cae    ; -> 0x23002cae
23002c6a: mov       r0, r4
23002c6c: bl        #0x23006980    ; -> 0x23006980
23002c70: cbz       r0, #0x23002c78    ; -> 0x23002c78
23002c72: mov       r0, r4
23002c74: bl        #0x23002e08    ; -> ring_pop

; loc_23002c78
23002c78: add       r1, sp, #4
23002c7a: movs      r0, #1
23002c7c: bl        #0x23002dc0    ; -> 0x23002dc0
23002c80: mov       r1, r0
23002c82: cbz       r0, #0x23002ca8    ; -> 0x23002ca8
23002c84: ldr       r4, [pc, #0x30]
23002c86: add       r3, sp, #8
23002c88: ldm       r3!, {r0, r1}
23002c8a: str       r0, [r4]
23002c8c: str       r1, [r4, #4]
23002c8e: ldr       r0, [pc, #0x24]
23002c90: movs      r1, #0
23002c92: bl        #0x23006960    ; -> 0x23006960
23002c96: movs      r1, #8
23002c98: mov       r0, r4
23002c9a: bl        #0x230068c0    ; -> 0x230068c0
23002c9e: subs      r0, #0
23002ca0: it        ne
23002ca2: movs      r0, #1

; loc_23002ca4
23002ca4: add       sp, #0x20
23002ca6: pop       {r4, pc}

; loc_23002ca8
23002ca8: ldr       r0, [pc, #8]
23002caa: bl        #0x23006960    ; -> 0x23006960

; loc_23002cae
23002cae: movs      r0, #0
23002cb0: b         #0x23002ca4    ; -> 0x23002ca4
```

## `0x23002cbc` — usb_consumer

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0x23002cbc`–`0x23002d1c`（96 B）；search_limit=`0x23002e08`；指令 34 条 / 84 B
- 调用 5 条；返回点 0 个；尾转移 0 条；跳转表 1 个
- 跳转表：
  - `0x23002cdc` tbb bound=7 cases=8 table=`0x23002ce0`–`0x23002ce8`

```asm
; ENTRY
23002cbc: push      {r3, r4, r5, lr}
23002cbe: ldr       r5, [pc, #0x58]

; loc_23002cc0
23002cc0: mov.w     r2, #-1
23002cc4: mov.w     r3, #-1
23002cc8: mov       r0, r5
23002cca: bl        #0x23006880    ; -> 0x23006880
23002cce: mov       r4, r0
23002cd0: cbz       r0, #0x23002cf6    ; -> 0x23002cf6
23002cd2: ldrb      r3, [r0, #5]
23002cd4: ldrb      r2, [r0, #4]
23002cd6: subs      r3, #2
23002cd8: cmp       r3, #7
23002cda: bhi       #0x23002cf0    ; -> 0x23002cf0
23002cdc: tbb       [pc, r3]

; loc_23002ce8
23002ce8: adds      r1, r0, #6
23002cea: movs      r0, #2

; loc_23002cec
23002cec: bl        #0x23002a18    ; -> report_build

; loc_23002cf0
23002cf0: mov       r0, r4
23002cf2: bl        #0x230069c8    ; -> 0x230069c8

; loc_23002cf6
23002cf6: bl        #0x230068d8    ; -> 0x230068d8
23002cfa: bl        #0x230068b0    ; -> 0x230068b0
23002cfe: b         #0x23002cc0    ; -> 0x23002cc0

; loc_23002d00
23002d00: adds      r1, r0, #6
23002d02: movs      r0, #3
23002d04: b         #0x23002cec    ; -> 0x23002cec

; loc_23002d06
23002d06: adds      r1, r0, #6
23002d08: movs      r0, #7
23002d0a: b         #0x23002cec    ; -> 0x23002cec

; loc_23002d0c
23002d0c: adds      r1, r0, #6
23002d0e: movs      r0, #6
23002d10: b         #0x23002cec    ; -> 0x23002cec

; loc_23002d12
23002d12: adds      r1, r0, #6
23002d14: movs      r0, #9
23002d16: b         #0x23002cec    ; -> 0x23002cec
```

## `0x23002e08` — ring_pop

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`bounded_prefix_extended_to_cfg_closure`；body=`disjoint_entry_root`
- 恢复范围：`0x23002e08`–`0x23002e5c`（84 B）；search_limit=`0x23004ea8`；指令 32 条 / 78 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
23002e08: push      {r4, r5, r6, lr}
23002e0a: mov.w     r4, #0x280
23002e0e: ldr       r1, [pc, #0x48]
23002e10: mla       r2, r4, r0, r1
23002e14: ldrb      r3, [r2, #1]
23002e16: cbnz      r3, #0x23002e52    ; -> 0x23002e52
23002e18: mrs       r5, basepri
23002e1c: movs      r3, #0x60
23002e1e: msr       basepri_max, r3
23002e22: isb       sy
23002e26: ldrb      r3, [r2, #3]
23002e28: ldrb      r6, [r2, #4]
23002e2a: adds      r3, #1
23002e2c: uxtb      r3, r3
23002e2e: cmp       r6, r3
23002e30: it        ls
23002e32: movs      r3, #0
23002e34: ldrb      r6, [r2, #2]
23002e36: strb      r3, [r2, #3]
23002e38: cmp       r6, r3
23002e3a: itt       eq
23002e3c: movs      r3, #1
23002e3e: strb      r3, [r2, #1]
23002e40: movs      r3, #0
23002e42: muls      r0, r4, r0
23002e44: strb      r3, [r1, r0]
23002e46: msr       basepri, r5
23002e4a: isb       sy
23002e4e: movs      r0, #1

; loc_23002e50
23002e50: pop       {r4, r5, r6, pc}

; loc_23002e52
23002e52: movs      r0, #0
23002e54: b         #0x23002e50    ; -> 0x23002e50
```

## `0x23004ea8` — Original mouse class callback veneer (copied code)

- V5 类型：V5: 已声明有限入口/块
- 恢复状态：`cfg_closed_body=True`；delta=`already_at_equivalent_closure`；body=`disjoint_entry_root`
- 恢复范围：`0x23004ea8`–`0x23004eac`（4 B）；search_limit=`0x230069e0`；指令 1 条 / 4 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`app_complete_outer`、`Original mouse class callback veneer (copied code)`

```asm
; ENTRY
23004ea8: b.w       #0x23002c5c    ; -> Ordinary mouse application completion (copied code)
```

