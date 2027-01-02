# AUDIT396 — hw_init 冷启动精确差分（纯测试）

5000 组垃圾 HW×selector/stock rc：selector≠2 时
HW 不动、rc=stock rc、不调 legacy_load；
selector=2 时 HW[0:0xD0] 清零、+0x30 magic、
+124 配置种子 0x015A1400、HW[0xD0:] 垃圾保留、
legacy_load 调一次、rc 仍为 stock rc。全部一致。
固件不变，池 33B/8B。
