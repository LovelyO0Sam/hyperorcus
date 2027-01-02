# AUDIT386 — hw_start 门序精确差分（纯测试）

20000 组随机 TICKS/DIVIDER 字节 × arm_a/arm_a2/
arm_b 返回码（记录桩），逐次比对调用序列与 exit
rc：TICKS≠8 或 DIVIDER≠1 时 rc0 无 arm 调用；
arm_a rc0 停、arm_a2 rc0 停；否则调 arm_b 且其
rc 透传。全部一致。固件不变，池 33B/8B。
