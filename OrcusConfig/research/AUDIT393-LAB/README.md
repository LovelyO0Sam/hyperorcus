# AUDIT393 — quiesce/stop_b2/stop_c 精确差分（纯测试）

quiesce：5000 组随机 SPIM 事件字，+0x80=0 恒写；
STARTED=0 或 END/STOPPED 非零立即 rc1；否则
TASKS_STOP=1 轮询 END，静态零 128 次后 HW[0]=2、
SPIM+0x308=4、rc0（超时路径）。stop_b2 固定写序
rc1。stop_c：2000 组，GPIO CS、DPPIC+0x508=
HW[2]、NVIC 清 32、busy/df78 字节清、HW diag
56..84 擦除、HW[0]=HW[1]=0、rc1，写序精确。
固件不变，池 33B/8B。
