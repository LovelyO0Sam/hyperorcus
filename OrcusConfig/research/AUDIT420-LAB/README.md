# AUDIT420 — 数值 adr/add-pc 截断守卫（工具链）

汇编器探针第 3 轮发现新静默回绕类：数值
adr / add rd,pc,#imm 是 Keystone ADR 伪形式，
窄窗口外偏移 mod 4096 回绕成 subw（adr
r0,#4096→subw #4；adr r0,#6→subw #0xffe）。
assemble() 现拒绝数值形式；label adr、
addw/subw rd,pc、sub rd,pc、ldr [pc,#]、
add sp,pc 精确编码不受影响。其余探针类
（移位/ssat/bfi/扩展旋转/ldrd/svc/strex/
tbh/imm12）均拒绝或精确。W293 strict 构建
哈希不变，池 33B/8B。固件不变。
