# AUDIT372 — hw_realign 精确差分（纯测试）

AUDIT330 只查 realign 路由案例；本代 30000 组随机
entry phase × r0/r12 诊断值 × 垃圾 HW，逐次比对
整块 HW、哨兵 TIMER/SPIM 窗口与尾部（advance
phase5 / kick）：TIMER+0xd4=0、HW+122=0、HW+84..87
清零、CC 复位 32/800、HW+80..83 清零（HW+76
release 计数保留）、capture/compare 1616/1997、
HW+36..38 清零、故障记录 HW+28=r12|r0<<8|phase<<16、
TIMER+4=1、HW+8 递增回绕；phase<5 以 r3=5 进
advance，phase>=5 清 SPIM 事件寄存器、
SPIM+0x308=0xffffffff、mode 置 2 后 kick。全部
一致。固件不变，池 33B/8B。
