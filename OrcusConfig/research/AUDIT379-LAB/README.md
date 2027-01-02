# AUDIT379 — motion_hard 写序精确差分（纯测试）

硬复位助手（slim277 表循环）：2000 组随机哨兵初态
与 driver/failure 指针位置，用写钩子记录全部内存
写序并与转写序列逐项比对：SPIM stop、事件清零、
NVIC disable、GPIO CS、SPIM 配置表 11 对、
0x304/0x500 尾、事件再清、suppress 字节 HW+32=1、
driver/failure 字节清零、stock 调用
0xe08047e(7) 后 0xe0804da(0x2300bb84,1)、返回 1。
全部一致。固件不变，池 33B/8B。
