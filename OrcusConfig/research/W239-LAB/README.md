# W239 R1 下恢复高级传感器调节

**已离线构建与测试，未刷写、未实机验证。** 协议 **0x0234**，仅鼠标，Crystal 接收器无需更新。

## 目的

恢复 W235–W238（R1）下被禁用的 Advanced Sensor 控件：CPI Downshift、Set-down 平滑、停后抗抖/死区、高 DPI 滤波。方法是在 R1 页 8 SET 的 3 字节后追加 2 字节旧调节字，arm 时写入对应传感器寄存器。保留 W236 控制器、W237 参考处理与 W238 重传锚点修复；**不包含 W238 的页 7 参考/空读诊断计数**（为代码池腾空间），并且去掉 GET 页 2/3/4/5。

## 协议

65 B Feature；有线 target 0 长度 8，无线 target 2，GET 6/7/8 与 SET 9/10/15 长度 8，无线 SET 8 长度 16（前 3 字节相位/U/增益+门槛，后 2 字节旧调节字；其余尾零由中继裁剪规则保留）。A3 先判拒绝；无线成功可能为 2，另有 A0/A1。

旧调节字：

- byte 3 `legacyFlags`：bits 2–3 CPI downshift（0 默认 / 1 修复 / 2 禁用）；bit 5 Set-down 平滑；bits 6–7 死区（0 默认 / 1=0x00 / 2、3=0x3F）。
- byte 4 `highDpi`：0 跟随 Ripple / 1 关闭 / 2 低 / 3 中 / 4 高。

页 7（W239）：w0–w8 沿用 W237 字段（w0 mode/status、w1 读数、w2 HW+8、w3 原始事件、w4 参考时间、w5 序号/来源/待消费/END 相位、w6 连续空读、w7 合格空读、w8 已接受参考），**w9 = 旧调节字（低字节 flags，高字节 highDpi）**，w10/w11 原有字段。页 8 与页 6 与 W237 相同。

## arm 时寄存器写

仅当旧调节字非零时执行，任一 WR 返回失败则 arm 返回拒绝（HW+3=0x12）：

- Downshift 修复：07F→0；00:4E=03、00:4F=1F、00:51=03、00:52=1F。
- Downshift 禁用：07F→5；05:44=45。
- Set-down 平滑：07F→12；0C:4D=02；07F→24；18:54=02。
- 死区：07F→6；06:6B=00（1）或 3F（2/3）。
- 高 DPI 滤波（1–4）：07F→13；0D:4F=00/80/81/82；07F→0；00:47=01。
- 结束恢复 bank 7。旧调节字为 0 时跳过全部写入。

**注意**：只检查 WR 调用返回，不逐项读回寄存器值；实际效果未实机验证。固定传感器 FPS（ForceFPS）未恢复，因其写 06:53/06:62/07:42，会与 R1 的 U 调节冲突。

## 操作

1. 用户手动运行 `../../release/W239-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W239-R1-LAB-MOUSE-ONLY.exe`。保留 W238、W237、Previous、Recovery、原厂 1.10。
2. 使用驱动 1.23：`../../h20-driver/OrcusH20Config-W239-1.23.exe`（发布目录 `release/H20-DRIVER-ENDGAME-UI/OrcusH20Config.exe` 与 `OrcusH20Config-W239.exe` 同为 1.23）。1.22 修复 APPLY 后旧调节字误报“应用后传感器配置或接管状态不符”；1.23 增加驱动侧持久化：APPLY 成功后记住相位/U/增益/门槛/旧调节字/高DPI，下次连接 W239 自动重新写入并接管。**旧调节字固件本身仍为 RAM（boot 清零），需驱动运行才能自动恢复**；未运行驱动直接开机为默认值。
3. 读取后，Advanced Sensor 页的 CPI Downshift、Set-down 平滑、停后抗抖/死区、高 DPI 滤波在 W239 下可编辑；Ripple Control 仍走原厂 profile。点击 APPLY 后驱动经 R1 5 字节载荷写入并在 Stop/Arm 时应用；SensorLock 页会显示旧调节字。ForceFPS、B/C 组、有线采样/8K 同周期实验在 R1 下仍禁用。
4. 只读确认：`../W237-LAB/rf237.py 4`（接受 0x0234）与驱动 `live_read239.ps1`。

## 复现与测试

```powershell
python -B build239.py
python -B test239.py
python -B test_wireless239.py
# 驱动目录
python -B build_driver.py --w239
python -B test_driver.py --w239
powershell -NoProfile -File test_r1.ps1
```

- W239.hex SHA-256 `d74e89c79fb44b89a6c27b0a46c79eea6f91c3a632d064f528aae9a58f1e4241`。
- 更新器 SHA-256 `ee536dc02da6dde0472d32c1d50ccd9127c07c3ec07a78e6c1b1c924beb1dfed`。
- 驱动 1.23 SHA-256 `c2dcf9b52be0a5d9925c16e05e77b7f01dec6342c0acf8afea2caf7cfcfbf447`（1.22 为 `8fc255b5…`，1.21 为 `764d4f6b…`）。
- `test239.py`：legacy=2（旧调节写寄存器 + 默认零跳过）；`test_wireless239.py`：5 字节旧调节载荷经中继、页 7 w9 回读；`test_r1.ps1`：10 组 R1 UI 用例。

## 未验证与回退

未上机：旧调节实际效果、无线 5 字节载荷经真实 Crystal 中继、与 R1 运动交互、长期稳定性。W239 去掉了 GET 页 2/3/4/5 和 W238 诊断计数；需要这些诊断请回退 W238。仍未证明 SensorLock。异常时停止实验，断电重连，可手动回退 W238/W237/原厂。
