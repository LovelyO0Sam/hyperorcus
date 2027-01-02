# AUDIT375 — dispatch 回调门精确差分（纯测试）

fifo.dispatch worker 回调交付：20000 组随机 latch
token 字节 × 回调指针（空/桩）× HW+108 计数预置，
逐次比对目标字节、计数与回调调用：空回调无动作；
token>>2≠1（4..7 之外，含 128 resetting）无动作且
不调回调；token 4..7 时 dest[0]=token&1（lift 位）、
dest[1]=0（stock lift 字节掩蔽）、HW+108 递增回绕、
以 dest 为 r0 尾调回调。全部一致。固件不变，
池 33B/8B。
