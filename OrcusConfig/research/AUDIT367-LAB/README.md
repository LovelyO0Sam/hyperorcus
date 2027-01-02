# AUDIT367 — deadline guard 精确差分（纯测试）

AUDIT339 只查极端组合有界性；本代把 recipe290.guard
转写为模型，35000 组随机调用逐次比对整块 HW、哨兵
TIMER 窗口与 exit r3：phase 0..7（>3 早退无写）、
gate/adaptive 四种配置位组合、capture 边值（1616/
1856/1920/1956/1984 及 0xFFFFFFFF 回绕）、CC 值、
wrap sticky（r6/寄存器）、前一 phase 字节、计数器
预置近 u16 回绕。路径覆盖 classic/in_time/wrapped/
rescue/check、自适应 late（失效+recovery 计数+skip+
CC 重写）、gate force-release（reason 字节、定时器
写、r3=3）、continuous ordinary（phase1 清 U、phase3
release 钳制、r3=0）、inc82 skip 计数（仅 gate-only
抑制）。主扫描 capture 静态（轮询耗尽），另 5000 组
钩子在触发写时更新 capture（首次轮询成功）。全部
逐字节一致。固件不变，池 33B/8B。
