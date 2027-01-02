# AUDIT456 — 标签前缀/0b/=表达式/别名/A-profile 守卫（工具链）

汇编器探针第 11 轮：标签前缀（x: adr r0,#4096）、
分号分隔、块注释绕过全部行首守卫（adr 回绕、swp
垃圾字节、cbz 截断、.arm 切 ARM 态、.hword 消失）；
0b 字面量超 32 位回绕；=表达式（=1<<32、=A*16）
池字消失/回绕；bl/blx label+偏移回绕；符号重定义
绕过表达式检查；ip/fp/sl 别名绕过重复列表/写回
守卫；ldrd/strd 写回 base 在 pair 内、strex(d) rd 重叠编码（非连续 pair 为已出货用法，保留）；
A-profile/协处理器/VFP 双精度/NEON 形式编码但在
M 核上 fault。assemble() 全部拒绝，精确形式不受
影响。W293 哈希不变，池 33B/8B。固件不变。
安全警告不变：**W273/W274/W276 不要刷**。
