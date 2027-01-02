# 接收器 CPURAD 完整 CFG 恢复汇编

本文件由 `recover.py` 生成。每个条目从 V5 原入口根开始，以递归下降恢复所有可达控制流；`search_limit` 是扫描边界，不代表函数长度，函数体范围以 `footprint_end` 为准。标签是实验性地址别名，不是原厂符号。

输入镜像固定 SHA-256：`3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3`

## `0xe0b267c` — ordinary_gate_set

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b267c`–`0xe0b26bc`（64 B）；search_limit=`0xe0b26bc`；指令 18 条 / 48 B
- 调用 2 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e0b267c: movs      r2, #1
0e0b267e: push      {r3, lr}
0e0b2680: ldr       r3, [pc, #0x28]

; loc_0e0b2682
0e0b2682: ldaex     r1, [r3]
0e0b2686: cmp       r1, #0
0e0b2688: bne       #0xe0b2692    ; -> 0xe0b2692
0e0b268a: stlex     r0, r2, [r3]
0e0b268e: cmp       r0, #0
0e0b2690: bne       #0xe0b2682    ; -> 0xe0b2682

; loc_0e0b2692
0e0b2692: bne       #0xe0b26aa    ; -> 0xe0b26aa
0e0b2694: ldr       r0, [pc, #0x18]
0e0b2696: bl        #0xe0bcf52    ; -> clear_busy
0e0b269a: ldr       r0, [pc, #0x18]
0e0b269c: bl        #0xe0bcf52    ; -> clear_busy
0e0b26a0: pop.w     {r3, lr}
0e0b26a4: ldr       r0, [pc, #0x10]
0e0b26a6: b.w       #0xe0bcf52    ; -> clear_busy

; loc_0e0b26aa
0e0b26aa: pop       {r3, pc}
```

## `0xe0b26bc` — ordinary_gate_clear

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b26bc`–`0xe0b26e4`（40 B）；search_limit=`0xe0b26f4`；指令 12 条 / 30 B
- 调用 0 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e0b26bc: movs      r2, #0
0e0b26be: ldr       r3, [pc, #0x1c]

; loc_0e0b26c0
0e0b26c0: ldaex     r1, [r3]
0e0b26c4: cmp       r1, #1
0e0b26c6: bne       #0xe0b26d0    ; -> 0xe0b26d0
0e0b26c8: stlex     r0, r2, [r3]
0e0b26cc: cmp       r0, #0
0e0b26ce: bne       #0xe0b26c0    ; -> 0xe0b26c0

; loc_0e0b26d0
0e0b26d0: bne       #0xe0b26d8    ; -> 0xe0b26d8
0e0b26d2: ldr       r0, [pc, #0xc]
0e0b26d4: b.w       #0xe0bcf52    ; -> clear_busy

; loc_0e0b26d8
0e0b26d8: bx        lr
```

## `0xe0b26f4` — ordinary gated coalesced notification

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b26f4`–`0xe0b270c`（24 B）；search_limit=`0xe0b270c`；指令 8 条 / 20 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个
- 历史别名：`notify_event`、`ordinary gated coalesced notification`

```asm
; ENTRY
0e0b26f4: cbnz      r0, #0xe0b2704    ; -> 0xe0b2704
0e0b26f6: movs      r2, #0

