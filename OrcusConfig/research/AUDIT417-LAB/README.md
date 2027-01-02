# AUDIT417 — XY 环集成游走（纯测试）

W293 上 800 条游走 × 60 步 putXY/getXY 交错：
armed 模式步间翻转、token 255 nibble 溢出、
满环合并/回收、armed==3 同 token 合并 ssat、
latch（含 128 阻断）、drain 计数回绕。每步
count/读写槽/8 槽/nibble 字与模型一致。
固件不变，池 33B/8B。
