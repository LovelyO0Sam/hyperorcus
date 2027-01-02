# AUDIT505 — 探针第 18 轮（纯审计，无守卫改动）

约 230 形式：IT 四指令模式（8 种 t/e 组合
编码精确，初疑截断经原始编码核查证伪）、
字符/二进制字面量、exclusive 字节/半字/双字、
vmrs/vmsr/fmstat、vcmp/vabs/vneg/vsqrt、
hint/dsb/svc/vpush/pop/bx/bl/ldrex/strex/
pld/pli 条件形式、字面池 =label/=expr、
.L/$/点标签、sp 算术、协处理器 2 与 VFP
双精度、本地数字标签。未发现静默误编码：
精确形式字节不变，故障形式被现有守卫或
Keystone 拒绝。工具链不变，W293 哈希不变，
池 33B/8B。**W273/W274/W276 不要刷**。
