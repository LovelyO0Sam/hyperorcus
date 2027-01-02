# AUDIT355 — 池回收等价瘦身评估（无变更）

全分配反汇编普查：nop 均为字面量池对齐；唯一
b-to-next（motion_watch 0xE086402）是 cbz/cbnz/bne
短分支落点，删除只产生 2B 碎片、最大连续池仍 8B，
且需给 watchdog 注入代际开关，收益不抵 W294 风险。
无 self-mov、无 ldrh/ldrb 后冗余 uxth/uxtb。
奇尺寸分配（hw_sync_enter 185B、hw_arm_a 303B、
cfg_get8 23B）造成奇碎片，但瘦 1B 同样只挪碎片。
结论：不回收，固件保持 W293，池 33B/8B。
