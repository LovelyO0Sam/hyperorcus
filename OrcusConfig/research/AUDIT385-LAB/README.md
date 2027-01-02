# AUDIT385 — 池回收再评估：宽指令普查（无变更）

AUDIT355 普查 nop/self-mov/extend/b-next；本代扫
全部 W293 分配中看似可窄编码的 4 字节指令（小
立即数 mov/cmp/add/sub、小偏移 load/store），共
23 个候选逐项分类：ip(r12) 操作数、非对齐偏移、
跨寄存器立即数 >7、#-1（mvn 会改标志）、移位
寄存器偏移、deadline290 mov.w r3,#0 需保留 cmp
标志供 it-eq 存储——均无等价窄编码。结论不变：
不回收，固件保持 W293，池 33B/8B。
