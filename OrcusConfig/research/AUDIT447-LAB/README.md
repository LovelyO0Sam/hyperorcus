# AUDIT447 — space-fill/balignw/float/位置计数器/shift0/符号表达式/写回守卫（工具链）

汇编器探针第 9 轮：.space/.skip fill 截断到字节、
.balignw fill 截断 16 位、.balignl 进程崩溃、
.float/.double 溢出 inf、`. = .+N` 零填充（奇数
错位）、lsr/asr/ror #0 丢移位、符号表达式回绕/
消失（#VAL+1/.word VAL+大值/=VAL+1/.word
label±2^32）、写回 base==destination
UNPREDICTABLE 照编码。assemble() 拒绝全部；
范围内 fill/表达式、lsl #0、.ascii/.macro/.if
不受影响。W293 哈希不变，池 33B/8B。固件不变。
安全警告不变：**W273/W274/W276 不要刷**。
