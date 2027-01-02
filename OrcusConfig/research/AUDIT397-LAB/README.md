# AUDIT397 — hw_arm_b 终态精确差分（纯测试）

3000 组垃圾 HW×transport/IPR：全 HW 256B、TX
缓冲、SPIM/TIMER/GPIO/DPPIC 窗口与 rc=1 逐项比
模型。语义确认：HW+0x69=IPR|(transport&7)、IPR
置 0x20；diag/epoch 计数清零；watchdog 字节 124
清零而配置字节 125..127 保留；TX marker 仅
gate-only 为 0x41C0/0x40C0 否则 7/0；CC 表
32/416/1997/1120/768/1616；publisher 取 HW+16；
mode=3，TIMER 最后启动。固件不变，池 33B/8B。
