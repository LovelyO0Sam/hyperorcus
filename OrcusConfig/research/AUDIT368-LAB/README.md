# AUDIT368 — NEXT 精确差分（纯测试）

NEXT 内联在 hw_isr 长度校验与 hw_advance 之间，
AUDIT364 只查路由未建模其状态。本代经真实 END 路径
驱动（wrap/stamp 记录桩、advance 钩子捕获 exit
phase），30000 组随机 phase 1..5 × gate/adaptive ×
探针状态 HW+121/123 × 读计数奇偶 × TARGET × DMA
字节，逐次比对整块 HW、TIMER/GPIO 哨兵窗口与 exit
phase：自适应 phase≠3 直接 +1；phase3 首探针写
early 字节、HW+121=2、close/release 比较值
HW+112/HW+112-252、exit 由 HW+123 与读计数奇偶
决定；末探针写 late 字节 exit 0；ordinary phase3
release 计数++ 并清 pending/reason，exit 仅 phase
2/5 为 +1 其余 0；END CS 拉高除自适应 phase2 保持；
phase5 NEXT 前 TIMER+4=1。全部一致。固件不变，
池 33B/8B。
