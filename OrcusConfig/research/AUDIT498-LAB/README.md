# AUDIT498 — NUL/.end/section/org/s 重复守卫（工具链）

汇编器探针第 17 轮：NUL 字节静默截断源
（后续代码丢弃）、.end 丢弃后续代码、.data
段切换使 .word 标签发零、.rodata 切换段、
.org .+4 零填充间隙（同已拒绝的 .=.+N）、
.app-file 使 Keystone 挂死、s 寄存器重复列表
（vpop/vstm/vldm/vpush/fldm/fstm {s0,s0}）
静默去重、vldm/vstm pc 基址 UNPREDICTABLE
却编码。assemble() 拒绝全部 18 形式；7 精确
形式（.abort/.warning 元数据、.zero 填充、
vpush/vldm 范围、.ascii 转义 NUL）字节不变。
W293 哈希不变，池 33B/8B。固件不变。
安全警告不变：**W273/W274/W276 不要刷**。
