# AUDIT491 — coproc2/cps 模式/别名范围/符号 adr 守卫（工具链）

汇编器探针第 16 轮：协处理器 2 后缀形式
（mrc2/mcr2/mcrr2/mrrc2/cdp2/ldc2/stc2）绕过
A-profile 守卫、cps #mode 与 cpsie i,#mode 为
A-profile 模式切换、sel/vmov pc/sp 操作数
UNPREDICTABLE 却编码、非 ASCII 源使 Keystone
绑定 UnicodeEncodeError 崩溃、别名寄存器范围
（push {r0-sl,r5}）绕过重复列表与 stm/ldm
基址在列表检查（其 eager dict.get 默认值还
在 {sp}/{lr}/{pc}/{ip} 列表上崩溃）、adr 到
远数值符号回绕且 bl 变体解码同步回绕掩盖
（intended 改取符号表）、输出超 1MiB
（.rept+.space 展开）使验证成构建期 DoS。
assemble() 拒绝全部 28 形式；9 精确形式
（cpsie/cpsid、sel/vmov 普通寄存器、无重复
别名范围、stm {lr}、ASCII 注释）字节不变。
W293 哈希不变，池 33B/8B。固件不变。
安全警告不变：**W273/W274/W276 不要刷**。