; loc_0e0b26f8
0e0b26f8: ldr       r1, [pc, #0xc]
0e0b26fa: movs      r3, #0
0e0b26fc: sub.w     r0, r1, #0xe0
0e0b2700: b.w       #0xe0bbaf8    ; -> generic post boundary

; loc_0e0b2704
0e0b2704: movs      r2, #0x5e
0e0b2706: b         #0xe0b26f8    ; -> 0xe0b26f8
```

## `0xe0b270c` — ordinary gated coalesced notification

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b270c`–`0xe0b2738`（44 B）；search_limit=`0xe0b27f8`；指令 14 条 / 36 B
- 调用 0 条；返回点 1 个；尾转移 1 条；跳转表 0 个
- 历史别名：`notify_after_admission`、`ordinary gated coalesced notification`

```asm
; ENTRY
0e0b270c: ldr       r3, [pc, #0x20]
0e0b270e: lda       r3, [r3]
0e0b2712: cbz       r3, #0xe0b272e    ; -> 0xe0b272e
0e0b2714: movs      r0, #1
0e0b2716: ldr       r3, [pc, #0x1c]

; loc_0e0b2718
0e0b2718: ldaex     r2, [r3]
0e0b271c: cmp       r2, #0
0e0b271e: bne       #0xe0b2728    ; -> 0xe0b2728
0e0b2720: stlex     r1, r0, [r3]
0e0b2724: cmp       r1, #0
0e0b2726: bne       #0xe0b2718    ; -> 0xe0b2718

; loc_0e0b2728
0e0b2728: bne       #0xe0b272e    ; -> 0xe0b272e
0e0b272a: b.w       #0xe0b26f4    ; -> ordinary gated coalesced notification

; loc_0e0b272e
0e0b272e: bx        lr
```

## `0xe0b27f8` — ordinary_worker_start

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b27f8`–`0xe0b2894`（156 B）；search_limit=`0xe0b2a94`；指令 42 条 / 122 B
- 调用 8 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e0b27f8: push      {r4, r5, r6, r7, lr}
0e0b27fa: sub       sp, #0x24
0e0b27fc: bl        #0xe0bcf8a    ; -> reset_six_rings
0e0b2800: movs      r6, #0x9d
0e0b2802: bl        #0xe0b27a4    ; -> 0xe0b27a4
0e0b2806: movs      r7, #0
0e0b2808: bl        #0xe0b2774    ; -> 0xe0b2774
0e0b280c: movs      r4, #0
0e0b280e: mvn       r3, #0xc
0e0b2812: ldr       r5, [pc, #0x60]
0e0b2814: strd      r3, r4, [sp, #0xc]
0e0b2818: mov.w     r2, #0x400
0e0b281c: mov       r0, r5
0e0b281e: strd      r6, r7, [sp, #0x18]
0e0b2822: strd      r4, r4, [sp, #4]
0e0b2826: ldr       r3, [pc, #0x50]
0e0b2828: ldr       r1, [pc, #0x50]
0e0b282a: str       r4, [sp]
0e0b282c: bl        #0xe0bbbe0    ; -> 0xe0bbbe0
0e0b2830: ldr       r1, [pc, #0x4c]
0e0b2832: mov       r0, r5
0e0b2834: bl        #0xe0c236c    ; -> 0xe0c236c
0e0b2838: mov       r0, r5
0e0b283a: bl        #0xe0bc2ac    ; -> 0xe0bc2ac
0e0b283e: movs      r3, #3
0e0b2840: ldr       r5, [pc, #0x40]
0e0b2842: strd      r4, r3, [sp, #8]
0e0b2846: mov.w     r2, #0x400
0e0b284a: mov       r0, r5
0e0b284c: strd      r6, r7, [sp, #0x18]
0e0b2850: strd      r4, r4, [sp]
0e0b2854: ldr       r3, [pc, #0x30]
0e0b2856: ldr       r1, [pc, #0x34]
0e0b2858: str       r4, [sp, #0x10]
0e0b285a: bl        #0xe0bbbe0    ; -> 0xe0bbbe0
0e0b285e: ldr       r1, [pc, #0x30]
0e0b2860: mov       r0, r5
0e0b2862: bl        #0xe0c236c    ; -> 0xe0c236c
0e0b2866: mov       r0, r5
0e0b2868: add       sp, #0x24
0e0b286a: pop.w     {r4, r5, r6, r7, lr}
0e0b286e: b.w       #0xe0bbe10    ; -> 0xe0bbe10
```

## `0xe0b2a94` — followup_consumer_prefix

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b2a94`–`0xe0b2ad8`（68 B）；search_limit=`0xe0b2b28`；指令 17 条 / 48 B
- 调用 2 条；返回点 0 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0b2a94: ldr       r5, [pc, #0x38]
0e0b2a96: ldr       r4, [pc, #0x3c]

; loc_0e0b2a98
0e0b2a98: mov.w     r2, #-1
0e0b2a9c: mov.w     r3, #-1
0e0b2aa0: mov       r1, sp
0e0b2aa2: mov       r0, r5
0e0b2aa4: bl        #0xe0bb424    ; -> 0xe0bb424
0e0b2aa8: cmp       r0, #0
0e0b2aaa: bne       #0xe0b2a98    ; -> 0xe0b2a98
0e0b2aac: movs      r2, #4
0e0b2aae: ldrh.w    r3, [sp]
0e0b2ab2: add.w     r1, sp, r2
0e0b2ab6: add       r0, sp, #8
0e0b2ab8: str       r4, [sp, #4]
0e0b2aba: strh.w    r3, [sp, #6]
0e0b2abe: bl        #0xe0bdaf0    ; -> mixed_dispatch_boundary
0e0b2ac2: b         #0xe0b2a98    ; -> 0xe0b2a98
```

## `0xe0b2b28` — ring_init

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b2b28`–`0xe0b2b44`（28 B）；search_limit=`0xe0b2b78`；指令 9 条 / 24 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0b2b28: mov.w     r3, #0x280
0e0b2b2c: mov.w     r1, #0x100
0e0b2b30: muls      r0, r3, r0
0e0b2b32: ldr       r3, [pc, #0xc]
0e0b2b34: adds      r2, r0, r3
0e0b2b36: str       r1, [r3, r0]
0e0b2b38: movw      r3, #0x1919
0e0b2b3c: strh      r3, [r2, #4]
0e0b2b3e: bx        lr
```

## `0xe0b2b78` — rate_divisor_existing

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b2b78`–`0xe0b2bc8`（80 B）；search_limit=`0xe0b351c`；指令 32 条 / 68 B
- 调用 0 条；返回点 8 个；尾转移 0 条；跳转表 1 个
- 历史别名：`rate_divisor`、`rate_divisor_existing`
- 跳转表：
  - `0xe0b2b88` tbb bound=7 cases=8 table=`0xe0b2b8c`–`0xe0b2b94`

```asm
; ENTRY
0e0b2b78: ldr       r3, [pc, #0x48]
0e0b2b7a: ldrb      r0, [r3]
0e0b2b7c: cmp       r0, #8
0e0b2b7e: bhi       #0xe0b2ba0    ; -> 0xe0b2ba0
0e0b2b80: cbz       r0, #0xe0b2bc2    ; -> 0xe0b2bc2
0e0b2b82: subs      r0, #1
0e0b2b84: cmp       r0, #7
0e0b2b86: bhi       #0xe0b2b98    ; -> 0xe0b2b98
0e0b2b88: tbb       [pc, r0]

; loc_0e0b2b94
0e0b2b94: movs      r0, #0x20
0e0b2b96: bx        lr

; loc_0e0b2b98
0e0b2b98: movs      r0, #0
0e0b2b9a: bx        lr

; loc_0e0b2b9c
0e0b2b9c: movs      r0, #8
0e0b2b9e: bx        lr

; loc_0e0b2ba0
0e0b2ba0: cmp       r0, #0x20
0e0b2ba2: beq       #0xe0b2bbc    ; -> 0xe0b2bbc
0e0b2ba4: cmp       r0, #0x40
0e0b2ba6: beq       #0xe0b2bc0    ; -> 0xe0b2bc0
0e0b2ba8: sub.w     r3, r0, #0x10
0e0b2bac: rsbs      r0, r3, #0
0e0b2bae: adcs      r0, r3
0e0b2bb0: lsls      r0, r0, #3
0e0b2bb2: bx        lr

; loc_0e0b2bb4
0e0b2bb4: movs      r0, #0x40
0e0b2bb6: bx        lr

; loc_0e0b2bb8
0e0b2bb8: movs      r0, #0x10
0e0b2bba: bx        lr

; loc_0e0b2bbc
0e0b2bbc: movs      r0, #4
0e0b2bbe: bx        lr

; loc_0e0b2bc0
0e0b2bc0: movs      r0, #2

; loc_0e0b2bc2
0e0b2bc2: bx        lr
```

## `0xe0b351c` — class_lookup

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b351c`–`0xe0b354c`（48 B）；search_limit=`0xe0b35a8`；指令 20 条 / 44 B
- 调用 0 条；返回点 2 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0b351c: ldr       r3, [pc, #0x28]
0e0b351e: ldr       r2, [r3]
0e0b3520: cmp       r0, r2
0e0b3522: beq       #0xe0b353c    ; -> 0xe0b353c
0e0b3524: ldr       r2, [r3, #0x5c]
0e0b3526: cmp       r0, r2
0e0b3528: beq       #0xe0b3540    ; -> 0xe0b3540
0e0b352a: ldr.w     r2, [r3, #0xb8]
0e0b352e: cmp       r0, r2
0e0b3530: bne       #0xe0b3544    ; -> 0xe0b3544
0e0b3532: movs      r2, #2

; loc_0e0b3534
0e0b3534: movs      r1, #0x5c
0e0b3536: mla       r0, r1, r2, r3
0e0b353a: bx        lr

; loc_0e0b353c
0e0b353c: movs      r2, #0
0e0b353e: b         #0xe0b3534    ; -> 0xe0b3534

; loc_0e0b3540
0e0b3540: movs      r2, #1
0e0b3542: b         #0xe0b3534    ; -> 0xe0b3534

; loc_0e0b3544
0e0b3544: movs      r0, #0
0e0b3546: bx        lr
```

## `0xe0b35a8` — sof_wrapper

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b35a8`–`0xe0b3604`（92 B）；search_limit=`0xe0b3604`；指令 31 条 / 74 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0b35a8: push      {r3, lr}
0e0b35aa: bl        #0xe0c2970    ; -> 0xe0c2970
0e0b35ae: bl        #0xe0c2938    ; -> 0xe0c2938
0e0b35b2: ldr       r1, [pc, #0x40]
0e0b35b4: lda       r3, [r1]
0e0b35b8: cmp       r3, #1
0e0b35ba: ldr       r2, [pc, #0x3c]
0e0b35bc: bne       #0xe0b35ee    ; -> 0xe0b35ee
0e0b35be: ldrh      r3, [r2]
0e0b35c0: adds      r3, #1
0e0b35c2: uxth      r3, r3
0e0b35c4: cmp.w     r3, #0x640
0e0b35c8: bhs       #0xe0b35ce    ; -> 0xe0b35ce

; loc_0e0b35ca
0e0b35ca: strh      r3, [r2]
0e0b35cc: b         #0xe0b35ec    ; -> 0xe0b35ec

; loc_0e0b35ce
0e0b35ce: movs      r0, #0
0e0b35d0: ldr       r3, [pc, #0x28]
0e0b35d2: strh      r0, [r2]
0e0b35d4: ldr       r2, [pc, #0x28]
0e0b35d6: strb      r0, [r3]
0e0b35d8: ldrh      r3, [r2, #0xe]
0e0b35da: adds      r3, #1
0e0b35dc: uxth      r3, r3
0e0b35de: strh      r3, [r2, #0xe]

; loc_0e0b35e0
0e0b35e0: ldaex     r3, [r1]
0e0b35e4: stlex     r2, r0, [r1]
0e0b35e8: cmp       r2, #0
0e0b35ea: bne       #0xe0b35e0    ; -> 0xe0b35e0

; loc_0e0b35ec
0e0b35ec: pop       {r3, pc}

; loc_0e0b35ee
0e0b35ee: movs      r3, #0
0e0b35f0: b         #0xe0b35ca    ; -> 0xe0b35ca
```

## `0xe0b3604` — ordinary_life_app

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b3604`–`0xe0b377c`（376 B）；search_limit=`0xe0b3794`；指令 141 条 / 332 B
- 调用 8 条；返回点 1 个；尾转移 0 条；跳转表 1 个
- 跳转表：
  - `0xe0b3610` tbb bound=5 cases=6 table=`0xe0b3614`–`0xe0b361a`

```asm
; ENTRY
0e0b3604: push      {r0, r1, r4, r5, r6, lr}
0e0b3606: ldr       r5, [pc, #0x150]
0e0b3608: ldrb      r4, [r1]
0e0b360a: ldrb      r3, [r5]
0e0b360c: cmp       r4, #5
0e0b360e: bhi       #0xe0b36a8    ; -> 0xe0b36a8
0e0b3610: tbb       [pc, r4]

; loc_0e0b361a
0e0b361a: cmp       r3, #2
0e0b361c: beq       #0xe0b36a8    ; -> 0xe0b36a8
0e0b361e: cmp       r3, #3
0e0b3620: bne.w     #0xe0b372e    ; -> 0xe0b372e
0e0b3624: movs      r4, #2
0e0b3626: b         #0xe0b3640    ; -> 0xe0b3640

; loc_0e0b3628
0e0b3628: ldr       r4, [pc, #0x130]
0e0b362a: ldrb      r2, [r4]
0e0b362c: cmp       r2, #0
0e0b362e: beq       #0xe0b370c    ; -> 0xe0b370c

; loc_0e0b3630
0e0b3630: cmp       r3, #1
0e0b3632: beq       #0xe0b36a8    ; -> 0xe0b36a8
0e0b3634: cmp       r3, #3
0e0b3636: beq       #0xe0b363e    ; -> 0xe0b363e

; loc_0e0b3638
0e0b3638: movs      r4, #1

; loc_0e0b363a
0e0b363a: strb      r4, [r5]
0e0b363c: b         #0xe0b36a8    ; -> 0xe0b36a8

; loc_0e0b363e
0e0b363e: movs      r4, #1

; loc_0e0b3640
0e0b3640: ldr       r3, [pc, #0x11c]
0e0b3642: ldrb.w    r2, [r3, #0x5a]
0e0b3646: cbnz      r2, #0xe0b3656    ; -> 0xe0b3656
0e0b3648: ldrb.w    r2, [r3, #0xb6]
0e0b364c: cbnz      r2, #0xe0b3656    ; -> 0xe0b3656
0e0b364e: ldrb.w    r3, [r3, #0x112]
0e0b3652: cmp       r3, #0
0e0b3654: beq       #0xe0b3726    ; -> 0xe0b3726

; loc_0e0b3656
0e0b3656: bl        #0xe0b26bc    ; -> ordinary_gate_clear
0e0b365a: mov.w     r3, #0x900
0e0b365e: ldr       r6, [pc, #0x104]
0e0b3660: strh.w    r3, [sp, #4]

; loc_0e0b3664
0e0b3664: movs      r2, #0
0e0b3666: movs      r3, #0
0e0b3668: mov       r0, r6
0e0b366a: add       r1, sp, #4
0e0b366c: bl        #0xe0bb370    ; -> followup_post_boundary
0e0b3670: cmp       r0, #0
0e0b3672: beq       #0xe0b363a    ; -> 0xe0b363a
0e0b3674: movs      r1, #0
0e0b3676: movs      r0, #0x3f
0e0b3678: bl        #0xe0bc250    ; -> 0xe0bc250
0e0b367c: b         #0xe0b3664    ; -> 0xe0b3664

; loc_0e0b367e
0e0b367e: ldr       r4, [pc, #0xdc]
0e0b3680: ldrb      r2, [r4]
0e0b3682: cbz       r2, #0xe0b3692    ; -> 0xe0b3692
0e0b3684: ldr       r3, [pc, #0xe0]
0e0b3686: ldr       r0, [r3]
0e0b3688: bl        #0xe0be974    ; -> stack_disable_boundary
0e0b368c: cbnz      r0, #0xe0b36a8    ; -> 0xe0b36a8
0e0b368e: ldrb      r3, [r5]
0e0b3690: strb      r0, [r4]

; loc_0e0b3692
0e0b3692: cbz       r3, #0xe0b36a8    ; -> 0xe0b36a8
0e0b3694: cmp       r3, #3
0e0b3696: bne       #0xe0b3704    ; -> 0xe0b3704
0e0b3698: movs      r4, #0
0e0b369a: b         #0xe0b3640    ; -> 0xe0b3640

; loc_0e0b369c
0e0b369c: cmp       r3, #3
0e0b369e: bne       #0xe0b36a8    ; -> 0xe0b36a8
0e0b36a0: ldr       r3, [pc, #0xc8]
0e0b36a2: ldrb      r4, [r3]
0e0b36a4: cmp       r4, #3
0e0b36a6: bne       #0xe0b3640    ; -> 0xe0b3640

; loc_0e0b36a8
0e0b36a8: add       sp, #8
0e0b36aa: pop       {r4, r5, r6, pc}

; loc_0e0b36ac
0e0b36ac: ldr       r2, [pc, #0xbc]
0e0b36ae: cmp       r3, #3
0e0b36b0: strb      r3, [r2]
0e0b36b2: beq       #0xe0b36a8    ; -> 0xe0b36a8
0e0b36b4: ldr       r3, [pc, #0xa8]
0e0b36b6: ldrb.w    r2, [r3, #0x5a]
0e0b36ba: cbnz      r2, #0xe0b36ca    ; -> 0xe0b36ca
0e0b36bc: ldrb.w    r2, [r3, #0xb6]
0e0b36c0: cbnz      r2, #0xe0b36ca    ; -> 0xe0b36ca
0e0b36c2: ldrb.w    r3, [r3, #0x112]
0e0b36c6: cmp       r3, #0
0e0b36c8: beq       #0xe0b363a    ; -> 0xe0b363a

; loc_0e0b36ca
0e0b36ca: bl        #0xe0b267c    ; -> ordinary_gate_set
0e0b36ce: mov.w     r3, #0x800
0e0b36d2: ldr       r6, [pc, #0x90]
0e0b36d4: strh.w    r3, [sp, #4]

; loc_0e0b36d8
0e0b36d8: movs      r2, #0
0e0b36da: movs      r3, #0
0e0b36dc: mov       r0, r6
0e0b36de: add       r1, sp, #4
0e0b36e0: bl        #0xe0bb370    ; -> followup_post_boundary
0e0b36e4: cmp       r0, #0
0e0b36e6: beq       #0xe0b363a    ; -> 0xe0b363a
0e0b36e8: movs      r1, #0
0e0b36ea: movs      r0, #0x3f
0e0b36ec: bl        #0xe0bc250    ; -> 0xe0bc250
0e0b36f0: b         #0xe0b36d8    ; -> 0xe0b36d8

; loc_0e0b36f2
0e0b36f2: subs      r4, r3, #0
0e0b36f4: it        ne
0e0b36f6: movs      r4, #1
0e0b36f8: cmp       r3, r4
0e0b36fa: beq       #0xe0b36a8    ; -> 0xe0b36a8
0e0b36fc: cmp       r3, #3
0e0b36fe: beq       #0xe0b3640    ; -> 0xe0b3640
0e0b3700: cmp       r3, #0
0e0b3702: bne       #0xe0b3638    ; -> 0xe0b3638

; loc_0e0b3704
0e0b3704: movs      r4, #0
0e0b3706: ldr       r3, [pc, #0x68]
0e0b3708: strb      r4, [r3]
0e0b370a: b         #0xe0b363a    ; -> 0xe0b363a

; loc_0e0b370c
0e0b370c: ldr       r3, [pc, #0x58]
0e0b370e: ldr       r0, [r3]
0e0b3710: bl        #0xe0be918    ; -> stack_enable_boundary
0e0b3714: cmn.w     r0, #0x74
0e0b3718: beq       #0xe0b3722    ; -> 0xe0b3722
0e0b371a: cmp       r0, #0
0e0b371c: bne       #0xe0b36a8    ; -> 0xe0b36a8
0e0b371e: movs      r3, #1
0e0b3720: strb      r3, [r4]

; loc_0e0b3722
0e0b3722: ldrb      r3, [r5]
0e0b3724: b         #0xe0b3630    ; -> 0xe0b3630

; loc_0e0b3726
0e0b3726: cmp       r4, #0
0e0b3728: beq       #0xe0b3704    ; -> 0xe0b3704
0e0b372a: cmp       r4, #2
0e0b372c: bne       #0xe0b363a    ; -> 0xe0b363a

; loc_0e0b372e
0e0b372e: movs      r2, #1
0e0b3730: ldr       r3, [pc, #0x3c]
0e0b3732: strb      r2, [r3]
0e0b3734: movs      r2, #0
0e0b3736: ldr       r3, [pc, #0x3c]

; loc_0e0b3738
0e0b3738: ldaex     r1, [r3]
0e0b373c: stlex     r0, r2, [r3]
0e0b3740: cmp       r0, #0
0e0b3742: bne       #0xe0b3738    ; -> 0xe0b3738
0e0b3744: ldr       r3, [pc, #0x30]

; loc_0e0b3746
0e0b3746: ldaex     r1, [r3]
0e0b374a: stlex     r0, r2, [r3]
0e0b374e: cmp       r0, #0
0e0b3750: bne       #0xe0b3746    ; -> 0xe0b3746
0e0b3752: movs      r4, #2
0e0b3754: b         #0xe0b363a    ; -> 0xe0b363a
```

## `0xe0b3794` — class_init_register

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b3794`–`0xe0b390c`（376 B）；search_limit=`0xe0b5e40`；指令 126 条 / 294 B
- 调用 16 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0b3794: push      {r0, r1, r2, r4, r5, r6, r7, lr}
0e0b3796: mov.w     r6, #-1
0e0b379a: ldr       r4, [pc, #0x120]
0e0b379c: movs      r2, #0x5b
0e0b379e: ldr       r3, [pc, #0x120]
0e0b37a0: ldr       r1, [pc, #0x120]
0e0b37a2: ldr       r0, [r4]
0e0b37a4: str       r6, [r4, #4]
0e0b37a6: movs      r5, #0
0e0b37a8: bl        #0xe0bf8dc    ; -> register_dispatch
0e0b37ac: mov       r7, r4

; loc_0e0b37ae
0e0b37ae: cmp       r0, #0
0e0b37b0: bne.w     #0xe0b38b6    ; -> 0xe0b38b6
0e0b37b4: adds      r5, #1
0e0b37b6: cmp       r5, #3
0e0b37b8: add.w     r4, r4, #0x5c
0e0b37bc: beq       #0xe0b3810    ; -> 0xe0b3810
0e0b37be: cmp       r5, #1
0e0b37c0: str       r6, [r4, #4]
0e0b37c2: bne       #0xe0b37d2    ; -> 0xe0b37d2
0e0b37c4: movs      r2, #0xa3
0e0b37c6: ldr       r3, [pc, #0x100]
0e0b37c8: ldr       r1, [pc, #0x100]
0e0b37ca: ldr       r0, [r7, #0x5c]

; loc_0e0b37cc
0e0b37cc: bl        #0xe0bf8dc    ; -> register_dispatch
0e0b37d0: b         #0xe0b37ae    ; -> 0xe0b37ae

; loc_0e0b37d2
0e0b37d2: movs      r2, #0x14
0e0b37d4: ldr       r3, [pc, #0xf8]
0e0b37d6: ldr       r1, [pc, #0xfc]
0e0b37d8: ldr.w     r0, [r7, #0xb8]
0e0b37dc: b         #0xe0b37cc    ; -> 0xe0b37cc

; loc_0e0b37de
0e0b37de: movs      r3, #1
0e0b37e0: ldr       r1, [r5, #4]
0e0b37e2: mov       r2, r3
0e0b37e4: mov       r0, r7
0e0b37e6: ldr       r1, [r1]
0e0b37e8: bl        #0xe0bf244    ; -> 0xe0bf244
0e0b37ec: cmp       r0, #0
0e0b37ee: bne       #0xe0b38b2    ; -> 0xe0b38b2
0e0b37f0: adds      r5, #0x18
0e0b37f2: b         #0xe0b3872    ; -> 0xe0b3872

; loc_0e0b37f4
0e0b37f4: ldr       r1, [r5, #4]
0e0b37f6: movs      r3, #1
0e0b37f8: movs      r2, #0
0e0b37fa: mov       r0, r7
0e0b37fc: ldr       r1, [r1]
0e0b37fe: bl        #0xe0bf244    ; -> 0xe0bf244
0e0b3802: cmp       r0, #0
0e0b3804: bne       #0xe0b38b2    ; -> 0xe0b38b2
0e0b3806: adds      r5, #0x18
0e0b3808: b         #0xe0b3896    ; -> 0xe0b3896

; loc_0e0b380a
0e0b380a: ldr       r3, [pc, #0xcc]
0e0b380c: str       r4, [r3]
0e0b380e: b         #0xe0b38b6    ; -> 0xe0b38b6

; loc_0e0b3810
0e0b3810: ldr       r0, [pc, #0xc8]
0e0b3812: bl        #0xe0be9b0    ; -> 0xe0be9b0
0e0b3816: ldr       r4, [pc, #0xc4]
0e0b3818: cmp       r0, #0
0e0b381a: beq       #0xe0b38b2    ; -> 0xe0b38b2
0e0b381c: mov       r0, r4
0e0b381e: ldr       r1, [pc, #0xc0]
0e0b3820: bl        #0xe0bf61c    ; -> ordinary_life_registration
0e0b3824: cmp       r0, #0
0e0b3826: bne       #0xe0b38b2    ; -> 0xe0b38b2
0e0b3828: mov       r0, r4
0e0b382a: ldr       r1, [pc, #0xb8]
0e0b382c: bl        #0xe0bea70    ; -> 0xe0bea70
0e0b3830: cmp       r0, #0
0e0b3832: bne       #0xe0b38b2    ; -> 0xe0b38b2
0e0b3834: mov       r0, r4
0e0b3836: ldr       r1, [pc, #0xb0]
0e0b3838: bl        #0xe0bea70    ; -> 0xe0bea70
0e0b383c: cmp       r0, #0
0e0b383e: bne       #0xe0b38b2    ; -> 0xe0b38b2
0e0b3840: mov       r0, r4
0e0b3842: ldr       r1, [pc, #0xa8]
0e0b3844: bl        #0xe0bea70    ; -> 0xe0bea70
0e0b3848: cmp       r0, #0
0e0b384a: bne       #0xe0b38b2    ; -> 0xe0b38b2
0e0b384c: mov       r0, r4
0e0b384e: ldr       r1, [pc, #0xa0]
0e0b3850: bl        #0xe0bea70    ; -> 0xe0bea70
0e0b3854: cbnz      r0, #0xe0b38b2    ; -> 0xe0b38b2
0e0b3856: mov       r0, r4
0e0b3858: bl        #0xe0be7fa    ; -> 0xe0be7fa
0e0b385c: cmp       r0, #1
0e0b385e: mov       r1, r0
0e0b3860: bne       #0xe0b3884    ; -> 0xe0b3884
0e0b3862: mov       r0, r4
0e0b3864: ldr       r2, [pc, #0x8c]
0e0b3866: bl        #0xe0bf032    ; -> 0xe0bf032
0e0b386a: cbnz      r0, #0xe0b38b2    ; -> 0xe0b38b2
0e0b386c: ldr       r5, [pc, #0x88]
0e0b386e: ldr       r6, [pc, #0x8c]
0e0b3870: ldr       r7, [pc, #0x68]

; loc_0e0b3872
0e0b3872: cmp       r5, r6
0e0b3874: blo       #0xe0b37de    ; -> 0xe0b37de
0e0b3876: movs      r3, #0
0e0b3878: movs      r1, #1
0e0b387a: mov       r2, r3
0e0b387c: ldr       r0, [pc, #0x5c]
0e0b387e: str       r3, [sp]
0e0b3880: bl        #0xe0be808    ; -> 0xe0be808

; loc_0e0b3884
0e0b3884: movs      r1, #0
0e0b3886: ldr       r2, [pc, #0x78]
0e0b3888: ldr       r0, [pc, #0x50]
0e0b388a: bl        #0xe0bf032    ; -> 0xe0bf032
0e0b388e: cbnz      r0, #0xe0b38b2    ; -> 0xe0b38b2
0e0b3890: ldr       r5, [pc, #0x70]
0e0b3892: ldr       r6, [pc, #0x74]
0e0b3894: ldr       r7, [pc, #0x44]

; loc_0e0b3896
0e0b3896: cmp       r5, r6
0e0b3898: blo       #0xe0b37f4    ; -> 0xe0b37f4
0e0b389a: movs      r3, #0
0e0b389c: ldr       r0, [pc, #0x3c]
0e0b389e: mov       r2, r3
0e0b38a0: mov       r1, r3
0e0b38a2: str       r3, [sp]
0e0b38a4: bl        #0xe0be808    ; -> 0xe0be808
0e0b38a8: ldr       r0, [pc, #0x30]
0e0b38aa: bl        #0xe0be8ba    ; -> 0xe0be8ba
0e0b38ae: cmp       r0, #0
0e0b38b0: beq       #0xe0b380a    ; -> 0xe0b380a

; loc_0e0b38b2
0e0b38b2: mvn       r0, #5

; loc_0e0b38b6
0e0b38b6: add       sp, #0xc
0e0b38b8: pop       {r4, r5, r6, r7, pc}
```

## `0xe0b5e40` — descriptor_reject_free

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b5e40`–`0xe0b5e78`（56 B）；search_limit=`0xe0b6efc`；指令 23 条 / 50 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0b5e40: push      {r4, r5, r6, lr}
0e0b5e42: movs      r5, #0x24
0e0b5e44: ldr       r4, [pc, #0x2c]

; loc_0e0b5e46
0e0b5e46: cbnz      r0, #0xe0b5e4a    ; -> 0xe0b5e4a

; loc_0e0b5e48
0e0b5e48: pop       {r4, r5, r6, pc}

; loc_0e0b5e4a
0e0b5e4a: ldrb      r3, [r0, #8]
0e0b5e4c: ldr       r6, [r0, #4]
0e0b5e4e: subs      r3, #1
0e0b5e50: uxtb      r3, r3
0e0b5e52: strb      r3, [r0, #8]
0e0b5e54: cmp       r3, #0
0e0b5e56: bne       #0xe0b5e48    ; -> 0xe0b5e48
0e0b5e58: str       r3, [r0, #0xc]
0e0b5e5a: str       r3, [r0, #4]
0e0b5e5c: ldrb      r3, [r0, #0xa]
0e0b5e5e: mla       r3, r5, r3, r4
0e0b5e62: ldr       r3, [r3, #0x18]
0e0b5e64: cbz       r3, #0xe0b5e6c    ; -> 0xe0b5e6c
0e0b5e66: blx       r3

; loc_0e0b5e68
0e0b5e68: mov       r0, r6
0e0b5e6a: b         #0xe0b5e46    ; -> 0xe0b5e46

; loc_0e0b5e6c
0e0b5e6c: bl        #0xe0b5cb4    ; -> 0xe0b5cb4
0e0b5e70: b         #0xe0b5e68    ; -> 0xe0b5e68
```

## `0xe0b6efc` — ordinary_life_consumer

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b6efc`–`0xe0b6f8c`（144 B）；search_limit=`0xe0b6f8c`；指令 49 条 / 136 B
- 调用 1 条；返回点 1 个；尾转移 2 条；跳转表 0 个

```asm
; ENTRY
0e0b6efc: push      {r4, r5, r6, lr}
0e0b6efe: mov       r6, r0
0e0b6f00: mrs       r1, basepri
0e0b6f04: movs      r2, #0x60
0e0b6f06: msr       basepri_max, r2
0e0b6f0a: isb       sy
0e0b6f0e: ldr       r4, [pc, #0x74]
0e0b6f10: ldr       r3, [r4]
0e0b6f12: msr       basepri, r1
0e0b6f16: isb       sy
0e0b6f1a: ldr       r3, [r3, #4]
0e0b6f1c: ldrb.w    r3, [r3, #0x70]
0e0b6f20: lsls      r3, r3, #0x1f
0e0b6f22: bmi       #0xe0b6f30    ; -> 0xe0b6f30
0e0b6f24: pop.w     {r4, r5, r6, lr}
0e0b6f28: movs      r2, #0x20
0e0b6f2a: movs      r3, #0
0e0b6f2c: b.w       #0xe0bbb54    ; -> 0xe0bbb54

; loc_0e0b6f30
0e0b6f30: mrs       r3, basepri
0e0b6f34: msr       basepri_max, r2
0e0b6f38: isb       sy
0e0b6f3c: ldr       r5, [r4]
0e0b6f3e: cbnz      r5, #0xe0b6f5a    ; -> 0xe0b6f5a
0e0b6f40: msr       basepri, r3
0e0b6f44: isb       sy

; loc_0e0b6f48
0e0b6f48: ldr       r3, [r4]
0e0b6f4a: cbz       r3, #0xe0b6f82    ; -> 0xe0b6f82
0e0b6f4c: mov       r0, r6
0e0b6f4e: pop.w     {r4, r5, r6, lr}
0e0b6f52: movs      r2, #0
0e0b6f54: movs      r3, #0
0e0b6f56: b.w       #0xe0bbaec    ; -> 0xe0bbaec

; loc_0e0b6f5a
0e0b6f5a: ldr       r1, [r4, #4]
0e0b6f5c: ldr       r2, [r5]
0e0b6f5e: cmp       r5, r1
0e0b6f60: it        eq
0e0b6f62: str       r2, [r4, #4]
0e0b6f64: str       r2, [r4]
0e0b6f66: msr       basepri, r3
0e0b6f6a: isb       sy
0e0b6f6e: ldr       r0, [r5, #4]
0e0b6f70: add.w     r1, r5, #8
0e0b6f74: ldr       r3, [r0, #0x1c]
0e0b6f76: blx       r3
0e0b6f78: mov       r1, r5
0e0b6f7a: ldr       r0, [pc, #0xc]
0e0b6f7c: bl        #0xe0c1f84    ; -> 0xe0c1f84
0e0b6f80: b         #0xe0b6f48    ; -> 0xe0b6f48

; loc_0e0b6f82
0e0b6f82: pop       {r4, r5, r6, pc}
```

## `0xe0b6f8c` — ordinary_life_queue

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0b6f8c`–`0xe0b6ffc`（112 B）；search_limit=`0xe0bb370`；指令 38 条 / 98 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0b6f8c: push      {r4, r5, lr}
0e0b6f8e: sub       sp, #0x14
0e0b6f90: mov       r4, sp
0e0b6f92: mov       r5, r0
0e0b6f94: stm.w     r4, {r1, r2}
0e0b6f98: movs      r3, #0
0e0b6f9a: movs      r2, #0
0e0b6f9c: ldr       r0, [pc, #0x50]
0e0b6f9e: add       r1, sp, #0xc
0e0b6fa0: bl        #0xe0bb314    ; -> 0xe0bb314
0e0b6fa4: mov       r2, r0
0e0b6fa6: cbnz      r0, #0xe0b6fe4    ; -> 0xe0b6fe4
0e0b6fa8: ldm.w     r4, {r0, r1}
0e0b6fac: ldr       r3, [sp, #0xc]
0e0b6fae: str       r5, [r3, #4]
0e0b6fb0: adds      r3, #8
0e0b6fb2: stm.w     r3, {r0, r1}
0e0b6fb6: mrs       r0, basepri
0e0b6fba: movs      r3, #0x60
0e0b6fbc: msr       basepri_max, r3
0e0b6fc0: isb       sy
0e0b6fc4: ldr       r3, [sp, #0xc]
0e0b6fc6: str       r2, [r3]
0e0b6fc8: ldr       r2, [pc, #0x28]
0e0b6fca: ldr       r1, [r2, #4]
0e0b6fcc: cbnz      r1, #0xe0b6fe8    ; -> 0xe0b6fe8
0e0b6fce: strd      r3, r3, [r2]

; loc_0e0b6fd2
0e0b6fd2: msr       basepri, r0
0e0b6fd6: isb       sy
0e0b6fda: movs      r2, #0
0e0b6fdc: movs      r3, #0
0e0b6fde: ldr       r0, [pc, #0x18]
0e0b6fe0: bl        #0xe0bbaec    ; -> 0xe0bbaec

; loc_0e0b6fe4
0e0b6fe4: add       sp, #0x14
0e0b6fe6: pop       {r4, r5, pc}

; loc_0e0b6fe8
0e0b6fe8: str       r3, [r1]
0e0b6fea: str       r3, [r2, #4]
0e0b6fec: b         #0xe0b6fd2    ; -> 0xe0b6fd2
```

## `0xe0bb370` — followup_post_boundary

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bb370`–`0xe0bb424`（180 B）；search_limit=`0xe0bb67c`；指令 67 条 / 174 B
- 调用 7 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bb370: push.w    {r0, r1, r4, r5, r6, r7, r8, lr}
0e0bb374: mov       r4, r0
0e0bb376: mov       r6, r1
0e0bb378: add.w     r8, r0, #8
0e0bb37c: mrs       r7, basepri
0e0bb380: movs      r1, #0x60
0e0bb382: msr       basepri_max, r1
0e0bb386: isb       sy
0e0bb38a: ldr       r0, [r0, #0x20]
0e0bb38c: ldr       r1, [r4, #0xc]
0e0bb38e: cmp       r0, r1
0e0bb390: bhs       #0xe0bb3fc    ; -> 0xe0bb3fc
0e0bb392: ldr       r5, [r4]
0e0bb394: cmp       r4, r5
0e0bb396: beq       #0xe0bb3ce    ; -> 0xe0bb3ce
0e0bb398: cbz       r5, #0xe0bb3ce    ; -> 0xe0bb3ce
0e0bb39a: mov       r0, r5
0e0bb39c: bl        #0xe0c200a    ; -> 0xe0c200a
0e0bb3a0: add.w     r0, r5, #0x18
0e0bb3a4: bl        #0xe0c25a8    ; -> 0xe0c25a8
0e0bb3a8: ldr       r2, [r4, #8]
0e0bb3aa: movs      r4, #0
0e0bb3ac: mov       r1, r6
0e0bb3ae: ldr       r0, [r5, #0x10]
0e0bb3b0: bl        #0xe0c27fa    ; -> 0xe0c27fa
0e0bb3b4: mov       r0, r5
0e0bb3b6: str.w     r4, [r5, #0x88]
0e0bb3ba: bl        #0xe0c23e6    ; -> 0xe0c23e6
0e0bb3be: mov       r0, r8
0e0bb3c0: mov       r1, r7
0e0bb3c2: bl        #0xe0bc028    ; -> 0xe0bc028
0e0bb3c6: mov       r0, r4

; loc_0e0bb3c8
0e0bb3c8: add       sp, #8
0e0bb3ca: pop.w     {r4, r5, r6, r7, r8, pc}

; loc_0e0bb3ce
0e0bb3ce: ldr       r2, [r4, #8]
0e0bb3d0: mov       r1, r6
0e0bb3d2: ldr       r0, [r4, #0x1c]
0e0bb3d4: bl        #0xe0c27fa    ; -> 0xe0c27fa
0e0bb3d8: movs      r0, #0
0e0bb3da: ldr       r3, [r4, #0x1c]
0e0bb3dc: ldr       r2, [r4, #8]
0e0bb3de: add       r3, r2
0e0bb3e0: ldr       r2, [r4, #0x14]
0e0bb3e2: str       r3, [r4, #0x1c]
0e0bb3e4: cmp       r3, r2
0e0bb3e6: itt       eq
0e0bb3e8: ldr       r3, [r4, #0x10]
0e0bb3ea: str       r3, [r4, #0x1c]
0e0bb3ec: ldr       r3, [r4, #0x20]
0e0bb3ee: adds      r3, #1
0e0bb3f0: str       r3, [r4, #0x20]

; loc_0e0bb3f2
0e0bb3f2: msr       basepri, r7
0e0bb3f6: isb       sy
0e0bb3fa: b         #0xe0bb3c8    ; -> 0xe0bb3c8

; loc_0e0bb3fc
0e0bb3fc: orrs.w    r1, r2, r3
0e0bb400: beq       #0xe0bb418    ; -> 0xe0bb418
0e0bb402: ldr       r1, [pc, #0x1c]
0e0bb404: mov       r0, r8
0e0bb406: ldr       r1, [r1, #8]
0e0bb408: str       r6, [r1, #0x10]
0e0bb40a: strd      r2, r3, [sp]
0e0bb40e: mov       r1, r7
0e0bb410: mov       r2, r4
0e0bb412: bl        #0xe0bbf00    ; -> generic scheduler wait boundary
0e0bb416: b         #0xe0bb3c8    ; -> 0xe0bb3c8

; loc_0e0bb418
0e0bb418: mvn       r0, #0x22
0e0bb41c: b         #0xe0bb3f2    ; -> 0xe0bb3f2
```

## `0xe0bb67c` — generic FIFO get

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bb67c`–`0xe0bb6e0`（100 B）；search_limit=`0xe0bbaf8`；指令 37 条 / 96 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`fifo_get`、`generic FIFO get`

```asm
; ENTRY
0e0bb67c: push      {r0, r1, r2, r4, r5, lr}
0e0bb67e: mov       r1, r2
0e0bb680: mrs       r5, basepri
0e0bb684: movs      r2, #0x60
0e0bb686: msr       basepri_max, r2
0e0bb68a: isb       sy
0e0bb68e: ldr       r4, [r0]
0e0bb690: cbz       r4, #0xe0bb6ba    ; -> 0xe0bb6ba
0e0bb692: ldr       r3, [r4]
0e0bb694: ldr       r2, [r0, #4]
0e0bb696: bic       r3, r3, #3
0e0bb69a: cmp       r4, r2
0e0bb69c: str       r3, [r0]
0e0bb69e: it        eq
0e0bb6a0: str       r3, [r0, #4]
0e0bb6a2: movs      r1, #1
0e0bb6a4: mov       r0, r4
0e0bb6a6: bl        #0xe0c212c    ; -> generic unwrap returned source
0e0bb6aa: mov       r4, r0

; loc_0e0bb6ac
0e0bb6ac: msr       basepri, r5
0e0bb6b0: isb       sy

; loc_0e0bb6b4
0e0bb6b4: mov       r0, r4
0e0bb6b6: add       sp, #0xc
0e0bb6b8: pop       {r4, r5, pc}

; loc_0e0bb6ba
0e0bb6ba: orrs.w    r2, r1, r3
0e0bb6be: beq       #0xe0bb6ac    ; -> 0xe0bb6ac
0e0bb6c0: add.w     r2, r0, #8
0e0bb6c4: strd      r1, r3, [sp]
0e0bb6c8: mov       r0, r2
0e0bb6ca: mov       r1, r5
0e0bb6cc: bl        #0xe0bbf00    ; -> generic scheduler wait boundary
0e0bb6d0: cmp       r0, #0
0e0bb6d2: bne       #0xe0bb6b4    ; -> 0xe0bb6b4
0e0bb6d4: ldr       r3, [pc, #4]
0e0bb6d6: ldr       r3, [r3, #8]
0e0bb6d8: ldr       r4, [r3, #0x10]
0e0bb6da: b         #0xe0bb6b4    ; -> 0xe0bb6b4
```

## `0xe0bbaf8` — generic post boundary

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bbaf8`–`0xe0bbb54`（92 B）；search_limit=`0xe0bbf00`；指令 32 条 / 86 B
- 调用 3 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bbaf8: push      {r0, r1, r2, r4, r5, r6, r7, lr}
0e0bbafa: mov       r4, r1
0e0bbafc: mov       r6, r2
0e0bbafe: mov       r5, r3
0e0bbb00: str       r0, [sp, #4]
0e0bbb02: mrs       r7, basepri
0e0bbb06: movs      r3, #0x60
0e0bbb08: msr       basepri_max, r3
0e0bbb0c: isb       sy
0e0bbb10: mov       r0, r1
0e0bbb12: bl        #0xe0c21b4    ; -> 0xe0c21b4
0e0bbb16: orrs.w    r3, r5, r6
0e0bbb1a: bne       #0xe0bbb30    ; -> 0xe0bbb30
0e0bbb1c: mov       r0, r4
0e0bbb1e: add       r1, sp, #4
0e0bbb20: bl        #0xe0bb954    ; -> 0xe0bb954

; loc_0e0bbb24
0e0bbb24: msr       basepri, r7
0e0bbb28: isb       sy
0e0bbb2c: add       sp, #0xc
0e0bbb2e: pop       {r4, r5, r6, r7, pc}

; loc_0e0bbb30
0e0bbb30: ldr       r3, [r4, #0xc]
0e0bbb32: mov       r2, r6
0e0bbb34: orr       r3, r3, #8
0e0bbb38: str       r3, [r4, #0xc]
0e0bbb3a: ldr       r3, [sp, #4]
0e0bbb3c: ldr       r1, [pc, #0x10]
0e0bbb3e: str       r3, [r4, #0x28]
0e0bbb40: add.w     r0, r4, #0x10
0e0bbb44: mov       r3, r5
0e0bbb46: bl        #0xe0bc600    ; -> 0xe0bc600
0e0bbb4a: movs      r0, #1
0e0bbb4c: b         #0xe0bbb24    ; -> 0xe0bbb24
```

## `0xe0bbf00` — generic scheduler wait boundary

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bbf00`–`0xe0bbf44`（68 B）；search_limit=`0xe0bcf52`；指令 22 条 / 60 B
- 调用 2 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e0bbf00: push      {r3, r4, r5, r6, r7, lr}
0e0bbf02: ldrd      r6, r7, [sp, #0x18]
0e0bbf06: ldr       r3, [pc, #0x34]
0e0bbf08: mov       r4, r1
0e0bbf0a: ldr       r0, [r3, #8]
0e0bbf0c: mov       r1, r2
0e0bbf0e: ldr       r2, [pc, #0x30]
0e0bbf10: str       r0, [r2]
0e0bbf12: mrs       r2, basepri
0e0bbf16: movs      r2, #0x60
0e0bbf18: msr       basepri_max, r2
0e0bbf1c: isb       sy
0e0bbf20: ldr       r5, [r3, #8]
0e0bbf22: mov       r0, r5
0e0bbf24: bl        #0xe0c2396    ; -> 0xe0c2396
0e0bbf28: mov       r0, r5
0e0bbf2a: mov       r2, r6
0e0bbf2c: mov       r3, r7
0e0bbf2e: bl        #0xe0bbd64    ; -> 0xe0bbd64
0e0bbf32: mov       r0, r4
0e0bbf34: pop.w     {r3, r4, r5, r6, r7, lr}
0e0bbf38: b.w       #0xe0bbc58    ; -> 0xe0bbc58
```

## `0xe0bcf52` — clear_busy

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bcf52`–`0xe0bcf62`（16 B）；search_limit=`0xe0bcf8a`；指令 6 条 / 16 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bcf52: movs      r3, #0

; loc_0e0bcf54
0e0bcf54: ldaex     r2, [r0]
0e0bcf58: stlex     r1, r3, [r0]
0e0bcf5c: cmp       r1, #0
0e0bcf5e: bne       #0xe0bcf54    ; -> 0xe0bcf54
0e0bcf60: bx        lr
```

## `0xe0bcf8a` — reset_six_rings

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bcf8a`–`0xe0bcf9c`（18 B）；search_limit=`0xe0bcf9c`；指令 8 条 / 18 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bcf8a: push      {r4, lr}
0e0bcf8c: movs      r4, #0

; loc_0e0bcf8e
0e0bcf8e: uxtb      r0, r4
0e0bcf90: adds      r4, #1
0e0bcf92: bl        #0xe0b2b28    ; -> ring_init
0e0bcf96: cmp       r4, #6
0e0bcf98: bne       #0xe0bcf8e    ; -> 0xe0bcf8e
0e0bcf9a: pop       {r4, pc}
```

## `0xe0bcf9c` — assign_busy

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bcf9c`–`0xe0bcfaa`（14 B）；search_limit=`0xe0bcfe6`；指令 5 条 / 14 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bcf9c: ldaex     r3, [r0]
0e0bcfa0: stlex     r2, r1, [r0]
0e0bcfa4: cmp       r2, #0
0e0bcfa6: bne       #0xe0bcf9c    ; -> assign_busy
0e0bcfa8: bx        lr
```

## `0xe0bcfe6` — readiness

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bcfe6`–`0xe0bd004`（30 B）；search_limit=`0xe0bd040`；指令 11 条 / 30 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bcfe6: push      {r4, lr}
0e0bcfe8: mov       r4, r1
0e0bcfea: bl        #0xe0b351c    ; -> class_lookup
0e0bcfee: ldrb.w    r3, [r0, #0x5a]
0e0bcff2: cmp       r3, r4
0e0bcff4: beq       #0xe0bd002    ; -> 0xe0bd002
0e0bcff6: strb.w    r4, [r0, #0x5a]
0e0bcffa: cbz       r4, #0xe0bd002    ; -> 0xe0bd002
0e0bcffc: movs      r3, #1
0e0bcffe: strb.w    r3, [r0, #0x58]

; loc_0e0bd002
0e0bd002: pop       {r4, pc}
```

## `0xe0bd040` — app_complete_veneer

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bd040`–`0xe0bd044`（4 B）；search_limit=`0xe0bdaf0`；指令 1 条 / 4 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e0bd040: b.w       #0xe0c2940    ; -> 0xe0c2940
```

## `0xe0bdaf0` — mixed_dispatch_boundary

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bdaf0`–`0xe0bdb22`（50 B）；search_limit=`0xe0be668`；指令 22 条 / 50 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bdaf0: push      {r4, r5}
0e0bdaf2: mov       r3, r2
0e0bdaf4: mov       r4, r0
0e0bdaf6: cbz       r0, #0xe0bdb0e    ; -> 0xe0bdb0e
0e0bdaf8: ldr       r0, [r0]
0e0bdafa: cbz       r0, #0xe0bdb16    ; -> 0xe0bdb16
0e0bdafc: ldr       r2, [r0, #8]
0e0bdafe: cbz       r2, #0xe0bdb1c    ; -> 0xe0bdb1c
0e0bdb00: ldr       r5, [r2, #8]
0e0bdb02: cbz       r5, #0xe0bdb1c    ; -> 0xe0bdb1c
0e0bdb04: mov       r2, r1
0e0bdb06: mov       ip, r5
0e0bdb08: ldr       r1, [r4, #4]
0e0bdb0a: pop       {r4, r5}
0e0bdb0c: bx        ip

; loc_0e0bdb0e
0e0bdb0e: mvn       r0, #0x15

; loc_0e0bdb12
0e0bdb12: pop       {r4, r5}
0e0bdb14: bx        lr

; loc_0e0bdb16
0e0bdb16: mvn       r0, #1
0e0bdb1a: b         #0xe0bdb12    ; -> 0xe0bdb12

; loc_0e0bdb1c
0e0bdb1c: mvn       r0, #4
0e0bdb20: b         #0xe0bdb12    ; -> 0xe0bdb12
```

## `0xe0be668` — descriptor_allocate

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe0be668`–`0xe0be68e`（38 B）；search_limit=`0xe0be918`；指令 16 条 / 38 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0be668: push      {r4, r5, r6, lr}
0e0be66a: mov       r5, r1
0e0be66c: mov       r6, r2
0e0be66e: ldrd      r2, r3, [sp, #0x10]
0e0be672: movs      r1, #0
0e0be674: bl        #0xe0b5d44    ; -> 0xe0b5d44
0e0be678: mov       r4, r0
0e0be67a: cbz       r0, #0xe0be68a    ; -> 0xe0be68a
0e0be67c: mov       r2, r6
0e0be67e: mov       r1, r5
0e0be680: adds      r0, #0xc
0e0be682: bl        #0xe0be6f0    ; -> 0xe0be6f0
0e0be686: movs      r3, #1
0e0be688: strb      r3, [r4, #9]

; loc_0e0be68a
0e0be68a: mov       r0, r4
0e0be68c: pop       {r4, r5, r6, pc}
```

## `0xe0be918` — stack_enable_boundary

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe0be918`–`0xe0be974`（92 B）；search_limit=`0xe0be974`；指令 33 条 / 92 B
- 调用 7 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0be918: push      {r3, r4, r5, lr}
0e0be91a: mov       r5, r0
0e0be91c: bl        #0xe0bc0b0    ; -> 0xe0bc0b0
0e0be920: mov       r0, r5
0e0be922: bl        #0xe0be7de    ; -> 0xe0be7de
0e0be926: ldrb.w    r3, [r5, #0x70]
0e0be92a: lsls      r2, r3, #0x1f
0e0be92c: bpl       #0xe0be968    ; -> 0xe0be968
0e0be92e: lsls      r3, r3, #0x1e
0e0be930: bmi       #0xe0be96e    ; -> 0xe0be96e
0e0be932: ldr       r0, [r5, #0x18]
0e0be934: bl        #0xe0bfe48    ; -> 0xe0bfe48
0e0be938: mov       r4, r0
0e0be93a: cbnz      r0, #0xe0be94c    ; -> 0xe0be94c
0e0be93c: mov       r0, r5
0e0be93e: bl        #0xe0bec32    ; -> 0xe0bec32
0e0be942: mov       r4, r0
0e0be944: cbz       r0, #0xe0be95a    ; -> 0xe0be95a
0e0be946: ldr       r0, [r5, #0x18]
0e0be948: bl        #0xe0bfe9a    ; -> 0xe0bfe9a

; loc_0e0be94c
0e0be94c: adds      r0, r5, #4
0e0be94e: bl        #0xe0be7ec    ; -> 0xe0be7ec
0e0be952: bl        #0xe0bc0d8    ; -> 0xe0bc0d8
0e0be956: mov       r0, r4
0e0be958: pop       {r3, r4, r5, pc}

; loc_0e0be95a
0e0be95a: ldrb.w    r3, [r5, #0x70]
0e0be95e: orr       r3, r3, #2
0e0be962: strb.w    r3, [r5, #0x70]
0e0be966: b         #0xe0be94c    ; -> 0xe0be94c

; loc_0e0be968
0e0be968: mov.w     r4, #-1
0e0be96c: b         #0xe0be94c    ; -> 0xe0be94c

; loc_0e0be96e
0e0be96e: mvn       r4, #0x77
0e0be972: b         #0xe0be94c    ; -> 0xe0be94c
```

## `0xe0be974` — stack_disable_boundary

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe0be974`–`0xe0be9b0`（60 B）；search_limit=`0xe0bf584`；指令 21 条 / 60 B
- 调用 4 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0be974: push      {r3, r4, r5, lr}
0e0be976: ldrb.w    r3, [r0, #0x70]
0e0be97a: mov       r4, r0
0e0be97c: lsls      r3, r3, #0x1e
0e0be97e: bpl       #0xe0be9aa    ; -> 0xe0be9aa
0e0be980: bl        #0xe0be7de    ; -> 0xe0be7de
0e0be984: movs      r1, #0
0e0be986: mov       r0, r4
0e0be988: bl        #0xe0bef9a    ; -> 0xe0bef9a
0e0be98c: ldr       r0, [r4, #0x18]
0e0be98e: bl        #0xe0bfe9a    ; -> 0xe0bfe9a
0e0be992: ldrb.w    r3, [r4, #0x70]
0e0be996: mov       r5, r0
0e0be998: bfc       r3, #1, #1
0e0be99c: strb.w    r3, [r4, #0x70]
0e0be9a0: adds      r0, r4, #4
0e0be9a2: bl        #0xe0be7ec    ; -> 0xe0be7ec

; loc_0e0be9a6
0e0be9a6: mov       r0, r5
0e0be9a8: pop       {r3, r4, r5, pc}

; loc_0e0be9aa
0e0be9aa: mvn       r5, #0x77
0e0be9ae: b         #0xe0be9a6    ; -> 0xe0be9a6
```

## `0xe0bf584` — driver_enqueue

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bf584`–`0xe0bf5b4`（48 B）；search_limit=`0xe0bf5b4`；指令 18 条 / 48 B
- 调用 1 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e0bf584: push      {r4, r5, r6, lr}
0e0bf586: ldrsb.w   r3, [r1, #0x18]
0e0bf58a: mov       r5, r0
0e0bf58c: cmp       r3, #0
0e0bf58e: mov       r4, r1
0e0bf590: ldr       r6, [r0, #4]
0e0bf592: blt       #0xe0bf5a4    ; -> 0xe0bf5a4

; loc_0e0bf594
0e0bf594: str.w     r5, [r4, #0x1a]
0e0bf598: mov       r1, r4
0e0bf59a: ldr       r0, [r6, #0x18]
0e0bf59c: pop.w     {r4, r5, r6, lr}
0e0bf5a0: b.w       #0xe0bfd6a    ; -> 0xe0bfd6a

; loc_0e0bf5a4
0e0bf5a4: mov       r0, r6
0e0bf5a6: bl        #0xe0be8b0    ; -> 0xe0be8b0
0e0bf5aa: cmp       r0, #0
0e0bf5ac: beq       #0xe0bf594    ; -> 0xe0bf594
0e0bf5ae: mov.w     r0, #-1
0e0bf5b2: pop       {r4, r5, r6, pc}
```

## `0xe0bf5b4` — complete_free

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bf5b4`–`0xe0bf5ba`（6 B）；search_limit=`0xe0bf61c`；指令 2 条 / 6 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e0bf5b4: ldr       r0, [r0, #0x18]
0e0bf5b6: b.w       #0xe0bfe00    ; -> 0xe0bfe00
```

## `0xe0bf61c` — ordinary_life_registration

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bf61c`–`0xe0bf648`（44 B）；search_limit=`0xe0bf648`；指令 17 条 / 44 B
- 调用 2 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bf61c: push      {r3, r4, r5, r6, r7, lr}
0e0bf61e: mov       r5, r0
0e0bf620: mov       r6, r1
0e0bf622: adds      r7, r0, #4
0e0bf624: mov.w     r2, #-1
0e0bf628: mov.w     r3, #-1
0e0bf62c: mov       r0, r7
0e0bf62e: bl        #0xe0bb4ec    ; -> 0xe0bb4ec
0e0bf632: ldr       r4, [r5, #0x1c]
0e0bf634: cbnz      r4, #0xe0bf642    ; -> 0xe0bf642
0e0bf636: str       r6, [r5, #0x1c]

; loc_0e0bf638
0e0bf638: mov       r0, r7
0e0bf63a: bl        #0xe0bb5dc    ; -> 0xe0bb5dc
0e0bf63e: mov       r0, r4
0e0bf640: pop       {r3, r4, r5, r6, r7, pc}

; loc_0e0bf642
0e0bf642: mvn       r4, #0x77
0e0bf646: b         #0xe0bf638    ; -> 0xe0bf638
```

## `0xe0bf648` — ordinary_life_publisher

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bf648`–`0xe0bf664`（28 B）；search_limit=`0xe0bf6aa`；指令 11 条 / 28 B
- 调用 0 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e0bf648: ldr       r3, [r0, #0x1c]
0e0bf64a: sub       sp, #8
0e0bf64c: strb.w    r1, [sp]
0e0bf650: str       r2, [sp, #4]
0e0bf652: cbz       r3, #0xe0bf660    ; -> 0xe0bf660
0e0bf654: add       r3, sp, #8
0e0bf656: ldmdb     r3, {r1, r2}
0e0bf65a: add       sp, #8
0e0bf65c: b.w       #0xe0b6f8c    ; -> ordinary_life_queue

; loc_0e0bf660
0e0bf660: add       sp, #8
0e0bf662: bx        lr
```

## `0xe0bf6aa` — generic_in_complete

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bf6aa`–`0xe0bf740`（150 B）；search_limit=`0xe0bf740`；指令 54 条 / 150 B
- 调用 4 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e0bf6aa: push.w    {r0, r1, r2, r4, r5, r6, r7, r8, sb, sl, fp, lr}
0e0bf6ae: ldr       r6, [r0, #0x10]
0e0bf6b0: ldr.w     sb, [r0, #4]
0e0bf6b4: ldr       r3, [r6, #4]
0e0bf6b6: ldr       r7, [r6, #0x10]
0e0bf6b8: mov       r5, r0
0e0bf6ba: mov       r0, sb
0e0bf6bc: ldr.w     fp, [r3]
0e0bf6c0: ldrb.w    r8, [r1, #0x18]
0e0bf6c4: str       r2, [sp, #4]
0e0bf6c6: mov       r4, r1
0e0bf6c8: ldr.w     sl, [r7, #4]
0e0bf6cc: bl        #0xe0be7f0    ; -> 0xe0be7f0
0e0bf6d0: cmp       r0, #1
0e0bf6d2: ite       eq
0e0bf6d4: ldrb.w    r3, [fp, #0x29]
0e0bf6d8: ldrb.w    r3, [fp, #0x22]
0e0bf6dc: ldr       r2, [sp, #4]
0e0bf6de: cmp       r8, r3
0e0bf6e0: bne       #0xe0bf6fa    ; -> 0xe0bf6fa
0e0bf6e2: ldr.w     r3, [sl, #0x1c]
0e0bf6e6: cbz       r3, #0xe0bf6fa    ; -> 0xe0bf6fa
0e0bf6e8: cbnz      r2, #0xe0bf6f2    ; -> 0xe0bf6f2
0e0bf6ea: mov       r0, r6
0e0bf6ec: ldr       r2, [r4, #0xc]
0e0bf6ee: ldrh      r1, [r4, #0x10]
0e0bf6f0: blx       r3

; loc_0e0bf6f2
0e0bf6f2: add.w     r0, r7, #0x24
0e0bf6f6: bl        #0xe0bba0c    ; -> 0xe0bba0c

; loc_0e0bf6fa
0e0bf6fa: ldr       r3, [r5, #0x10]
0e0bf6fc: ldr       r0, [r5, #4]
0e0bf6fe: ldr       r3, [r3, #4]
0e0bf700: ldrb.w    fp, [r4, #0x18]
0e0bf704: ldr.w     r8, [r3]
0e0bf708: bl        #0xe0be7f0    ; -> 0xe0be7f0
0e0bf70c: cmp       r0, #1
0e0bf70e: ite       eq
0e0bf710: ldrb.w    r3, [r8, #0x1b]
0e0bf714: ldrb.w    r3, [r8, #0x14]
0e0bf718: cmp       fp, r3
0e0bf71a: bne       #0xe0bf728    ; -> 0xe0bf728
0e0bf71c: ldr.w     r3, [sl, #0x18]
0e0bf720: cbz       r3, #0xe0bf736    ; -> 0xe0bf736
0e0bf722: mov       r0, r6
0e0bf724: ldr       r1, [r4, #0x14]
0e0bf726: blx       r3

; loc_0e0bf728
0e0bf728: mov       r1, r4
0e0bf72a: mov       r0, sb
0e0bf72c: add       sp, #0xc
0e0bf72e: pop.w     {r4, r5, r6, r7, r8, sb, sl, fp, lr}
0e0bf732: b.w       #0xe0bf5b4    ; -> complete_free

; loc_0e0bf736
0e0bf736: add.w     r0, r7, #0x14
0e0bf73a: bl        #0xe0bb6e0    ; -> 0xe0bb6e0
0e0bf73e: b         #0xe0bf728    ; -> 0xe0bf728
```

## `0xe0bf740` — class_disable

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bf740`–`0xe0bf762`（34 B）；search_limit=`0xe0bf762`；指令 14 条 / 34 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bf740: ldr       r0, [r0, #0x10]
0e0bf742: ldr       r3, [r0, #0x10]
0e0bf744: ldr       r2, [r3, #4]
0e0bf746: adds      r3, #0x10

; loc_0e0bf748
0e0bf748: ldaex     ip, [r3]
0e0bf74c: bic       ip, ip, #1
0e0bf750: stlex     r1, ip, [r3]
0e0bf754: cmp       r1, #0
0e0bf756: bne       #0xe0bf748    ; -> 0xe0bf748
0e0bf758: ldr       r3, [r2]
0e0bf75a: cbz       r3, #0xe0bf760    ; -> 0xe0bf760
0e0bf75c: movs      r1, #0
0e0bf75e: bx        r3

; loc_0e0bf760
0e0bf760: bx        lr
```

## `0xe0bf762` — class_enable

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bf762`–`0xe0bf7a2`（64 B）；search_limit=`0xe0bf7a6`；指令 23 条 / 64 B
- 调用 0 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e0bf762: push      {r3, r4, r5, lr}
0e0bf764: ldr       r0, [r0, #0x10]
0e0bf766: ldr       r4, [r0, #0x10]
0e0bf768: ldr       r3, [r0, #4]
0e0bf76a: ldr       r2, [r4, #4]
0e0bf76c: ldr       r5, [r3]
0e0bf76e: add.w     r3, r4, #0x10

; loc_0e0bf772
0e0bf772: ldaex     ip, [r3]
0e0bf776: orr       ip, ip, #1
0e0bf77a: stlex     r1, ip, [r3]
0e0bf77e: cmp       r1, #0
0e0bf780: bne       #0xe0bf772    ; -> 0xe0bf772
0e0bf782: movs      r1, #1
0e0bf784: strb.w    r1, [r4, #0x35]
0e0bf788: ldr       r3, [r2]
0e0bf78a: cbz       r3, #0xe0bf78e    ; -> 0xe0bf78e
0e0bf78c: blx       r3

; loc_0e0bf78e
0e0bf78e: ldrb.w    r3, [r5, #0x20]
0e0bf792: cbz       r3, #0xe0bf7a0    ; -> 0xe0bf7a0
0e0bf794: add.w     r0, r4, #0x24
0e0bf798: pop.w     {r3, r4, r5, lr}
0e0bf79c: b.w       #0xe0bba0c    ; -> 0xe0bba0c

; loc_0e0bf7a0
0e0bf7a0: pop       {r3, r4, r5, pc}
```

## `0xe0bf7a6` — register_native

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bf7a6`–`0xe0bf7ee`（72 B）；search_limit=`0xe0bf842`；指令 30 条 / 72 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bf7a6: push      {r4, r5, lr}
0e0bf7a8: ldr       r4, [r0, #0x10]
0e0bf7aa: ldr       r0, [r0, #4]
0e0bf7ac: ldr       r0, [r0]
0e0bf7ae: add.w     r5, r4, #0x10
0e0bf7b2: lda       r5, [r5]
0e0bf7b6: lsls      r5, r5, #0x1f
0e0bf7b8: bmi       #0xe0bf7e2    ; -> 0xe0bf7e2
0e0bf7ba: cbz       r3, #0xe0bf7e8    ; -> 0xe0bf7e8
0e0bf7bc: ldr       r5, [r3, #4]
0e0bf7be: cbz       r5, #0xe0bf7e8    ; -> 0xe0bf7e8
0e0bf7c0: ldrb.w    r5, [r0, #0x20]
0e0bf7c4: cbz       r5, #0xe0bf7ca    ; -> 0xe0bf7ca
0e0bf7c6: ldr       r5, [r3, #8]
0e0bf7c8: cbz       r5, #0xe0bf7e8    ; -> 0xe0bf7e8

; loc_0e0bf7ca
0e0bf7ca: ldrb      r5, [r0, #6]
0e0bf7cc: cbz       r5, #0xe0bf7d2    ; -> 0xe0bf7d2
0e0bf7ce: ldr       r5, [r3, #0x14]
0e0bf7d0: cbz       r5, #0xe0bf7e8    ; -> 0xe0bf7e8

; loc_0e0bf7d2
0e0bf7d2: strd      r1, r2, [r4, #8]
0e0bf7d6: str       r3, [r4, #4]
0e0bf7d8: strb      r2, [r0, #0x10]
0e0bf7da: lsrs      r2, r2, #8
0e0bf7dc: strb      r2, [r0, #0x11]
0e0bf7de: movs      r0, #0

; loc_0e0bf7e0
0e0bf7e0: pop       {r4, r5, pc}

; loc_0e0bf7e2
0e0bf7e2: mvn       r0, #0x77
0e0bf7e6: b         #0xe0bf7e0    ; -> 0xe0bf7e0

; loc_0e0bf7e8
0e0bf7e8: mvn       r0, #0x15
0e0bf7ec: b         #0xe0bf7e0    ; -> 0xe0bf7e0
```

## `0xe0bf842` — class_submit

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bf842`–`0xe0bf8d6`（148 B）；search_limit=`0xe0bf8d6`；指令 52 条 / 148 B
- 调用 5 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bf842: push.w    {r0, r1, r4, r5, r6, r7, r8, sb, sl, lr}
0e0bf846: ldr.w     sl, [r0, #4]
0e0bf84a: ldr       r6, [r0, #0x10]
0e0bf84c: mov       r8, r1
0e0bf84e: mov       r5, r2
0e0bf850: ldr       r7, [r6, #4]
0e0bf852: ldr.w     r4, [sl, #4]
0e0bf856: add.w     r3, r6, #0x10
0e0bf85a: lda       r3, [r3]
0e0bf85e: lsls      r3, r3, #0x1f
0e0bf860: bpl       #0xe0bf8d0    ; -> 0xe0bf8d0
0e0bf862: ldr       r3, [r4, #0x10]
0e0bf864: ldr       r0, [r4, #4]
0e0bf866: ldr       r3, [r3, #4]
0e0bf868: ldr.w     sb, [r3]
0e0bf86c: bl        #0xe0be7f0    ; -> 0xe0be7f0
0e0bf870: movs      r2, #0
0e0bf872: movs      r3, #0
0e0bf874: cmp       r0, #1
0e0bf876: mov       r1, r5
0e0bf878: ite       eq
0e0bf87a: ldrb.w    sb, [sb, #0x1b]
0e0bf87e: ldrb.w    sb, [sb, #0x14]
0e0bf882: ldr.w     r0, [sl, #0xc]
0e0bf886: strd      r2, r3, [sp]
0e0bf88a: mov       r2, r8
0e0bf88c: bl        #0xe0be668    ; -> descriptor_allocate
0e0bf890: mov       r5, r0
0e0bf892: cbnz      r0, #0xe0bf8a0    ; -> 0xe0bf8a0
0e0bf894: mvn       r4, #0xb

; loc_0e0bf898
0e0bf898: mov       r0, r4
0e0bf89a: add       sp, #8
0e0bf89c: pop.w     {r4, r5, r6, r7, r8, sb, sl, pc}

; loc_0e0bf8a0
0e0bf8a0: mov       r1, r0
0e0bf8a2: strb.w    sb, [r0, #0x18]
0e0bf8a6: mov       r0, r4
0e0bf8a8: bl        #0xe0bf584    ; -> driver_enqueue
0e0bf8ac: mov       r4, r0
0e0bf8ae: cbz       r0, #0xe0bf8b8    ; -> 0xe0bf8b8
0e0bf8b0: mov       r0, r5
0e0bf8b2: bl        #0xe0b5e40    ; -> descriptor_reject_free
0e0bf8b6: b         #0xe0bf898    ; -> 0xe0bf898

; loc_0e0bf8b8
0e0bf8b8: ldr       r3, [r7, #0x18]
0e0bf8ba: cmp       r3, #0
0e0bf8bc: bne       #0xe0bf898    ; -> 0xe0bf898
0e0bf8be: mov.w     r2, #-1
0e0bf8c2: mov.w     r3, #-1
0e0bf8c6: add.w     r0, r6, #0x14
0e0bf8ca: bl        #0xe0bb748    ; -> 0xe0bb748
0e0bf8ce: b         #0xe0bf898    ; -> 0xe0bf898

; loc_0e0bf8d0
0e0bf8d0: mvn       r4, #0xc
0e0bf8d4: b         #0xe0bf898    ; -> 0xe0bf898
```

## `0xe0bf8d6` — submit_dispatch

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bf8d6`–`0xe0bf8dc`（6 B）；search_limit=`0xe0bf8dc`；指令 3 条 / 6 B
- 调用 0 条；返回点 0 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bf8d6: ldr       r3, [r0, #8]
0e0bf8d8: ldr       r3, [r3, #4]
0e0bf8da: bx        r3
```

## `0xe0bf8dc` — register_dispatch

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0bf8dc`–`0xe0bf8e8`（12 B）；search_limit=`0xe0c1f18`；指令 6 条 / 12 B
- 调用 0 条；返回点 0 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0bf8dc: push      {r4}
0e0bf8de: ldr       r4, [r0, #8]
0e0bf8e0: ldr       r4, [r4, #8]
0e0bf8e2: mov       ip, r4
0e0bf8e4: pop       {r4}
0e0bf8e6: bx        ip
```

## `0xe0c1f18` — generic lower release boundary

- V5 类型：V5: 外部服务边界
- 恢复状态：`cfg_closed_body=True`；delta=`boundary_body_statically_extended`；body=`disjoint_entry_root`
- 恢复范围：`0xe0c1f18`–`0xe0c1f50`（56 B）；search_limit=`0xe0c205c`；指令 17 条 / 56 B
- 调用 2 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
0e0c1f18: push      {r3, r4, r5, lr}
0e0c1f1a: mov       r4, r0
0e0c1f1c: mrs       r5, basepri
0e0c1f20: movs      r3, #0x60
0e0c1f22: msr       basepri_max, r3
0e0c1f26: isb       sy
0e0c1f2a: bl        #0xe0bd298    ; -> 0xe0bd298
0e0c1f2e: add.w     r0, r4, #0xc
0e0c1f32: bl        #0xe0c24b0    ; -> 0xe0c24b0
0e0c1f36: cbz       r0, #0xe0c1f46    ; -> 0xe0c1f46
0e0c1f38: mov       r1, r5
0e0c1f3a: add.w     r0, r4, #0x14
0e0c1f3e: pop.w     {r3, r4, r5, lr}
0e0c1f42: b.w       #0xe0bc028    ; -> 0xe0bc028

; loc_0e0c1f46
0e0c1f46: msr       basepri, r5
0e0c1f4a: isb       sy
0e0c1f4e: pop       {r3, r4, r5, pc}
```

## `0xe0c205c` — generic FIFO append/internal put

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0c205c`–`0xe0c212c`（208 B）；search_limit=`0xe0c212c`；指令 78 条 / 208 B
- 调用 5 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0c205c: push.w    {r3, r4, r5, r6, r7, r8, sb, lr}
0e0c2060: mov       r8, r2
0e0c2062: mov       r4, r0
0e0c2064: mov       r5, r1
0e0c2066: ldrb.w    r2, [sp, #0x20]
0e0c206a: add.w     sb, r0, #8
0e0c206e: mrs       r7, basepri
0e0c2072: movs      r1, #0x60
0e0c2074: msr       basepri_max, r1
0e0c2078: isb       sy
0e0c207c: cbz       r2, #0xe0c2080    ; -> 0xe0c2080
0e0c207e: ldr       r5, [r0, #4]

; loc_0e0c2080
0e0c2080: ldr       r6, [r4, #8]
0e0c2082: cmp       sb, r6
0e0c2084: beq       #0xe0c20b4    ; -> 0xe0c20b4
0e0c2086: cbz       r6, #0xe0c20b4    ; -> 0xe0c20b4
0e0c2088: movs      r4, #0
0e0c208a: mov       r0, r6
0e0c208c: bl        #0xe0c2042    ; -> 0xe0c2042
0e0c2090: add.w     r0, r6, #0x18
0e0c2094: bl        #0xe0c25a8    ; -> 0xe0c25a8
0e0c2098: mov       r0, r6
0e0c209a: str.w     r4, [r6, #0x88]
0e0c209e: str.w     r8, [r6, #0x10]
0e0c20a2: bl        #0xe0c23e6    ; -> 0xe0c23e6
0e0c20a6: mov       r0, sb
0e0c20a8: mov       r1, r7
0e0c20aa: bl        #0xe0bc028    ; -> 0xe0bc028
0e0c20ae: mov       r0, r4

; loc_0e0c20b0
0e0c20b0: pop.w     {r3, r4, r5, r6, r7, r8, sb, pc}

; loc_0e0c20b4
0e0c20b4: cbz       r3, #0xe0c20e0    ; -> 0xe0c20e0
0e0c20b6: movs      r0, #8
0e0c20b8: bl        #0xe0bca18    ; -> 0xe0bca18
0e0c20bc: cmp       r0, #0
0e0c20be: beq       #0xe0c2126    ; -> 0xe0c2126
0e0c20c0: movs      r2, #1
0e0c20c2: str.w     r8, [r0, #4]
0e0c20c6: str       r2, [r0]

; loc_0e0c20c8
0e0c20c8: ldr       r1, [r0]
0e0c20ca: and       r1, r1, #3
0e0c20ce: cbnz      r5, #0xe0c20e8    ; -> 0xe0c20e8
0e0c20d0: ldr       r2, [r4]
0e0c20d2: orrs      r2, r1
0e0c20d4: str       r2, [r0]
0e0c20d6: ldr       r2, [r4, #4]
0e0c20d8: str       r0, [r4]
0e0c20da: cbnz      r2, #0xe0c20f8    ; -> 0xe0c20f8

; loc_0e0c20dc
0e0c20dc: str       r0, [r4, #4]
0e0c20de: b         #0xe0c20f8    ; -> 0xe0c20f8

; loc_0e0c20e0
0e0c20e0: mov       r0, r8
0e0c20e2: str.w     r3, [r8]
0e0c20e6: b         #0xe0c20c8    ; -> 0xe0c20c8

; loc_0e0c20e8
0e0c20e8: ldr       r2, [r5]
0e0c20ea: cmp       r2, #3
0e0c20ec: bhi       #0xe0c2110    ; -> 0xe0c2110
0e0c20ee: str       r1, [r0]
0e0c20f0: ldr       r1, [r4, #4]
0e0c20f2: cbnz      r1, #0xe0c2104    ; -> 0xe0c2104
0e0c20f4: strd      r0, r0, [r4]

; loc_0e0c20f8
0e0c20f8: movs      r0, #0

; loc_0e0c20fa
0e0c20fa: msr       basepri, r7
0e0c20fe: isb       sy
0e0c2102: b         #0xe0c20b0    ; -> 0xe0c20b0

; loc_0e0c2104
0e0c2104: ldr       r2, [r1]
0e0c2106: and       r2, r2, #3
0e0c210a: orrs      r2, r0
0e0c210c: str       r2, [r1]
0e0c210e: b         #0xe0c20dc    ; -> 0xe0c20dc

; loc_0e0c2110
0e0c2110: bic       r2, r2, #3
0e0c2114: orrs      r2, r1
0e0c2116: str       r2, [r0]
0e0c2118: ldr       r2, [r5]
0e0c211a: and       r2, r2, #3
0e0c211e: orr.w     r3, r0, r2
0e0c2122: str       r3, [r5]
0e0c2124: b         #0xe0c20f8    ; -> 0xe0c20f8

; loc_0e0c2126
0e0c2126: mvn       r0, #0xb
0e0c212a: b         #0xe0c20fa    ; -> 0xe0c20fa
```

## `0xe0c212c` — generic unwrap returned source

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0c212c`–`0xe0c2144`（24 B）；search_limit=`0xe0c2144`；指令 11 条 / 24 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0c212c: push      {r4, lr}
0e0c212e: mov       r4, r0
0e0c2130: cbz       r0, #0xe0c2140    ; -> 0xe0c2140
0e0c2132: ldr       r2, [r0]
0e0c2134: lsls      r3, r2, #0x1e
0e0c2136: beq       #0xe0c2140    ; -> 0xe0c2140
0e0c2138: ldr       r4, [r0, #4]
0e0c213a: cbz       r1, #0xe0c2140    ; -> 0xe0c2140
0e0c213c: bl        #0xe0c27ea    ; -> ordinary source release shim

; loc_0e0c2140
0e0c2140: mov       r0, r4
0e0c2142: pop       {r4, pc}
```

## `0xe0c2144` — generic FIFO init

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0c2144`–`0xe0c2154`（16 B）；search_limit=`0xe0c2154`；指令 5 条 / 16 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0c2144: movs      r3, #0
0e0c2146: strd      r3, r3, [r0]
0e0c214a: add.w     r3, r0, #8
0e0c214e: strd      r3, r3, [r0, #8]
0e0c2152: bx        lr
```

## `0xe0c2154` — generic FIFO append/internal put

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0c2154`–`0xe0c216a`（22 B）；search_limit=`0xe0c27ba`；指令 9 条 / 22 B
- 调用 1 条；返回点 0 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0c2154: movs      r3, #1
0e0c2156: push      {r0, r1, r2, lr}
0e0c2158: str       r3, [sp]
0e0c215a: movs      r3, #0
0e0c215c: mov       r2, r1
0e0c215e: mov       r1, r3
0e0c2160: bl        #0xe0c205c    ; -> generic FIFO append/internal put
0e0c2164: add       sp, #0xc
0e0c2166: ldr       pc, [sp], #4
```

## `0xe0c27ba` — generic provenance-preserving allocation shim

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0c27ba`–`0xe0c27ea`（48 B）；search_limit=`0xe0c27ea`；指令 17 条 / 48 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
0e0c27ba: adds      r2, #4
0e0c27bc: push      {r4, r5, r6, lr}
0e0c27be: mov       r4, r0
0e0c27c0: bhs       #0xe0c27e0    ; -> 0xe0c27e0
0e0c27c2: mrs       r5, basepri
0e0c27c6: movs      r6, #0x60
0e0c27c8: msr       basepri_max, r6
0e0c27cc: isb       sy
0e0c27d0: orr       r1, r1, #4
0e0c27d4: blx       r3
0e0c27d6: msr       basepri, r5
0e0c27da: isb       sy
0e0c27de: cbnz      r0, #0xe0c27e4    ; -> 0xe0c27e4

; loc_0e0c27e0
0e0c27e0: movs      r0, #0

; loc_0e0c27e2
0e0c27e2: pop       {r4, r5, r6, pc}

; loc_0e0c27e4
0e0c27e4: str       r4, [r0], #4
0e0c27e8: b         #0xe0c27e2    ; -> 0xe0c27e2
```

## `0xe0c27ea` — ordinary source release shim

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0xe0c27ea`–`0xe0c27f8`（14 B）；search_limit=`0x23001838`；指令 5 条 / 14 B
- 调用 0 条；返回点 1 个；尾转移 1 条；跳转表 0 个
- 历史别名：`source_release`、`ordinary source release shim`

```asm
; ENTRY
0e0c27ea: cbz       r0, #0xe0c27f6    ; -> 0xe0c27f6
0e0c27ec: subs      r1, r0, #4
0e0c27ee: ldr       r0, [r0, #-0x4]
0e0c27f2: b.w       #0xe0c1f18    ; -> generic lower release boundary

; loc_0e0c27f6
0e0c27f6: bx        lr
```

## `0x23001838` — complete_ring

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0x23001838`–`0x230018bc`（132 B）；search_limit=`0x230018bc`；指令 46 条 / 106 B
- 调用 5 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
23001838: push      {r3, r4, r5, r6, r7, lr}
2300183a: ldr       r2, [pc, #0x68]
2300183c: ldrh      r3, [r2, #0xa]
2300183e: adds      r3, #1
23001840: uxth      r3, r3
23001842: strh      r3, [r2, #0xa]
23001844: ldr       r3, [pc, #0x60]
23001846: ldrb      r2, [r3]
23001848: cbz       r2, #0x23001856    ; -> 0x23001856
2300184a: movs      r2, #0
2300184c: ldr       r0, [pc, #0x5c]
2300184e: strb      r2, [r3]

; loc_23001850
23001850: bl        #0x23003950    ; -> 0x23003950
23001854: b         #0x23001896    ; -> 0x23001896

; loc_23001856
23001856: ldr       r5, [pc, #0x54]
23001858: lda       r4, [r5]
2300185c: cmp       r4, #1
2300185e: bne       #0x23001896    ; -> 0x23001896
23001860: ldr       r7, [pc, #0x4c]
23001862: movs      r0, #2
23001864: bl        #0x23001c98    ; -> ring_pop
23001868: mov       r1, r7
2300186a: movs      r0, #2
2300186c: bl        #0x23001c50    ; -> ring_peek
23001870: cbz       r0, #0x2300189a    ; -> 0x2300189a
23001872: ldr       r6, [pc, #0x40]
23001874: ldr       r0, [r7, #4]
23001876: mov       r3, r6
23001878: ldr       r1, [r7, #8]
2300187a: stm       r3!, {r0, r1}
2300187c: mov       r0, r5
2300187e: bl        #0x23003950    ; -> 0x23003950
23001882: movs      r1, #8
23001884: mov       r0, r6
23001886: bl        #0x23001e9c    ; -> submit
2300188a: cbnz      r0, #0x2300189e    ; -> 0x2300189e
2300188c: ldrb      r3, [r6]
2300188e: ldr       r2, [pc, #0x28]
23001890: and       r3, r3, #0x1f
23001894: strb      r3, [r2]

; loc_23001896
23001896: movs      r0, #0

; loc_23001898
23001898: pop       {r3, r4, r5, r6, r7, pc}

; loc_2300189a
2300189a: mov       r0, r5
2300189c: b         #0x23001850    ; -> 0x23001850

; loc_2300189e
2300189e: mov       r0, r4
230018a0: b         #0x23001898    ; -> 0x23001898
```

## `0x230018bc` — adapter

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0x230018bc`–`0x230019bc`（256 B）；search_limit=`0x230019bc`；指令 90 条 / 250 B
- 调用 7 条；返回点 1 个；尾转移 0 条；跳转表 1 个
- 跳转表：
  - `0x230018d8` tbb bound=5 cases=6 table=`0x230018dc`–`0x230018e2`

```asm
; ENTRY
230018bc: push.w    {r4, r5, r6, r7, r8, sb, sl, fp, lr}
230018c0: mov       r7, r0
230018c2: mov       r5, r2
230018c4: mov       r6, r1
230018c6: sub       sp, #0x14
230018c8: cbnz      r1, #0x230018d2    ; -> 0x230018d2

; loc_230018ca
230018ca: movs      r0, #0

; loc_230018cc
230018cc: add       sp, #0x14
230018ce: pop.w     {r4, r5, r6, r7, r8, sb, sl, fp, pc}

; loc_230018d2
230018d2: subs      r3, r0, #2
230018d4: cmp       r3, #5
230018d6: bhi       #0x230018ca    ; -> 0x230018ca
230018d8: tbb       [pc, r3]

; loc_230018e2
230018e2: mov.w     r8, #0xc
230018e6: movs      r7, #1

; loc_230018e8
230018e8: add.w     r4, r5, r8
230018ec: subs      r4, #1
230018ee: udiv      r4, r4, r8
230018f2: mov.w     sl, #0
230018f6: subs      r4, #1
230018f8: uxth      r4, r4

; loc_230018fa
230018fa: movs      r2, #0xf
230018fc: movs      r1, #0
230018fe: add.w     r0, sp, #1
23001902: bl        #0x23003938    ; -> 0x23003938
23001906: uxth.w    r3, sl
2300190a: cmp       r3, r4
2300190c: bne       #0x230019a6    ; -> 0x230019a6
2300190e: mov       fp, r5
23001910: mov       sb, r5
23001912: mov       r2, r5
23001914: mov       r1, r6
23001916: add.w     r0, sp, #2
2300191a: bl        #0x230039c0    ; -> 0x230039c0
2300191e: orn       r3, r7, #0x7f
23001922: strb.w    r3, [sp]

; loc_23001926
23001926: add.w     r3, sb, #2
2300192a: movs      r2, #0x10
2300192c: mov       r1, sp
2300192e: movs      r0, #4
23001930: strb.w    r3, [sp, #0xe]
23001934: bl        #0x23001bc0    ; -> ring_push
23001938: cmp       r0, #0
2300193a: beq       #0x230018ca    ; -> 0x230018ca
2300193c: add.w     sl, sl, #1
23001940: uxth.w    r3, sl
23001944: sub.w     sb, r5, sb
23001948: cmp       r3, r4
2300194a: add       r6, fp
2300194c: uxth.w    r5, sb
23001950: bls       #0x230018fa    ; -> 0x230018fa
23001952: cmp       r7, #4
23001954: beq       #0x2300198e    ; -> 0x2300198e
23001956: b         #0x2300198a    ; -> 0x2300198a

; loc_23001958
23001958: movs      r2, #0xf
2300195a: movs      r1, #0
2300195c: add.w     r0, sp, #1
23001960: bl        #0x23003938    ; -> 0x23003938
23001964: ldr       r3, [r6]
23001966: movs      r2, #0x10
23001968: str.w     r3, [sp, #2]
2300196c: ldr       r3, [r6, #4]
2300196e: mov       r1, sp
23001970: str.w     r3, [sp, #6]
23001974: movs      r3, #3
23001976: strb.w    r3, [sp]
2300197a: movs      r3, #0xa
2300197c: movs      r0, #2
2300197e: strb.w    r3, [sp, #0xe]
23001982: bl        #0x23001bc0    ; -> ring_push
23001986: cmp       r0, #0
23001988: beq       #0x230018ca    ; -> 0x230018ca

; loc_2300198a
2300198a: bl        #0x23003980    ; -> 0x23003980

; loc_2300198e
2300198e: movs      r0, #1
23001990: b         #0x230018cc    ; -> 0x230018cc

; loc_23001992
23001992: mov.w     r8, #8
23001996: movs      r7, #5
23001998: b         #0x230018e8    ; -> 0x230018e8

; loc_2300199a
2300199a: mov.w     r8, #8
2300199e: b         #0x230018e8    ; -> 0x230018e8

; loc_230019a0
230019a0: mov.w     r8, #0xc
230019a4: b         #0x230018e8    ; -> 0x230018e8

; loc_230019a6
230019a6: mov       r2, r8
230019a8: mov       r1, r6
230019aa: add.w     r0, sp, #2
230019ae: mov       sb, r8
230019b0: mov       fp, r8
230019b2: strb.w    r7, [sp]
230019b6: bl        #0x230039c0    ; -> 0x230039c0
230019ba: b         #0x23001926    ; -> 0x23001926
```

## `0x230019bc` — normal source consumer entry

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`contains_other_catalogue_entry`
- 恢复范围：`0x230019bc`–`0x23001bc0`（516 B）；search_limit=`0x230039e0`；指令 184 条 / 450 B
- 调用 16 条；返回点 0 个；尾转移 0 条；跳转表 1 个
- 历史别名：`worker`、`normal source consumer entry`
- 共享代码：本入口执行体包含 `0x23001a0c`
- 跳转表：
  - `0x230019e8` tbb bound=4 cases=5 table=`0x230019ec`–`0x230019f1`

```asm
; ENTRY
230019bc: push.w    {r0, r1, r2, r3, r4, r5, r6, r7, r8, lr}
230019c0: mov.w     r8, #0
230019c4: ldr       r6, [pc, #0x1bc]
230019c6: ldr       r5, [pc, #0x1c0]

; loc_230019c8
230019c8: mov.w     r2, #-1
230019cc: mov.w     r3, #-1
230019d0: ldr       r0, [pc, #0x1b8]
230019d2: bl        #0x23003960    ; -> generic FIFO get
230019d6: mov       r4, r0
230019d8: cbz       r0, #0x23001a0c    ; -> first_ring_service
230019da: ldrb.w    r8, [r0, #5]
230019de: ldrb      r7, [r0, #4]
230019e0: sub.w     r3, r8, #2
230019e4: cmp       r3, #4
230019e6: bhi       #0x23001a06    ; -> 0x23001a06
230019e8: tbb       [pc, r3]

; loc_230019f2
230019f2: bl        #0x23001cd4    ; -> rate_mode_existing
230019f6: adds      r1, r4, #6
230019f8: cmp       r0, #0
230019fa: beq       #0x23001a84    ; -> 0x23001a84
230019fc: mov       r0, r1
230019fe: bl        #0x23001ce2    ; -> alternate_push
23001a02: bl        #0x23003980    ; -> 0x23003980

; loc_23001a06
23001a06: mov       r0, r4
23001a08: bl        #0x23003970    ; -> ordinary source release shim

; loc_23001a0c
23001a0c: mov       r1, r6
23001a0e: movs      r0, #2
23001a10: bl        #0x23001c50    ; -> ring_peek
23001a14: cbz       r0, #0x23001a3e    ; -> 0x23001a3e
23001a16: ldr       r3, [pc, #0x178]
23001a18: lda       r3, [r3]
23001a1c: cbnz      r3, #0x23001a3e    ; -> 0x23001a3e
23001a1e: ldr       r4, [pc, #0x174]
23001a20: ldr       r2, [pc, #0x174]
23001a22: mov       r3, r4
23001a24: ldr       r0, [r2]
23001a26: ldr       r1, [r2, #4]
23001a28: stm       r3!, {r0, r1}
23001a2a: movs      r1, #8
23001a2c: mov       r0, r4
23001a2e: bl        #0x23001e9c    ; -> submit
23001a32: cbnz      r0, #0x23001a3e    ; -> 0x23001a3e
23001a34: ldrb      r3, [r4]
23001a36: ldr       r2, [pc, #0x164]
23001a38: and       r3, r3, #0x1f
23001a3c: strb      r3, [r2]

; loc_23001a3e
23001a3e: mov       r1, r6
23001a40: movs      r0, #4
23001a42: bl        #0x23001c50    ; -> ring_peek
23001a46: cmp       r0, #0
23001a48: beq       #0x230019c8    ; -> 0x230019c8
23001a4a: ldr       r3, [pc, #0x154]
23001a4c: lda       r2, [r3]
23001a50: cmp       r2, #0
23001a52: bne       #0x230019c8    ; -> 0x230019c8
23001a54: ldr       r7, [pc, #0x140]
23001a56: ldr       r4, [pc, #0x130]
23001a58: ldr       r0, [r7]
23001a5a: ldr       r1, [r7, #4]
23001a5c: stm       r4!, {r0, r1}
23001a5e: mov       r0, r3
23001a60: bl        #0x23003950    ; -> 0x23003950
23001a64: ldrb      r3, [r6, #2]
23001a66: and       r3, r3, #0x3f
23001a6a: cmp       r3, #5
23001a6c: beq       #0x23001b0a    ; -> 0x23001b0a
23001a6e: cmp       r3, #6
23001a70: beq       #0x23001b3c    ; -> 0x23001b3c
23001a72: cmp       r3, #4
23001a74: bne       #0x230019c8    ; -> 0x230019c8
23001a76: ldr       r2, [r7]
23001a78: str       r2, [r4, #-0x7]
23001a7c: ldr       r2, [r7, #4]
23001a7e: str       r2, [r4, #-0x3]
23001a82: b         #0x23001b18    ; -> 0x23001b18

; loc_23001a84
23001a84: mov       r2, r7
23001a86: movs      r0, #2

; loc_23001a88
23001a88: bl        #0x230018bc    ; -> adapter
23001a8c: b         #0x23001a06    ; -> 0x23001a06

; loc_23001a8e
23001a8e: adds      r1, r0, #6
23001a90: mov       r2, r7
23001a92: movs      r0, #4
23001a94: bl        #0x230018bc    ; -> adapter
23001a98: ldrb      r3, [r4, #6]
23001a9a: cmp       r3, #3
23001a9c: bne       #0x23001ac2    ; -> 0x23001ac2
23001a9e: ldrb      r3, [r4, #0xa]
23001aa0: movs      r2, #0
23001aa2: cmp       r3, #1
23001aa4: ite       eq
23001aa6: movs      r3, #6
23001aa8: movs      r3, #7
23001aaa: ldr       r7, [pc, #0xf8]
23001aac: strb.w    r2, [sp, #0xc]
23001ab0: strb.w    r3, [sp, #0xd]

; loc_23001ab4
23001ab4: movs      r2, #0
23001ab6: movs      r3, #0
23001ab8: mov       r0, r7
23001aba: add       r1, sp, #0xc
23001abc: bl        #0x230039b8    ; -> 0x230039b8
23001ac0: cbnz      r0, #0x23001af0    ; -> 0x23001af0

; loc_23001ac2
23001ac2: ldrb      r3, [r4, #6]
23001ac4: cmp       r3, #6
23001ac6: bne       #0x23001a06    ; -> 0x23001a06
23001ac8: ldrb      r3, [r4, #7]
23001aca: ldr       r2, [pc, #0xdc]
23001acc: subs      r3, #0
23001ace: it        ne
23001ad0: movs      r3, #1
23001ad2: strb      r3, [r2]
23001ad4: ldr       r0, [pc, #0xd4]
23001ad6: bl        #0x23003968    ; -> 0x23003968
23001ada: movs      r2, #0
23001adc: movs      r3, #0
23001ade: ldr       r0, [pc, #0xcc]
23001ae0: strd      r2, r3, [sp]
23001ae4: movw      r2, #0x7a12
23001ae8: movs      r3, #0
23001aea: bl        #0x23003920    ; -> 0x23003920
23001aee: b         #0x23001a06    ; -> 0x23001a06

; loc_23001af0
23001af0: movs      r1, #0
23001af2: movs      r0, #0x3f
23001af4: bl        #0x23003958    ; -> 0x23003958
23001af8: b         #0x23001ab4    ; -> 0x23001ab4

; loc_23001afa
23001afa: adds      r1, r0, #6
23001afc: mov       r2, r7
23001afe: movs      r0, #3
23001b00: b         #0x23001a88    ; -> 0x23001a88

; loc_23001b02
23001b02: adds      r1, r0, #6
23001b04: mov       r2, r7
23001b06: movs      r0, #6
23001b08: b         #0x23001a88    ; -> 0x23001a88

; loc_23001b0a
23001b0a: ldr       r3, [r7]
23001b0c: str       r3, [r4, #-0x7]
23001b10: ldr       r3, [r7, #4]
23001b12: str       r3, [r4, #-0x3]
23001b16: movs      r3, #3

; loc_23001b18
23001b18: movs      r1, #9

; loc_23001b1a
23001b1a: mov       r0, r5
23001b1c: strb      r3, [r5]
23001b1e: bl        #0x23003978    ; -> 0x23003978
23001b22: cmp       r0, #0
23001b24: bne.w     #0x230019c8    ; -> 0x230019c8
23001b28: cmp.w     r8, #5
23001b2c: bne       #0x23001b5c    ; -> 0x23001b5c
23001b2e: ldr       r1, [pc, #0x80]
23001b30: ldr       r2, [pc, #0x80]
23001b32: ldr       r3, [r1]
23001b34: str       r3, [r2]
23001b36: ldr       r3, [r1, #4]
23001b38: str       r3, [r2, #4]
23001b3a: b         #0x230019c8    ; -> 0x230019c8

; loc_23001b3c
23001b3c: ldrb      r3, [r6, #4]
23001b3e: cmp       r3, #1
23001b40: bne       #0x23001b4e    ; -> 0x23001b4e
23001b42: ldrb      r2, [r6, #5]
23001b44: movs      r1, #3
23001b46: strb      r2, [r5, #1]
23001b48: ldrb      r2, [r6, #6]
23001b4a: strb      r2, [r5, #2]
23001b4c: b         #0x23001b1a    ; -> 0x23001b1a

; loc_23001b4e
23001b4e: cmp       r3, #2
23001b50: bne.w     #0x230019c8    ; -> 0x230019c8
23001b54: ldrb      r2, [r6, #5]
23001b56: mov       r1, r3
23001b58: strb      r2, [r5, #1]
23001b5a: b         #0x23001b1a    ; -> 0x23001b1a

; loc_23001b5c
23001b5c: cmp.w     r8, #6
23001b60: bne.w     #0x230019c8    ; -> 0x230019c8
23001b64: ldrb      r3, [r6, #4]
23001b66: cmp       r3, #1
23001b68: bne       #0x23001b76    ; -> 0x23001b76
23001b6a: ldr       r3, [pc, #0x4c]
23001b6c: ldrb      r2, [r5, #1]
23001b6e: strb      r2, [r3]
23001b70: ldrb      r2, [r5, #2]
23001b72: strb      r2, [r3, #1]
23001b74: b         #0x230019c8    ; -> 0x230019c8

; loc_23001b76
23001b76: cmp       r3, #2
23001b78: bne.w     #0x230019c8    ; -> 0x230019c8
23001b7c: ldrb      r2, [r5, #1]
23001b7e: ldr       r3, [pc, #0x3c]
23001b80: strb      r2, [r3]
23001b82: b         #0x230019c8    ; -> 0x230019c8
```

## `0x23001a0c` — first_ring_service

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`contained_in_another_entry`
- 恢复范围：`0x23001a0c`–`0x23001bc0`（436 B）；search_limit=`0x23001bc0`；指令 102 条 / 242 B
- 调用 5 条；返回点 0 个；尾转移 3 条；跳转表 0 个
- 被包含：本入口的起始字节也位于 `0x230019bc` 的执行体中

```asm
; ENTRY
23001a0c: mov       r1, r6
23001a0e: movs      r0, #2
23001a10: bl        #0x23001c50    ; -> ring_peek
23001a14: cbz       r0, #0x23001a3e    ; -> 0x23001a3e
23001a16: ldr       r3, [pc, #0x178]
23001a18: lda       r3, [r3]
23001a1c: cbnz      r3, #0x23001a3e    ; -> 0x23001a3e
23001a1e: ldr       r4, [pc, #0x174]
23001a20: ldr       r2, [pc, #0x174]
23001a22: mov       r3, r4
23001a24: ldr       r0, [r2]
23001a26: ldr       r1, [r2, #4]
23001a28: stm       r3!, {r0, r1}
23001a2a: movs      r1, #8
23001a2c: mov       r0, r4
23001a2e: bl        #0x23001e9c    ; -> submit
23001a32: cbnz      r0, #0x23001a3e    ; -> 0x23001a3e
23001a34: ldrb      r3, [r4]
23001a36: ldr       r2, [pc, #0x164]
23001a38: and       r3, r3, #0x1f
23001a3c: strb      r3, [r2]

; loc_23001a3e
23001a3e: mov       r1, r6
23001a40: movs      r0, #4
23001a42: bl        #0x23001c50    ; -> ring_peek
23001a46: cmp       r0, #0
23001a48: beq       #0x230019c8    ; -> 0x230019c8
23001a4a: ldr       r3, [pc, #0x154]
23001a4c: lda       r2, [r3]
23001a50: cmp       r2, #0
23001a52: bne       #0x230019c8    ; -> 0x230019c8
23001a54: ldr       r7, [pc, #0x140]
23001a56: ldr       r4, [pc, #0x130]
23001a58: ldr       r0, [r7]
23001a5a: ldr       r1, [r7, #4]
23001a5c: stm       r4!, {r0, r1}
23001a5e: mov       r0, r3
23001a60: bl        #0x23003950    ; -> 0x23003950
23001a64: ldrb      r3, [r6, #2]
23001a66: and       r3, r3, #0x3f
23001a6a: cmp       r3, #5
23001a6c: beq       #0x23001b0a    ; -> 0x23001b0a
23001a6e: cmp       r3, #6
23001a70: beq       #0x23001b3c    ; -> 0x23001b3c
23001a72: cmp       r3, #4
23001a74: bne       #0x230019c8    ; -> 0x230019c8
23001a76: ldr       r2, [r7]
23001a78: str       r2, [r4, #-0x7]
23001a7c: ldr       r2, [r7, #4]
23001a7e: str       r2, [r4, #-0x3]
23001a82: b         #0x23001b18    ; -> 0x23001b18

; loc_23001b0a
23001b0a: ldr       r3, [r7]
23001b0c: str       r3, [r4, #-0x7]
23001b10: ldr       r3, [r7, #4]
23001b12: str       r3, [r4, #-0x3]
23001b16: movs      r3, #3

; loc_23001b18
23001b18: movs      r1, #9

; loc_23001b1a
23001b1a: mov       r0, r5
23001b1c: strb      r3, [r5]
23001b1e: bl        #0x23003978    ; -> 0x23003978
23001b22: cmp       r0, #0
23001b24: bne.w     #0x230019c8    ; -> 0x230019c8
23001b28: cmp.w     r8, #5
23001b2c: bne       #0x23001b5c    ; -> 0x23001b5c
23001b2e: ldr       r1, [pc, #0x80]
23001b30: ldr       r2, [pc, #0x80]
23001b32: ldr       r3, [r1]
23001b34: str       r3, [r2]
23001b36: ldr       r3, [r1, #4]
23001b38: str       r3, [r2, #4]
23001b3a: b         #0x230019c8    ; -> 0x230019c8

; loc_23001b3c
23001b3c: ldrb      r3, [r6, #4]
23001b3e: cmp       r3, #1
23001b40: bne       #0x23001b4e    ; -> 0x23001b4e
23001b42: ldrb      r2, [r6, #5]
23001b44: movs      r1, #3
23001b46: strb      r2, [r5, #1]
23001b48: ldrb      r2, [r6, #6]
23001b4a: strb      r2, [r5, #2]
23001b4c: b         #0x23001b1a    ; -> 0x23001b1a

; loc_23001b4e
23001b4e: cmp       r3, #2
23001b50: bne.w     #0x230019c8    ; -> 0x230019c8
23001b54: ldrb      r2, [r6, #5]
23001b56: mov       r1, r3
23001b58: strb      r2, [r5, #1]
23001b5a: b         #0x23001b1a    ; -> 0x23001b1a

; loc_23001b5c
23001b5c: cmp.w     r8, #6
23001b60: bne.w     #0x230019c8    ; -> 0x230019c8
23001b64: ldrb      r3, [r6, #4]
23001b66: cmp       r3, #1
23001b68: bne       #0x23001b76    ; -> 0x23001b76
23001b6a: ldr       r3, [pc, #0x4c]
23001b6c: ldrb      r2, [r5, #1]
23001b6e: strb      r2, [r3]
23001b70: ldrb      r2, [r5, #2]
23001b72: strb      r2, [r3, #1]
23001b74: b         #0x230019c8    ; -> 0x230019c8

; loc_23001b76
23001b76: cmp       r3, #2
23001b78: bne.w     #0x230019c8    ; -> 0x230019c8
23001b7c: ldrb      r2, [r5, #1]
23001b7e: ldr       r3, [pc, #0x3c]
23001b80: strb      r2, [r3]
23001b82: b         #0x230019c8    ; -> 0x230019c8
```

## `0x23001bc0` — ring_push

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0x23001bc0`–`0x23001c50`（144 B）；search_limit=`0x23001c50`；指令 52 条 / 140 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
23001bc0: push.w    {r3, r4, r5, r6, r7, r8, sb, sl, fp, lr}
23001bc4: mov       r7, r0
23001bc6: mov       sl, r2
23001bc8: cbz       r1, #0x23001bf2    ; -> 0x23001bf2
23001bca: cbz       r2, #0x23001bf2    ; -> 0x23001bf2
23001bcc: mrs       r8, basepri
23001bd0: movs      r3, #0x60
23001bd2: msr       basepri_max, r3
23001bd6: isb       sy
23001bda: mov.w     sb, #0x280
23001bde: mul       r6, sb, r0
23001be2: ldr       r4, [pc, #0x68]
23001be4: ldrb      r3, [r4, r6]
23001be6: adds      r5, r4, r6
23001be8: cbz       r3, #0x23001bf8    ; -> 0x23001bf8
23001bea: msr       basepri, r8
23001bee: isb       sy

; loc_23001bf2
23001bf2: movs      r0, #0

; loc_23001bf4
23001bf4: pop.w     {r3, r4, r5, r6, r7, r8, sb, sl, fp, pc}

; loc_23001bf8
23001bf8: ldrb      r3, [r5, #5]
23001bfa: cmp       r3, r2
23001bfc: bls       #0x23001bf2    ; -> 0x23001bf2
23001bfe: mov.w     fp, #0x19
23001c02: ldrb      r0, [r5, #2]
23001c04: add.w     r3, r6, #0xe
23001c08: smlabb    r0, fp, r0, r3
23001c0c: add       r0, r4
23001c0e: bl        #0x230039c0    ; -> 0x230039c0
23001c12: ldrb      r3, [r5, #2]
23001c14: mla       r3, fp, r3, r6
23001c18: add       r3, r4
23001c1a: strb.w    sl, [r3, #0xc]
23001c1e: ldrb      r3, [r5, #2]
23001c20: ldrb      r2, [r5, #4]
23001c22: adds      r3, #1
23001c24: uxtb      r3, r3
23001c26: cmp       r2, r3
23001c28: it        ls
23001c2a: movs      r3, #0
23001c2c: ldrb      r2, [r5, #3]
23001c2e: strb      r3, [r5, #2]
23001c30: cmp       r2, r3
23001c32: itt       eq
23001c34: movs      r3, #1
23001c36: strb      r3, [r4, r6]
23001c38: movs      r3, #0
23001c3a: mla       r4, sb, r7, r4
23001c3e: strb      r3, [r4, #1]
23001c40: msr       basepri, r8
23001c44: isb       sy
23001c48: movs      r0, #1
23001c4a: b         #0x23001bf4    ; -> 0x23001bf4
```

## `0x23001c50` — ring_peek

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0x23001c50`–`0x23001c98`（72 B）；search_limit=`0x23001c98`；指令 28 条 / 68 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
23001c50: push      {r3, r4, r5, lr}
23001c52: mov       r3, r0
23001c54: mov       r0, r1
23001c56: cbz       r1, #0x23001c8e    ; -> 0x23001c8e
23001c58: mov.w     r2, #0x280
23001c5c: muls      r3, r2, r3
23001c5e: ldr       r5, [pc, #0x34]
23001c60: adds      r1, r5, r3
23001c62: ldrb      r2, [r1, #1]
23001c64: cbnz      r2, #0x23001c90    ; -> 0x23001c90
23001c66: movs      r2, #0x19
23001c68: ldrb      r4, [r1, #3]
23001c6a: mla       r4, r2, r4, r3
23001c6e: add       r4, r5
23001c70: ldrb      r4, [r4, #0xc]
23001c72: strb      r4, [r0], #2
23001c76: ldrb      r1, [r1, #3]
23001c78: mla       r4, r2, r1, r3
23001c7c: adds      r3, #0xe
23001c7e: smlabb    r1, r2, r1, r3
23001c82: add       r4, r5
23001c84: ldrb      r2, [r4, #0xc]
23001c86: add       r1, r5
23001c88: bl        #0x230039c0    ; -> 0x230039c0
23001c8c: movs      r0, #1

; loc_23001c8e
23001c8e: pop       {r3, r4, r5, pc}

; loc_23001c90
23001c90: movs      r0, #0
23001c92: b         #0x23001c8e    ; -> 0x23001c8e
```

## `0x23001c98` — ring_pop

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0x23001c98`–`0x23001cd4`（60 B）；search_limit=`0x23001cd4`；指令 26 条 / 56 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
23001c98: push      {r4, r5, lr}
23001c9a: mov.w     r4, #0x280
23001c9e: ldr       r1, [pc, #0x30]
23001ca0: mla       r2, r4, r0, r1
23001ca4: ldrb      r3, [r2, #1]
23001ca6: cbnz      r3, #0x23001ccc    ; -> 0x23001ccc
23001ca8: ldrb      r3, [r2, #3]
23001caa: ldrb      r5, [r2, #4]
23001cac: adds      r3, #1
23001cae: uxtb      r3, r3
23001cb0: cmp       r5, r3
23001cb2: it        ls
23001cb4: movs      r3, #0
23001cb6: ldrb      r5, [r2, #2]
23001cb8: strb      r3, [r2, #3]
23001cba: cmp       r5, r3
23001cbc: itt       eq
23001cbe: movs      r3, #1
23001cc0: strb      r3, [r2, #1]
23001cc2: movs      r3, #0
23001cc4: muls      r0, r4, r0
23001cc6: strb      r3, [r1, r0]
23001cc8: movs      r0, #1

; loc_23001cca
23001cca: pop       {r4, r5, pc}

; loc_23001ccc
23001ccc: movs      r0, #0
23001cce: b         #0x23001cca    ; -> 0x23001cca
```

## `0x23001cd4` — rate_mode_existing

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0x23001cd4`–`0x23001ce2`（14 B）；search_limit=`0x23001ce2`；指令 6 条 / 14 B
- 调用 1 条；返回点 1 个；尾转移 0 条；跳转表 0 个
- 历史别名：`rate_mode`、`rate_mode_existing`

```asm
; ENTRY
23001cd4: push      {r3, lr}
23001cd6: bl        #0x23003998    ; -> 0x23003998
23001cda: subs      r0, #0
23001cdc: it        ne
23001cde: movs      r0, #1
23001ce0: pop       {r3, pc}
```

## `0x23001ce2` — alternate_push

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0x23001ce2`–`0x23001d5c`（122 B）；search_limit=`0x23001d5c`；指令 41 条 / 102 B
- 调用 0 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
23001ce2: push      {r4, r5, r6, r7, lr}
23001ce4: mrs       r1, basepri
23001ce8: movs      r3, #0x60
23001cea: msr       basepri_max, r3
23001cee: isb       sy
23001cf2: ldr       r3, [pc, #0x54]
23001cf4: ldrb      r2, [r3]
23001cf6: cmp       r2, #0xf
23001cf8: bls       #0x23001d18    ; -> 0x23001d18
23001cfa: ldr       r4, [pc, #0x50]
23001cfc: ldrh      r2, [r4, #0xc]
23001cfe: adds      r2, #1
23001d00: uxth      r2, r2
23001d02: strh      r2, [r4, #0xc]
23001d04: ldr       r4, [pc, #0x48]
23001d06: ldrb      r2, [r4]
23001d08: adds      r2, #1
23001d0a: and       r2, r2, #0xf
23001d0e: strb      r2, [r4]
23001d10: ldrb      r2, [r3]
23001d12: subs      r2, #1
23001d14: uxtb      r2, r2
23001d16: strb      r2, [r3]

; loc_23001d18
23001d18: ldr       r4, [pc, #0x38]
23001d1a: ldr       r5, [r0]
23001d1c: ldrb      r2, [r4]
23001d1e: ldr       r6, [pc, #0x38]
23001d20: str.w     r5, [r6, r2, lsl #3]
23001d24: add.w     ip, r6, r2, lsl #3
23001d28: adds      r2, #1
23001d2a: and       r2, r2, #0xf
23001d2e: strb      r2, [r4]
23001d30: ldrb      r2, [r3]
23001d32: ldr       r5, [r0, #4]
23001d34: adds      r2, #1
23001d36: uxtb      r2, r2
23001d38: str.w     r5, [ip, #4]
23001d3c: strb      r2, [r3]
23001d3e: msr       basepri, r1
23001d42: isb       sy
23001d46: pop       {r4, r5, r6, r7, pc}
```

## `0x23001d5c` — alternate_service

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0x23001d5c`–`0x23001e9c`（320 B）；search_limit=`0x23001e9c`；指令 101 条 / 274 B
- 调用 2 条；返回点 1 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
23001d5c: push.w    {r4, r5, r6, r7, r8, sb, sl, lr}
23001d60: bl        #0x23003998    ; -> 0x23003998
23001d64: ldr       r4, [pc, #0x108]
23001d66: cbnz      r0, #0x23001d96    ; -> 0x23001d96
23001d68: ldr       r3, [pc, #0x108]
23001d6a: ldrb      r2, [r3]
23001d6c: cbz       r2, #0x23001d8e    ; -> 0x23001d8e
23001d6e: mrs       r2, basepri
23001d72: movs      r1, #0x60
23001d74: msr       basepri_max, r1
23001d78: isb       sy
23001d7c: ldr       r1, [pc, #0xf8]
23001d7e: strb      r0, [r3]
23001d80: ldrb      r5, [r1]
23001d82: ldr       r1, [pc, #0xf8]
23001d84: strb      r5, [r1]
23001d86: msr       basepri, r2
23001d8a: isb       sy

; loc_23001d8e
23001d8e: movs      r3, #0
23001d90: strb      r3, [r4]

; loc_23001d92
23001d92: pop.w     {r4, r5, r6, r7, r8, sb, sl, pc}

; loc_23001d96
23001d96: ldrb      r3, [r4]
23001d98: cmp       r3, r0
23001d9a: blo       #0x23001e4a    ; -> 0x23001e4a

; loc_23001d9c
23001d9c: ldr       r5, [pc, #0xd4]
23001d9e: ldrb      r3, [r5]
23001da0: cmp       r3, #0
23001da2: beq       #0x23001d92    ; -> 0x23001d92
23001da4: movs      r2, #1
23001da6: ldr       r7, [pc, #0xd8]

; loc_23001da8
23001da8: ldaex     r3, [r7]
23001dac: cmp       r3, #0
23001dae: bne       #0x23001db8    ; -> 0x23001db8
23001db0: stlex     r1, r2, [r7]
23001db4: cmp       r1, #0
23001db6: bne       #0x23001da8    ; -> 0x23001da8

; loc_23001db8
23001db8: bne       #0x23001d92    ; -> 0x23001d92
23001dba: mrs       ip, basepri
23001dbe: mov.w     sl, #0x60
23001dc2: msr       basepri_max, sl
23001dc6: isb       sy
23001dca: ldr       r6, [pc, #0xb8]
23001dcc: ldr.w     r8, [pc, #0xac]
23001dd0: mov       r3, r6
23001dd2: ldr       r1, [pc, #0xb4]
23001dd4: ldrb.w    r0, [r8]
23001dd8: add.w     lr, r1, r0, lsl #3
23001ddc: ldr.w     r0, [r1, r0, lsl #3]
23001de0: ldr.w     r1, [lr, #4]
23001de4: stm       r3!, {r0, r1}
23001de6: msr       basepri, ip
23001dea: isb       sy
23001dee: ldr.w     sb, [pc, #0x9c]
23001df2: ldr       r3, [pc, #0x9c]
23001df4: strb.w    r2, [sb]
23001df8: movs      r1, #8
23001dfa: mov       r2, r6
23001dfc: ldr       r0, [r3]
23001dfe: bl        #0x230039a0    ; -> 0x230039a0
23001e02: ldr       r2, [pc, #0x90]
23001e04: cbnz      r0, #0x23001e56    ; -> 0x23001e56
23001e06: ldrh      r3, [r2, #6]
23001e08: adds      r3, #1
23001e0a: uxth      r3, r3
23001e0c: strh      r3, [r2, #6]
23001e0e: mrs       r2, basepri
23001e12: msr       basepri_max, sl
23001e16: isb       sy
23001e1a: ldrb.w    r3, [r8]
23001e1e: adds      r3, #1
23001e20: and       r3, r3, #0xf
23001e24: strb.w    r3, [r8]
23001e28: ldrb      r3, [r5]
23001e2a: subs      r3, #1
23001e2c: uxtb      r3, r3
23001e2e: strb      r3, [r5]
23001e30: msr       basepri, r2
23001e34: isb       sy
23001e38: ldr       r2, [pc, #0x5c]
23001e3a: strb      r0, [r4]
23001e3c: cmp       r2, #0
23001e3e: beq       #0x23001d92    ; -> 0x23001d92
23001e40: ldrb      r3, [r6]
23001e42: and       r3, r3, #0x1f
23001e46: strb      r3, [r2]
23001e48: b         #0x23001d92    ; -> 0x23001d92

; loc_23001e4a
23001e4a: adds      r3, #1
23001e4c: uxtb      r3, r3
23001e4e: cmp       r3, r0
23001e50: strb      r3, [r4]
23001e52: blo       #0x23001d92    ; -> 0x23001d92
23001e54: b         #0x23001d9c    ; -> 0x23001d9c

; loc_23001e56
23001e56: movs      r1, #0
23001e58: ldrh      r3, [r2, #8]
23001e5a: mov       r0, r7
23001e5c: adds      r3, #1
23001e5e: uxth      r3, r3
23001e60: strh      r3, [r2, #8]
23001e62: strb.w    r1, [sb]
23001e66: pop.w     {r4, r5, r6, r7, r8, sb, sl, lr}
23001e6a: b.w       #0x23003940    ; -> 0x23003940
```

## `0x23001e9c` — submit

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0x23001e9c`–`0x23001f04`（104 B）；search_limit=`0x230029ac`；指令 41 条 / 92 B
- 调用 3 条；返回点 1 个；尾转移 0 条；跳转表 0 个

```asm
; ENTRY
23001e9c: push      {r4, r5, r6, lr}
23001e9e: mov       r6, r1
23001ea0: mov       r4, r0
23001ea2: cbz       r0, #0x23001ef0    ; -> 0x23001ef0
23001ea4: movs      r1, #1
23001ea6: ldr       r5, [pc, #0x50]

; loc_23001ea8
23001ea8: ldaex     r3, [r5]
23001eac: cmp       r3, #0
23001eae: bne       #0x23001eb8    ; -> 0x23001eb8
23001eb0: stlex     r2, r1, [r5]
23001eb4: cmp       r2, #0
23001eb6: bne       #0x23001ea8    ; -> 0x23001ea8

; loc_23001eb8
23001eb8: bne       #0x23001ef4    ; -> 0x23001ef4
23001eba: mov       r0, r5
23001ebc: bl        #0x23003940    ; -> 0x23003940
23001ec0: ldr       r3, [pc, #0x38]
23001ec2: mov       r2, r4
23001ec4: ldr       r0, [r3]
23001ec6: uxth      r1, r6
23001ec8: bl        #0x230039a0    ; -> 0x230039a0
23001ecc: ldr       r2, [pc, #0x30]
23001ece: mov       r4, r0
23001ed0: cbnz      r0, #0x23001ede    ; -> 0x23001ede
23001ed2: ldrh      r3, [r2, #6]
23001ed4: adds      r3, #1
23001ed6: uxth      r3, r3
23001ed8: strh      r3, [r2, #6]

; loc_23001eda
23001eda: mov       r0, r4
23001edc: pop       {r4, r5, r6, pc}

; loc_23001ede
23001ede: ldrh      r3, [r2, #8]
23001ee0: movs      r1, #0
23001ee2: adds      r3, #1
23001ee4: uxth      r3, r3
23001ee6: mov       r0, r5
23001ee8: strh      r3, [r2, #8]
23001eea: bl        #0x23003940    ; -> 0x23003940
23001eee: b         #0x23001eda    ; -> 0x23001eda

; loc_23001ef0
23001ef0: movs      r4, #0xff
23001ef2: b         #0x23001eda    ; -> 0x23001eda

; loc_23001ef4
23001ef4: movs      r4, #0xfe
23001ef6: b         #0x23001eda    ; -> 0x23001eda
```

## `0x230029ac` — normal_rate_apply

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0x230029ac`–`0x23002b8c`（480 B）；search_limit=`0x23003960`；指令 190 条 / 448 B
- 调用 0 条；返回点 2 个；尾转移 0 条；跳转表 1 个
- 跳转表：
  - `0x230029c0` tbb bound=7 cases=8 table=`0x230029c4`–`0x230029cc`

```asm
; ENTRY
230029ac: cmp       r0, #0x10
230029ae: beq.w     #0x23002ab8    ; -> 0x23002ab8
230029b2: bhi       #0x230029cc    ; -> 0x230029cc
230029b4: subs      r0, #1
230029b6: uxtb      r3, r0
230029b8: cmp       r3, #7
230029ba: bhi       #0x23002a2a    ; -> 0x23002a2a
230029bc: cmp       r0, #7
230029be: bhi       #0x23002a2a    ; -> 0x23002a2a
230029c0: tbb       [pc, r0]

; loc_230029cc
230029cc: cmp       r0, #0x40
230029ce: beq.w     #0x23002b18    ; -> 0x23002b18
230029d2: cmp       r0, #0x80
230029d4: beq.w     #0x23002b56    ; -> 0x23002b56
230029d8: cmp       r0, #0x20
230029da: beq.w     #0x23002afa    ; -> 0x23002afa
230029de: bx        lr

; loc_230029e0
230029e0: mov.w     r2, #0x3e8
230029e4: ldr       r1, [pc, #0x18c]
230029e6: ldr       r0, [pc, #0x190]
230029e8: strh      r2, [r1]
230029ea: ldrh      r3, [r1]
230029ec: uxth      r3, r3
230029ee: lsls      r3, r3, #1
230029f0: uxth      r3, r3
230029f2: strh      r3, [r0]
230029f4: movs      r0, #0xc
230029f6: ldr       r3, [pc, #0x184]
230029f8: str       r0, [r3]
230029fa: movs      r0, #8
230029fc: ldr       r3, [pc, #0x180]
230029fe: strb      r0, [r3]
23002a00: ldrh      r3, [r1]
23002a02: ldr       r0, [pc, #0x180]
23002a04: uxth      r3, r3
23002a06: udiv      r3, r2, r3
23002a0a: add.w     r3, r3, r3, lsl #2
23002a0e: add.w     r3, r3, r3, lsl #2
23002a12: lsls      r3, r3, #2
23002a14: strh      r3, [r0]
23002a16: ldrh      r3, [r1]
23002a18: uxth      r3, r3
23002a1a: udiv      r3, r2, r3
23002a1e: add.w     r2, r3, r3, lsl #1
23002a22: add.w     r3, r3, r2, lsl #5

; loc_23002a26
23002a26: ldr       r2, [pc, #0x160]
23002a28: strh      r3, [r2]

; loc_23002a2a
23002a2a: bx        lr

; loc_23002a2c
23002a2c: mov.w     r2, #0x3e8
23002a30: ldr       r1, [pc, #0x140]
23002a32: ldr       r0, [pc, #0x144]
23002a34: strh      r2, [r1]
23002a36: ldrh      r3, [r1]
23002a38: uxth      r3, r3
23002a3a: lsls      r3, r3, #1
23002a3c: uxth      r3, r3
23002a3e: strh      r3, [r0]
23002a40: movs      r0, #8
23002a42: ldr       r3, [pc, #0x138]
23002a44: str       r0, [r3]
23002a46: movs      r0, #4
23002a48: ldr       r3, [pc, #0x134]
23002a4a: strb      r0, [r3]
23002a4c: ldrh      r3, [r1]
23002a4e: ldr       r0, [pc, #0x134]
23002a50: uxth      r3, r3
23002a52: udiv      r3, r2, r3
23002a56: add.w     r3, r3, r3, lsl #2
23002a5a: add.w     r3, r3, r3, lsl #2
23002a5e: lsls      r3, r3, #1
23002a60: strh      r3, [r0]
23002a62: ldrh      r3, [r1]
23002a64: uxth      r3, r3
23002a66: udiv      r3, r2, r3
23002a6a: add.w     r2, r3, r3, lsl #1
23002a6e: rsb       r3, r3, r2, lsl #4
23002a72: b         #0x23002a26    ; -> 0x23002a26

; loc_23002a74
23002a74: mov.w     r3, #0x3e8
23002a78: ldr       r1, [pc, #0xf8]
23002a7a: ldr       r0, [pc, #0xfc]
23002a7c: strh      r3, [r1]
23002a7e: ldrh      r2, [r1]
23002a80: uxth      r2, r2
23002a82: lsls      r2, r2, #1
23002a84: uxth      r2, r2
23002a86: strh      r2, [r0]
23002a88: movs      r0, #6
23002a8a: ldr       r2, [pc, #0xf0]
23002a8c: str       r0, [r2]
23002a8e: movs      r0, #2
23002a90: ldr       r2, [pc, #0xec]
23002a92: strb      r0, [r2]
23002a94: ldrh      r2, [r1]
23002a96: ldr       r0, [pc, #0xec]
23002a98: uxth      r2, r2
23002a9a: udiv      r2, r3, r2
23002a9e: rsb       r2, r2, r2, lsl #4
23002aa2: lsls      r2, r2, #1
23002aa4: strh      r2, [r0]
23002aa6: ldrh      r2, [r1]
23002aa8: uxth      r2, r2
23002aaa: udiv      r3, r3, r2
23002aae: add.w     r3, r3, r3, lsl #1

; loc_23002ab2
23002ab2: add.w     r3, r3, r3, lsl #3
23002ab6: b         #0x23002a26    ; -> 0x23002a26

; loc_23002ab8
23002ab8: movs      r3, #0xfa
23002aba: ldr       r1, [pc, #0xb8]
23002abc: ldr       r2, [pc, #0xb8]
23002abe: strh      r3, [r1]
23002ac0: ldrh      r3, [r1]
23002ac2: uxth      r3, r3
23002ac4: lsls      r3, r3, #1
23002ac6: uxth      r3, r3
23002ac8: strh      r3, [r2]
23002aca: movs      r2, #4
23002acc: ldr       r3, [pc, #0xac]
23002ace: str       r2, [r3]
23002ad0: movs      r2, #8
23002ad2: ldr       r3, [pc, #0xac]
23002ad4: strb      r2, [r3]

; loc_23002ad6
23002ad6: mov.w     r3, #0x3e8
23002ada: ldrh      r2, [r1]
23002adc: ldr       r0, [pc, #0xa4]
23002ade: uxth      r2, r2
23002ae0: udiv      r2, r3, r2
23002ae4: rsb       r2, r2, r2, lsl #4
23002ae8: strh      r2, [r0]
23002aea: ldrh      r2, [r1]
23002aec: uxth      r2, r2
23002aee: udiv      r3, r3, r2
23002af2: add.w     r3, r3, r3, lsl #1
23002af6: lsls      r3, r3, #2
23002af8: b         #0x23002a26    ; -> 0x23002a26

; loc_23002afa
23002afa: movs      r3, #0xfa
23002afc: ldr       r1, [pc, #0x74]
23002afe: ldr       r2, [pc, #0x78]
23002b00: strh      r3, [r1]
23002b02: ldrh      r3, [r1]
23002b04: uxth      r3, r3
23002b06: lsls      r3, r3, #1
23002b08: uxth      r3, r3
23002b0a: strh      r3, [r2]
23002b0c: movs      r3, #4
23002b0e: ldr       r2, [pc, #0x6c]
23002b10: str       r3, [r2]
23002b12: ldr       r2, [pc, #0x6c]
23002b14: strb      r3, [r2]
23002b16: b         #0x23002ad6    ; -> 0x23002ad6

; loc_23002b18
23002b18: movs      r3, #0xfa
23002b1a: ldr       r1, [pc, #0x58]
23002b1c: ldr       r2, [pc, #0x58]
23002b1e: strh      r3, [r1]
23002b20: ldrh      r3, [r1]
23002b22: uxth      r3, r3
23002b24: lsls      r3, r3, #1
23002b26: uxth      r3, r3
23002b28: strh      r3, [r2]
23002b2a: movs      r2, #4
23002b2c: ldr       r3, [pc, #0x4c]
23002b2e: str       r2, [r3]
23002b30: movs      r2, #2
23002b32: ldr       r3, [pc, #0x4c]

; loc_23002b34
23002b34: strb      r2, [r3]
23002b36: mov.w     r2, #0x3e8
23002b3a: ldrh      r3, [r1]
23002b3c: ldr       r0, [pc, #0x44]
23002b3e: uxth      r3, r3
23002b40: udiv      r3, r2, r3
23002b44: add.w     r3, r3, r3, lsl #1
23002b48: lsls      r3, r3, #2
23002b4a: strh      r3, [r0]
23002b4c: ldrh      r3, [r1]
23002b4e: uxth      r3, r3
23002b50: udiv      r3, r2, r3
23002b54: b         #0x23002ab2    ; -> 0x23002ab2

; loc_23002b56
23002b56: movs      r3, #0x7d
23002b58: ldr       r1, [pc, #0x18]
23002b5a: ldr       r2, [pc, #0x1c]
23002b5c: strh      r3, [r1]
23002b5e: ldrh      r3, [r1]
23002b60: uxth      r3, r3
23002b62: lsls      r3, r3, #1
23002b64: uxth      r3, r3
23002b66: strh      r3, [r2]
23002b68: movs      r2, #4
23002b6a: ldr       r3, [pc, #0x10]
23002b6c: str       r2, [r3]
23002b6e: movs      r2, #1
23002b70: ldr       r3, [pc, #0xc]
23002b72: b         #0x23002b34    ; -> 0x23002b34
```

## `0x23003960` — generic FIFO get

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0x23003960`–`0x23003968`（8 B）；search_limit=`0x23003970`；指令 1 条 / 4 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
23003960: ldr.w     pc, [pc, #-0x0]
```

## `0x23003970` — ordinary source release shim

- V5 类型：V5: 已定位入口但无跨度
- 恢复状态：`cfg_closed_body=True`；delta=`new_span_was_missing_in_v5`；body=`disjoint_entry_root`
- 恢复范围：`0x23003970`–`0x23003978`（8 B）；search_limit=`0x230039e0`；指令 1 条 / 4 B
- 调用 0 条；返回点 0 个；尾转移 1 条；跳转表 0 个

```asm
; ENTRY
23003970: ldr.w     pc, [pc, #-0x0]
```

