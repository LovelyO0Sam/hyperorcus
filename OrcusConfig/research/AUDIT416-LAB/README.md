# AUDIT416 — hw_advance 序列游走（纯测试）

W293 上 500 条游走 × 64 步链式 hw_advance：
phase 循环/重启/跳步、adaptive 翻转、publish 字
漂移、phase 字节状态携带。每步 hits/HW 块/
TIMER/SPIM/GPIO 哨兵窗与 AUDIT366 模型一致，
描述符不变量（ptr/len 界、双长度寄存器相等、
每步恰一次 kick、slew 仅在存储 0 后）成立。
固件不变，池 33B/8B。
