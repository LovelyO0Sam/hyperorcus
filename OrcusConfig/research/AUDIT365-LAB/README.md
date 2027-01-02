# AUDIT365 — delivery 饱和计数扫描（纯测试）

Page4 delivery 与 page8 cfg_get8（同一 snapshot 机制）
暴露诊断计数器。本代两部分：

- 20000 组随机全范围 HW：delivery 输出恰为 11 个表
  字 [0,1,13,27,25,2,36,37,34,35,31] + RF 半字尾，
  cfg_get8 恰为其 12 字；头/尾哨兵与 HW 本身不动。
  饱和值（桶/屏障 0xFF、merge/recovery/drain/probe
  0xFFFF、全字 0xFFFFFFFF）原样读回，无钳制/符号扩展。
- 各计数器经真实增量路径跨界后经 delivery 读回：
  skip 桶 HW+148..151 四个 reason 均饱和 255；
  屏障 HW+145 饱和 255；merge HW+136、recovery
  HW+138、probe HW+146 为 u16 回绕 0xFFFE→1；
  skip HW+82 u16 回绕经 cfg_get8 word20 读回。
  drain HW+140 同为 ldrh/adds/strh u16 形式（fifo.py），
  由随机快照在 0xFFFF 覆盖。

结论：字节计数器饱和、半字计数器模回绕，与驱动
增量语义一致。固件不变，池 33B/8B。
