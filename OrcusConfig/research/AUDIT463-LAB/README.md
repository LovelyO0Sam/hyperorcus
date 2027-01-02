# AUDIT463 — .L标签/.n后缀/IT条件/宏参数守卫（工具链）

汇编器探针第 12 轮：.L/$ 标签前缀与 .L 引用绕过
标签前缀/cbz/adr 守卫（cbz .Lfar 截断、adr
.Lfar 回绕）、.n 宽度后缀与 IT 条件后缀绕过
adr/swp/写回/stm/ldrd/strex/A-profile 守卫
（adr.n、it eq+adreq/ldreq/stmeq 照编码）、
空格/加号/括号立即数与 ubfx/post-index #+
回绕、带参 .macro/.irp 替换击败全部文本守卫、
.equiv 符号绕过（重定义 first-wins）、.inst
消失（0 字节）、.p2alignw fill 截断/.p2alignl
崩溃/三参 .align max-skip 跳过对齐、.cpu/.arch
切 ARM 编码/.fpu 开 NEON、pop/ldm sp 在表与
长乘 rdlo==rdhi UNPREDICTABLE。assemble()
拒绝全部 44 形式；精确形式不受影响。W293
哈希不变，池 33B/8B。固件不变。
安全警告不变：**W273/W274/W276 不要刷**。
