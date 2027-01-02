# AUDIT431 — arm/2byte/quad/count/表达式守卫（工具链）

汇编器探针第 6 轮：.2byte label 发零（AUDIT428
漏）、.quad/.8byte label 使进程 abort、.zero 负数
段错误、.align 负数 FPE、.fill 负计数静默消失、
数据伪指令溢出表达式消失（.hword 1<<16）或回绕
（.quad 1<<64 发 1、.fill 值 1<<16 发零）、
.arm/.code 32 静默切 ARM 态编码。assemble() 拒绝
全部；数值数据、.word/.4byte label±数值（精确）、
.align 2/.balign 4/.fill 数值/.zero 4/.thumb 不受
影响。W293 哈希不变，池 33B/8B。固件不变。
安全警告不变：**W273/W274/W276 不要刷**。
