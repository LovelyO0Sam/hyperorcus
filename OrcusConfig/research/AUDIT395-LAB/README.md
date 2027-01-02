# AUDIT395 — hw_sensor_reinit 精确差分（纯测试）

10000 组 selector×stop_a/b rc×WR 失败次数×replay/
axis rc（记录桩）：stop_a rc0 立即 rc0；stop_b rc0
且 selector=9 时 rc1 不走 stop_c；否则 restore：
stop_c、df78=1、WR (7f,0) 重试至多 8 次、replay、
axis、orientation 字节=1，末 df78=0、TIMER2[0]=1，
rc 透传最后失败码。调用序/门写/rc 精确。固件
不变，池 33B/8B。
