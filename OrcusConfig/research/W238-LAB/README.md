# W238 参考重传锚点修复与诊断计数

**W238 已离线构建与测试，未刷写、未实机验证。** 实机基线是 W237（[W237 RESULTS](../W237-LAB/RESULTS.md)）；W238 不改控制器算法与既有已证伪路线，只修复参考重传锚点并增加只读诊断计数。协议 **0x0233**，仅鼠标固件，Crystal 接收器无需更新。

## 协议与页布局

65 B Feature；有线 target 0、长度 8；无线 target 2，GET 6/7/8 与 SET 9/10/15 长度 8，无线 SET 8 长度 16（`q[15:18]` 相位 0–124 µs、U 80–105、增益低 3 位与 N 合并字节）。A3 先判拒绝；无线成功可能为 2，另有 A0/A1。页 8 与页 6 沿用 W237（见 [W237 README](../W237-LAB/README.md)）。

W238 页 7（12 个小端 u32）：

| 字 | 含义 |
|---|---|
| w0 | 重传忽略累计（ACK 同序号/同来源，短或长） |
| w1 | 读数 |
| w2 | 参考节奏拒绝累计（重建间隔不在 500×n ±120 µs） |
| w3 | 最近原始事件/到达时间（HW+0x14） |
| w4 | 参考时间（HW+0x18） |
| w5 | 序号、来源（1 USB / 2 RF）、待消费来源、最近 END 相位 |
| w6 | mode 3 下全空读累计（门禁通过、无抬起；含 4 拍活动窗口之后） |
| w7 | 最近节奏拒绝残差，有符号 µs（重建间隔 − 125×序号步长） |
| w8 | 已接受参考累计 |
| w9–w11 | 保持 W237 原字段（HW+0x68 / 0x78 / 0x7C） |

诊断 RAM 位于 `0x23024080`（stock RAM 结束 `0x230239A8` 之上）；启动清零 `0x23024000–0x2302409F`，计数自启动累计（不在 arm 时清零）。W238 无线中继 GET 仅页 6/7/8（为代码池去掉了 target 2 GET 页 4；本地 GET 4/5 仍保留）。SET 不变。

## 改动

- ACK 同序号/同来源参考（无论原始间隔 <250 µs 还是更长）在更新锚点前忽略，计数到 w0；不让长重传污染 HW+0x20/0x24/0x36。W237 短重传忽略行为保留。
- 页 7 新增 w0/w2/w6/w7 诊断；控制器空读分支增加全空读计数；其余控制逻辑不变。

## 操作

1. 用户手动刷写 `../../release/W238-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W238-R1-LAB-MOUSE-ONLY.exe`（不自动刷写）。保留 W237、Previous、Recovery、原厂 1.10。切换无线时拔掉鼠标 USB 线；若仍有线接口，接收器页 7/8 只回 A4。
2. 驱动 1.20（`../../h20-driver/OrcusH20Config.exe` 或 `OrcusH20Config-W238.exe`）支持 0x0233；SensorLock 页采样后会显示“W238 诊断：重传忽略 / 节拍拒绝 / 全空读 / 残差”。`live_read238.ps1` 为对应只读采样。
3. 只读采集：`../W237-LAB/rf237.py 4` 或 `../W237-LAB/rf237.py 43 --wait-motion 20`（已支持 0x0233 与页 7 新字段）；`../W237-LAB/analyze_rf.py` 输出 `diag238`。保持持续画圈，静止时无新参考。
4. 不调用接收器频表 SET、恢复出厂或清除配置。

## 复现与测试

```powershell
python -B build238.py
python -B test238.py
python -B test_wireless238.py
# 驱动目录
python -B test_driver.py --w238
powershell -NoProfile -File test_r1.ps1
```

- W238.hex SHA-256 `0914de0d8ea0253dbbec1a0df3d258aff90587294fa83c8e44ef629014ab1012`。
- 更新器 SHA-256 `43d708e5c9a013bd45f338106b27133f8ff276aa9be89c730965a45940445a26`；`packed_sha256` 一致、`stock_layout_equal=true`。
- 驱动 1.20 SHA-256 `54cecf780691746a1d782914beef94753466d01dd409667591c8f67f095885d1`（`OrcusH20Config-W238.exe` 与 `OrcusH20Config.exe` 同版）；1.19 保留 `OrcusH20Config-W237.exe` 与 `OrcusH20Config-Previous-21831334.exe`。

## 未验证与回退

W238 未上机。仍需验证：0x0233 无线 GET/SET/arm/恢复、参考覆盖是否改善、重传/节奏拒绝/残差与全空读是否解释 W237 的缺口、稳态运动命中 ≥99.9%、零多帧/零丢帧、真实帧龄 10–20 µs、Raw Input 约 8 kHz、USB 迟到、N=40/64 对照和长时间稳定性。若出现停顿、接管异常或光标不动，停止实验；必要时断电重连，仍可枚举时手动刷回 W237 或原厂。W238 不能替代 SensorLock 判据，也不宣称已实现 SensorLock。
