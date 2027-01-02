# AUDIT453 — 立即数表达式/label 偏移守卫（工具链）

汇编器探针第 10 轮：立即数表达式回绕
（#1<<32/#0xffffffff+1 编码 #0、#A*16 回绕）、
adr/ldr label+offset 绕过 AUDIT425 验证且远目标
回绕、cbz label+offset 绕过 strict 守卫、
ldr =label±2^32 池字回绕。assemble() 求值常数
立即数表达式并查范围，拒绝 label+offset 形式与
大 =label 偏移；精确表达式/小偏移不受影响。
W293 哈希不变，池 33B/8B。固件不变。
安全警告不变：**W273/W274/W276 不要刷**。
