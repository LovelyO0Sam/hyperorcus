# AUDIT370 — hw_isr_p3 精确差分（纯测试）

AUDIT329 只查 p3 路由案例；本代 30000 组随机 mode ×
DMA token/flags × lift pause HW+106/107 × 队列深度
× 读计数，逐次比对整块 HW、调用序列与 exit 寄存器：
mode≠3 或 (token&0xf7)≠0xb7 时不 enqueue、不走 lift
逻辑，但仍走 probe 尾与读计数；lift 标志已暂停则
原样交付、未暂停则 lift 计数 HW+107++（字节回绕）
并置 pause；motion 标志清 pause；无标志保持；
状态门通过才以深度 r6 调 enqueue；probe 尾恒为
control242（本代无 slew）；读计数 HW+4++（u32
回绕）；exit r6=0、r3 保持。全部一致。固件不变，
池 33B/8B。
