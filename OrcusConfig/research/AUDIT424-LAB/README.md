# AUDIT424 — 冷/暖启动序列（纯测试）

500 条游走重复 hw_init、启动间残余状态：
selector 2 全初始化（HW[0:0xD0] 清零、magic、
配置种子 0x015A1400=phase20/period90/gain1、
尾部 HW[0xD0:] 保留、legacy_load 一次），
selector≠2 HW 不动。每次全初始化后种子状态
下 cfg_set8 SET 与 adaptive hw_advance 精确，
再涂写残余模拟暖复位。固件不变，池 33B/8B。
