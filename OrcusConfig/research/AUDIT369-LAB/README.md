# AUDIT369 — hw_wrap 精确差分（纯测试）

AUDIT328 建模不变量、AUDIT364/368 将其打桩；本代
30000 组随机 phase 字节 0..255 × sticky 值 × 垃圾
HW，逐次比对整块 HW、哨兵 TIMER 窗口与 exit r6
（guard 后续消费的 wrapped 输入）：phase0 快路径
清 CC 基址与 sticky、TIMER+0x540=32、r6 与 HW 不动；
phase>=1 按钳制 phase min(phase,5) 解除发布者、
sticky 读入 r6 并清除，sticky 置位且钳制 phase≠5
时探针端点失效（HW+40、HW+64..67、HW+122、
HW+36..39 清零）且 wrap 计数 HW+100 递增（u32
回绕）。全部一致。固件不变，池 33B/8B。
