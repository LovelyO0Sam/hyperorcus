# W238 离线结果（未刷写、未实机验证）

## 背景

W237 无线实机窗口（[W237 RESULTS](../W237-LAB/RESULTS.md)）页 8 读 344,621、错误 0、命中 95.03%、活动覆盖 97.93%，页 7 参考覆盖 87.04%，END 相位中位 22 µs。早段低命中伴随大量连续空读（连续空读段 223–948/5 s），晚段命中 98.6%–99.3%、连续空读段 0–41；U 始终 90、积分未饱和。该结果未达 SensorLock，也不能把命中差异归因于固件。但审查发现两个可落地问题：

1. `phase210.ref208` 在 corrected 模式下先更新参考锚点（HW+0x20 原始到达、HW+0x24 重建时间、HW+0x36 序号/来源），再判断重复/节奏。W237 只忽略**原始间隔 <250 µs** 的同序号重传；**较长同序号重传会先移动锚点再被拒绝**，可能连带拒绝后续正常参考，直接损失参考覆盖。
2. W237 关闭了页 6 的参考拒绝计数，且命中统计在连续空读 4 拍后停止记 miss；无法解释 87% 参考覆盖，也无法看全量空读。

## W238 改动（协议 0x0233，仅鼠标）

1. **重传锚点修复**：ACK 来源下，任何同序号且同来源的参考（无论原始到达间隔多长）在更新锚点前直接忽略，只计数；不再改写 HW+0x20/0x24/0x36。W237 的短重传忽略行为保留。
   - 若长时间静止后序号恰好回绕到与上次相同的值，该参考会按重传忽略；下一个不同序号参考若间隔不符会重新 seed，再下一个恢复接受，不会永久卡死。
2. **新增只读诊断计数**（自由 RAM `0x23024080`，位于 stock RAM 结束 `0x230239A8` 之上；启动清零 0x23024000–0x2302409F）：
   - RD+0x00：重传忽略累计（同序号 ACK，短或长）；
   - RD+0x04：参考节奏拒绝累计（重建间隔不在 500*n ±120 µs）；
   - RD+0x18：mode 3 下所有空读累计（门禁通过、无抬起；包括 4 拍活动窗口之后）；
   - RD+0x1c：最近一次节奏拒绝的残差（s32，µs，= 重建间隔 − 125×序号步长）。
   - 计数自启动累计；因代码池极紧，未在每次 arm 时清零（W237 的页 6/8 运行计数仍在 arm 时清零）。
3. **控制器算法不变**：只在现有空读分支插入全空读计数，U/Q15 门控、强位移门槛、运动门控均沿用 W236/W237；未改 `07:40`、双读、整帧重启等已证伪路线。
4. **页 7（W238）新布局**：w0 重传忽略、w1 读数、w2 节奏拒绝、w3 原始事件时间、w4 参考时间、w5 序号/来源/待消费/最近 END 相位、w6 全空读、w7 残差（s32）、w8 已接受参考、w9–w11 保持原字段。页 6 与 W237 相同。无线中继 GET 仅支持页 6/7/8（W238 去掉了 target 2 GET 页 4 以放下代码池；本地 GET 4/5 仍保留）。SET 8/9/10/15 不变（SET 8 仍要求长度 16）。
5. 新增只读工具识别：`rf237.py` 接受 0x0233，`parse7`/snapshot 读取 W238 新字段；`analyze_rf.py` 主窗口接受 0x0232/0x0233 并输出 `diag238`（retx/cadence/all_empty/residual）。

## 产物

- W238.hex SHA-256 `0914de0d8ea0253dbbec1a0df3d258aff90587294fa83c8e44ef629014ab1012`（`build238.py` 可复现）。
- 鼠标更新器：`../../release/W238-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W238-R1-LAB-MOUSE-ONLY.exe`，SHA-256 `43d708e5c9a013bd45f338106b27133f8ff276aa9be89c730965a45940445a26`。`manifest.json` 中 `packed_sha256` 等于 HEX SHA-256，`stock_layout_equal=true`。**未运行更新器。**
- 驱动 1.20：`../../h20-driver/OrcusH20Config-W238.exe` 与 `OrcusH20Config.exe` 同为 SHA-256 `54cecf780691746a1d782914beef94753466d01dd409667591c8f67f095885d1`；1.19 保留为 `OrcusH20Config-W237.exe` 与 `OrcusH20Config-Previous-21831334.exe`。已同步到 `../../release/H20-DRIVER-ENDGAME-UI/`。
- 校验清单：`evidence/verified.json`。

## 离线验证

- `python -B build238.py`：W238.hex SHA 如上。
- `python -B test238.py`：通过。`recipe_equal=7, auto_start=8, controller=270, motion_gate=4, watchdog=1, register_guards=27, repeated_stop=50, takeover=6, wrap_stats=8, route_order=5, realign=9, diagnostics=5, factory_equal=192, ordinary=768, hard_recovery=16, bench_guard=1, hw_pages=3, reinit_cmd=2, bench=6, boot_init=2, random_state_fallback=2, hw_feed=7, real_pipeline=4, sync_fail=1, ref_diag=6`。`ref_diag` 覆盖：首次 ACK 仅建立基准、第二次发布、长同序号重传不移动锚点且计数、下一正常参考仍通过、节奏拒绝计数与 −200 µs 残差、页 7 字映射、6 次空读全部计入全空读。
- `python -B test_wireless238.py`：12 组驱动 1.20 编译载荷经中继裁剪进入真实 Thumb；R45 ACK 构造器 524 拍，送达 130 组，接受 129，**重传忽略 130、节奏拒绝 0**。
- 旧版本未受影响：`build237.py` 仍为 `dc79f934…`，`build236.py` 仍为 `c9200cb3…`；`test237.py`、`test_wireless237.py` 通过；`W236-LAB/regression236.py` 通过；`W235-LAB/test235.py` 通过；`W225-LAB/rx/test45.py` 通过。
- 驱动：`test_driver.py --w238` 通过；`test_r1.ps1` 通过 8 组 R1 UI 用例（含 0x0233）。`OrcusH20Config-W237.exe` 仍在，旧版 1.19 备份未覆盖。

## 判读与未验证

W238 只修复了参考重传锚点处理并增加诊断计数；**没有证明、也不宣称实现 SensorLock**。仍需上机验证：

- W238 刷写后协议 0x0233、mode 3、无线页 8 GET/SET/arm/恢复。
- W238 无线 43 s 运动窗口：参考覆盖是否改善、重传忽略/节奏拒绝/残差是否解释缺失参考、全空读与 hit/miss 的差。
- 稳态运动下命中 ≥99.9%、零多帧/零丢帧、真实帧龄 10–20 µs、主机 Raw Input 约 8 kHz、USB 迟到接近 0。
- 运动中驱动 2 s 采样、N=40/64 交替对照、长时间稳定性。

## 上机（由用户手动）

仅由用户手动运行 `../../release/W238-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W238-R1-LAB-MOUSE-ONLY.exe`；不自动刷写。保留 W237/Previous/Recovery/原厂 1.10。切换无线时拔掉鼠标 USB 线；若仍出现有线接口，接收器中继会返回 A4。刷后先只读确认协议 0x0233、mode 3、20/90/1/40，再用驱动 1.20 采样。若异常或无法恢复，断电重连并回退 W237 或原厂。
