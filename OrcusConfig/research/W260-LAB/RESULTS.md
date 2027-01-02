# W260 离线回归结果

[使用说明](README.md) · [哈希与统计](summary.json) · [W259 对照](../W259-LAB/RESULTS.md)

## 固件

`W260.hex` sha256 `abb2355340afa6865f5dc14f84c6831252639cfc654059edb81f19631e80447f`，协议 `0x0248`。

## 结构验证（test_kick260，15 case）

- 入口：`push` → 魔数校验，无泵调用；魔数失配走短分支进 stock 尾（`pop + b.w 0xe06d7c4`）
- 10 字节尾块 `hw_isr_kick` = `bl 0xe075880`（泵）+ `bl 0xe0753c0`（poke）+ `pop {r0-r6,pc}`——与原厂 SPI END 尾部（`0x0e06d810/14`）逐指令一致
- 5 个出口（state2、无事务、advance ×2、recovery failed）全部 `b.w` 尾块
- 有线/无线各 3 拍内 pump ≥12 次、**poke ≥12 次**（W259 为 0，这是本版核心修复）
- 原厂 TIMER130 尾部字节完好；SPI END IPR 恒 0x20；页 8 应答 schema `0x0248`

## 回归套件（全部通过）

| 套件 | 结果 |
| --- | --- |
| test260 | 全绿（phase 重建 180、发布序/lift/恢复、连续交付） |
| test_adaptive260 | 100 设置与中断用例 |
| test_lock260 | 180 相位重建用例 |
| test_rate260 | 12 组 A/B；W260 contention 档 sim_hz 8000.0 |
| test_wireless260 | 12 编译载荷 + 帧回放，sha 一致 |
| test_options260 | 310 UI 增益/门槛对 + 540 有线/中继组合 |
| test_kick260 | 15 case |
| budget260 | 各相位预算 ≤8% |
| model260 | 10 套件逐指令回放 |
| holdout260 | 新种子对照无回归 |
| verify260 | 更新器 SHA/manifest/驱动哈希 + 13 套件 A/B → summary.json |
| 驱动 | test_driver --w260、test_r1_w260.ps1（720 UI 往返）通过 |

## 哈希冻结

W253 `89347224…` · W254 `a915fc1c…` · W255 `d2486916…` · W256 `403e5e35…` · W257 `50e41c15…` · W258 `5a380848…` · W259 `2bed87d8…`（与已交付更新器一致）全部逐字节不变。

## 交付物

- 驱动 1.42：[OrcusH20Config-W260.exe](../../h20-driver/OrcusH20Config-W260.exe)（默认 exe 同哈希；W259 备份 `OrcusH20Config-Previous-W259.exe`）
- 更新器：[ORCUS-H20-W260-EDGE-LAB-MOUSE-ONLY.exe](../../release/W260-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W260-EDGE-LAB-MOUSE-ONLY.exe)

## 限制

- **未实机刷写**。本版是"W258 的 poke 节奏 + W259 的泵序"的组合，预期：卡顿回落到 W258 水平以下，同时读样不再被泵拖延（W258 的残余合并 delta 主因）。若快速运动下 counts 散布仍偏宽，下一轮排查读样跨拍（deadline 守卫/相位机）与 RF 重传占比。
- 离线 harness 在 `hw_deferred → stock TIMER130` 边界截断；tick 侧行为由字节级校验覆盖。
