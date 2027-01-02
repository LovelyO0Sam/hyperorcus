# AUDIT406 — 栈帧普查（纯测试）

全部代码分配 push/pop/sp 调整普查：最大帧 40B
（sof208/hw167_get/ack208），单条 sp 调整 ≤64B，
pop-pc 必有 push-lr（除 hw_isr_kick ISR 帧与
hw167_okcommon 分发尾帧）。固件不变，池 33B/8B。
