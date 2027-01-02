# W241 结果：R1 接管时写入公开同步配置（离线）

日期：2026-12-30。**协议 0x0236，仅鼠标；Crystal 接收器无需更新。当前 W241 仅离线构建与测试，未刷写、未实机验证。**

## 目的：收敛回报间隙与无线质量

W237 的 43 s 无线窗口（`../W237-LAB/RESULTS.md`）显示：命中率 95.03%（W236 基线 99.689%）、每 5 s 段 223–948 个连续空读段（平均约 10 拍 ≈ 1.25 ms）。空读段期间 R1 的发布门（`RX[2]&0xF7==0xB7`）不放行 → 主机回报流出现同长度间隙。机理：PAW3955 在运动微停顿后进入 rest 跳帧，帧更新间隔从 50–55 µs 拉长到 100 µs 以上，8 kHz 五相读大量命中“重复帧”。

## 方案：同步配置接管帧率（W234C 实机已验证的寄存器组合）

W241 在 R1 接管（arm）时写入 **W233/W234C 已实机验证的同步配置**（`../SENSORLOCK-REF-LAB/README.md` 第 7 节、W234C 实测帧更新中位 105→50 µs）：

- `0D:48=FC`（关闭内置 MotionSync）
- `06:53=03`、`06:62=03`、`06:6D=8F`、`06:6E=70`
- `07:42=0x19`（stock 表值，与公开设计一致）
- `07:40=40`（释放态，保持每拍可读到新帧）

写入完成后，帧更新间隔约为拍长的一半，rest 跳帧不再把 8 kHz 读打到重复帧上；五相事务结构保持不变（每拍一次 7 字节 Bank 7 读），风险远小于改成 07:40 两写一读的完整帧触发路线。

**动态 U 控制器退役**：同步配置直接把帧率压进读窗口，W236 控制器的 U 微调（80–105）不再有意义。W241 的 U 是驱动写入的静态值（页 8 `[15]`），相位机简化为**单事务循环**（每拍 phase 0 读 → advance → phase 0）。hit/miss 计数移入 `hw_isr_p3`（HW+68 未命中 / HW+72 发布，语义不变）。这同时把 ISR 每拍的处理量减到最小。

## 每拍行为（离线仿真确认）

- 发布门不变：`RX[2]&0xF7==0xB7` 发布、否则计未命中。241 下帧更新≈50 µs，重复帧概率大幅下降（待实机确认）。
- 相位机：正常拍恒返回 phase 0；长度错（非 7 字节 RX/TX）→ recovery（HW+1=5、rec+1、事件记录）→ phase 5（tx+28 的 2 字节恢复读）→ 回 phase 0。
- arm 序列：同步表 12 笔检查写（`127,13 → 72,252 → 127,6 → 83,3 → 98,3 → 109,143 → 110,112 → 127,7 → 66,25 → 127,0 → 127,7 → 64,64`）→ `legacy_apply`（W240B 的全量检查版）。任何一笔失败走 `hw_se_fail`：bank 0 + stock replay + 0x14；首对失败 0x12；恢复自身 (127,0) 失败 0x15。
- legacy 旧调节字（W239/W240 的 5 字节 SET、NVM 持久化 0x1A72E0）完整保留。

## 测试（全绿）

`python -B test241.py`（exit 0）：

| 项 | 值 | 说明 |
|---|---:|---|
| recipe_equal | 7 | stock 配方不变 |
| auto_start | 8 | 自动接管 12 笔同步写 |
| controller | 270 | 无控制器发布流 + stop 回滚 |
| motion_gate | 1 | 发布门/hit/miss 计数 |
| watchdog | 1 | 241 单事务路径 |
| register_guards | 27 | 27 处寄存器防篡改 |
| repeated_stop | 50 | 反复启停 |
| takeover | 6 | 失败回滚（0x12/0x14） |
| wrap_stats | 8 | CC2 粘滞在单事务下的语义 |
| route_order | 3 | 每 END 单 CC、DMA 先于 CC |
| realign | 2 | bad length → phase 5 → 回 0 |
| diagnostics | 2 | 页 2–7 拒绝、页 8=0x0236 |
| factory_equal | 192 | 原厂行为逐字节不变 |
| ordinary | 768 | stock 输入管线不变 |
| hw_pages | 9 | 页面白名单 |
| bench | 6 | arm 后寄存器/DMA/CC 断言 |
| boot_init | 2 | 启动钩子 |
| real_pipeline | 4 | 端到端 4 拍 |
| legacy | 4 | 旧调节字 SET/NVM/断电恢复/PRIMASK |
| legacy_guards | 9 | 同步表/legacy 故障注入（0x12/0x14/0x15/良性跳过） |

