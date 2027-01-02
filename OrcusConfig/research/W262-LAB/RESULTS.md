# W262 离线验证结果

固件 sha256：`61fd1dec4247e74738846b1dc829c4e463bcb242329e9ac2d7fc7e4546b2963e`
更新器 sha256：`5718aa2ee616621f4e86725cb5ce89c87fcc1cdcc549071ecc2372f4f4c42f55`（ORCUS-H20-W262-EDGE-LAB-MOUSE-ONLY.exe）

| 套件 | 结果 |
|---|---|
| test_guard262 | 30 语义用例 + r7–r11 中毒矩阵（推进/布防/放弃 × 5 寄存器）+ 反汇编静态检查，全过 |
| W261 hex 下毒复现 | 交付 W261 hex：守卫返回后 r7=0x5f9a3000（中毒 0xA5A5A5A5 被覆盖）——回归测试可精确抓住本 bug |
| test_rate262 | 42 发布边界 + 12 组 A/B 回放：W262 全 profile 8000.0 Hz，skips 仅 contention=31，其余 0 |
| test262 | 全过：recipes 7 / axis 22 / motion 120 / takeover 18 / factory_equal 192 / realign 9 / … sha 与交付一致 |
| test_adaptive262 | PASS 100 |
| test_lock262 | 5 tests OK |
| test_kick262 | PASS 15（含 page-8 schema `\x4a\x02`、IRQ421 向量、每出口 kick 尾块、泵/桩字节不变） |
| 字节 diff | W261→W262：10 段共 14 字节（guard 寄存器编码 + schema 立即数），大小 495249 不变 |
| 更新器包 | manifest plaintext_sha256 == W262.hex；Firmware/ 载荷、SHA256SUMS.txt 全部核对通过 |

运行环境：离线 unicorn 仿真（bin/source/superlamzu/emulation.py），无实机 I/O。仿真不能代替真实 USB 主机、中断抢占、传感器曝光与长期稳定性测试。
