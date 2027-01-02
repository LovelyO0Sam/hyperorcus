# AUDIT303 — ref208 参考生产者模型（纯测试）

- magic/mode/transport 门控：状态不动；
- 有线 SOF 两拍自举（首拍 seed、次拍 cadence 发布）；
  W269 ref_seed 的 cbz 读的是 update 已写入的 anchor，
  仅 grtc==0 时触发，属死代码但无害，不会卡死；
- 有线 cadence 窗口 delta 120..130，anchor 恒移动；
- RF ACK cadence 125n±120（n=序号步进）；
- 同序号重复帧完全忽略（anchor 不动）；
- divider/ticks/GRTC 高字异常：seed 并清序号。

固件不变，池 33B/8B。