`python -B test_wireless241.py`（exit 0）：12 组界面 R1 载荷（schema 560–566）经中继、5 字节旧调节载荷、524 拍/送达 130/接受 129、页 8 w11 回读；页 2–7 拒绝。`rf237.py` 接受 0x0236。

驱动：`python -B build_driver.py --w241`（rc 0）；`python -B test_driver.py --w241` 通过；`test_r1_w241.ps1` 14 组 UI 用例（schema 560–566，含 W241）通过；旧 W240 驱动 `test_r1.ps1` 回归通过。

W240 回归：`test240.py` / `test_wireless240.py` 全过，W240.hex 哈希不变 `21997f2b…`。

## 产物

| 文件 | SHA-256 |
|---|---|
| [W241.hex](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/research/W241-LAB/W241.hex>) | `82d0e5739ae3dc55363dc229283dbcfdd0260d53b04353bbb6b7f58fd3970564` |
| [W241 鼠标更新器](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/release/W241-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W241-R1-SYNC-LAB-MOUSE-ONLY.exe>) | `e700482075d25b1809ae75368790f4039a268138f9da4bb502d3a4cbab15cf36` |
| [驱动 W241（1.24 内核 + 0x0236 支持）](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/release/H20-DRIVER-ENDGAME-UI/OrcusH20Config-W241.exe>) | `6a4b51bf26099713868924420e6f9fab7f0fc1a30b72471843f3639de73cd687` |

W240 更新器/W240B 更新器/驱动 1.24 不变（协议 0x0235 系）。

## 驱动变更（兼容 560–566）

- `SensorCfg.IsR1` 扩到 0x0236；R1Name 自动显示 W241；SensorLock 页头 W235–W241。
- 旧调节四项在 0x0234+ 行为不变（W241 同样持久化 NVM）。
- 其余逻辑（无线 SET 16 字节、页 8 规范化、MeasureR1）由 `>=0x235` 分支自动覆盖。

## 预期实机效果与验证步骤

1. 刷 W241 更新器 → 驱动 W241 → 读数确认 0x0236。
2. 有线 8K APPLY：SensorLock 页应显示 SPI 接管中；采样 2 秒观察命中率（期望 ≥99%，对比 W240 的重复帧损失）。
3. 无线（拔线保接收器）：`rf237.py 4` 确认 src=2、accepted 递增；43 s 窗口对比 W237 的 95.03% 命中与连续空读段（期望段数大幅下降）。
4. 若命中仍低：检查同步寄存器是否被原厂重放覆盖（页 8 之外无诊断页，需回退 W238 看诊断计数）。

## 未验证与边界

- **未刷写、未实机验证**：同步配置在接管态的实际帧更新间隔、命中率提升、无线参考覆盖提升都待上机；W234C 的 50 µs 是探针测量，非接管态。
- 动态 U 退役后 U 固定为驱动写入值；若同步配置与某些表面/模式冲突（tekkusai 公告的 stall/反向模式），回退路径为 W240B/W239/W238/原厂 1.10。
- 241 无页 7 诊断（与 240 一致）；controller/boost 移除后页 8 w8 的 U/strong_run/boost 字段只反映静态 U。
- 07:40 两写一读的完整帧触发（公开设计的 p1/p2 硬件定时路线）仍是不做的后续方向；241 不是 SensorLock，只是把每报告帧数拉向 1 的中间步骤。
