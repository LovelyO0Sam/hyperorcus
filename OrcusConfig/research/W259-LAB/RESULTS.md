# W259 离线回归结果

[使用说明](README.md) · [哈希与统计](summary.json) · [W258 对照](../W258-LAB/RESULTS.md)

## 固件

`W259.hex` sha256 `2bed87d891f7be6ff022b98b7427aa82688adfb8c893fe2e190db4708cfd45fd`，协议 `0x0247`。

## 结构验证（test_kick259，15 case）

- IRQ421 向量 → `hw_isr`；入口为 `push {r0-r6,lr}` 后直接魔数校验，**无泵调用**
- 6 字节尾块 `hw_isr_kick` = `bl 0xe075880` + `pop {r0-r6,pc}`
- `hw_isr`（state2 + hw_isr_ret）、`hw_advance`（phase≥5 + done）、`hw_realign`（failed）共 5 个出口全部 `b.w` 尾块
- pump 在有线/无线各 3 拍内命中 ≥12 次（每次 END 出口一次）
- 原厂 TIMER130 尾部 `0x0e06dd74 bl pump` / `0x0e06dd78 bl poke` 字节逐位完好；`hw_deferred` 尾跳 `0xe06dd0c` 完好
- SPI END IPR 有线/无线均 0x20，停止时恢复保存值；页 8 应答 schema `0x0247`

## 回归套件（全部通过）

| 套件 | 结果 |
| --- | --- |
| test259 | recipes 7 / axis 22 / motion 120 / takeover 18 / feedback 12 / failures 4 / repeated_stop 50 / factory_equal 192 … 全绿 |
| test_adaptive259 | 100 设置与中断用例 + CS/歧义样本 |
| test_lock259 | 180 相位重建用例（延迟服务 + 时钟翻转） |
| test_rate259 | 12 组 A/B；W259 contention 档 sim_hz 8000.0（W255 同档 6872.5） |
| test_wireless259 | 12 编译载荷 + 524 帧回放（130 交付 / 129 接受） |
| test_options259 | 310 UI 增益/门槛对 + 540 有线/中继寄存器组合 |
| test_kick259 | 15 case（见上） |
| budget259 | 各相位指令预算：phase0 288/3660、phase2 127/3340、phase3 148/1740（自适应档），均 ≤8% |
| model259 | 10 套件逐指令回放（stress24/40、nominal、fixed、independent、transient、abrupt、mixed、long、holdout、fresh） |
| holdout259 | 新种子试跑，与 W255 对照无回归 |
| verify259 | 更新器 SHA、manifest、驱动哈希一致性 + 13 套件 A/B 汇总 → summary.json |

## 哈希冻结

W253 `89347224…` · W254 `a915fc1c…` · W255 `d2486916…` · W256 `403e5e35…` · W257 `50e41c15…` · W258 `5a380848…` 重建后逐字节不变（`hw_isr_stock` 的 `b.w` 优化与 `beq` 短分支均条件化于 W259）。

## 交付物

- 驱动 1.41：[OrcusH20Config-W259.exe](../../h20-driver/OrcusH20Config-W259.exe)（默认 `OrcusH20Config.exe` 同哈希；W258 备份 `OrcusH20Config-Previous-W258.exe`）
- 更新器：[ORCUS-H20-W259-EDGE-LAB-MOUSE-ONLY.exe](../../release/W259-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W259-EDGE-LAB-MOUSE-ONLY.exe)，SHA256SUMS 校验通过
- `test_r1_w259.ps1`：schema 560–583 UI 往返 720 例通过

## 限制

- **未实机刷写**。预期改善：无线每报 counts 散布收窄到与速度曲线一致、0.25 ms 规律尖刺消失、卡顿数下降。若 RF 重传导致的间隙仍在，那是链路层现象，与泵顺序无关。
- 与 W258 相比唯一行为差异：SPI END 出口不再调用调度 poke（tick 侧与共享桩照常）。若实机出现 HID 配置响应变慢（未观察到先例），需要回退为 10 字节完整泵对并另行扩池。
- 离线 harness 在 `hw_deferred → stock TIMER130` 边界截断，tick 侧泵/poke 由字节级校验覆盖而非仿真执行。
