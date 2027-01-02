# AUDIT376 — hw167_run 分发器精确回复差分（纯测试）

AUDIT338 打桩回复尾只查路由；本代真实执行
okget/okctrl/fail 回复尾（预置栈帧），1042 组
命令×page 全网格×handler 返回码逐次比对整包与
调用序列：GET page4 delivery/page8 cfg_get→okget
（packet[0]=160、[3]=58、[14..15] schema 0x0268），
其他 page fail；r7=8 cfg_set rc≠0→okctrl
（160/10/schema）、rc=0 fail；r7=9/15 reinit
rc==1→okctrl 否则 fail；其余 pass 且包不动；
fail 为 [0]=163、[3]=0、schema 字节不动。handler
桩用 harness stub 钩子（不改代码，见 AUDIT358
JIT 缓存）。全部一致。固件不变，池 33B/8B。
