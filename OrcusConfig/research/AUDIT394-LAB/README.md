# AUDIT394 — hw_stop_a/b 精确差分（纯测试）

stop_a：5000 组 magic/mode 门×quiesce rc：无
magic/mode0 时 rc1 无写；否则 TIMER stop，
quiesce rc0 立即 rc0（超时保留状态），rc1 走
TIMER/SPIM 拆除清零序 rc1，写序精确。stop_b：
5000 组，门不过 rc0 无写；否则 TIMER2 stop、SPI
END IPR 按 HW+0x69 高位恢复、HW+0x68=0、SPIM
描述符清零/TASKS_STOP/事件清/INTENCLR、stop_b2
尾 rc1。固件不变，池 33B/8B。
