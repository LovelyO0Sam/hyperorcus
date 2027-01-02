# AUDIT441 — 符号值/rept/err/section 守卫（工具链）

汇编器探针第 8 轮：符号值绕过 AUDIT383 立即数
范围守卫（.set VAL,0x100000000 后 mov r0,#VAL
编码 #0、.word VAL 消失、1<<32 右值截断）、
.rept 负计数发一次/大计数挂死、.err/.error
静默忽略、.bss/.comm/.lcomm section 切换被
忽略而后续字节照发。assemble() 拒绝全部；
范围内数值/标签符号值与有界 .rept 不受影响。
W293 哈希不变，池 33B/8B。固件不变。
安全警告不变：**W273/W274/W276 不要刷**。
