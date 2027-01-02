# AUDIT387 — hw_arm_a2 精确差分（纯测试）

busy claim + SPIM 初始化：5000 组随机 busy 字节与
哨兵外设窗口，逐次比对 rc、写序与 HW 故障字节：
busy 非零时清 0x2300df78 字、rc0、无外设写；空闲
时 claim busy=1、GPIO CS 拉高、SPIM stop、事件
清零、SPIM+0x500 0→7、+0x610=0xffffffff、事件
再清、HW+3=0x11、rc1。全部一致。固件不变，
池 33B/8B。
