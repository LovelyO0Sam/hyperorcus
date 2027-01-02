# W267 离线验证记录

[使用与回退](README.md) · [镜像](W267.hex) · [汇总与 SHA-256](summary.json)

镜像 SHA-256 `1c9ddd2aa9d9bfb1a76336c2340e0fa2ea6ea00905a381cb2dba3e0acfef1440`；配置器 1.49 SHA-256 与 `h20-driver/OrcusH20Config-W267.exe`、`OrcusH20Config.exe` 及发布目录一致；更新器 `ORCUS-H20-W267-EDGE-LAB-MOUSE-ONLY.exe` SHA-256 `b27a2e52ca8f410078cb8068888af704a584d0df811df028e7c296ab57b30797`。协议 `0x024F`。

## 8 kHz 送达与丢样修复

- `test267.py` 以实际 Thumb 指令逐拍注入 256 拍 SPI END 与 TIMER130 解码，有线/无线均 256/256 提交，辅助跳过 0；`07:42` 写入受奇偶限频（≤1 次/2 拍），单步变化不超过 6。
- 注入 2 拍 TIMER130 解码停滞时，有线/无线均 64/64 提交，队列深度归零；W266 在 byte1 bit7 为 0 时会丢弃备用槽样本，W267 保留并排空（`spare_status36` 两组通过）。
- `events.json` 24 组（正常/捕获延迟/捕获超时/回绕/临近回绕/偶发跨拍 × 有线无线）均 128/128 读取、0 丢拍。
- `budget267.json` 14 组发布前指令数 × 3 全部低于标称 CPU 周期预算。

## 帧锁定与既有选项

- 10 组合成帧时钟模型（独立 SOF/ACK、压力、长回放、突变、固定 U 对照）：`independent`、`stress24`、`stress40`、`nominal`、`long` 稳态空帧/多帧均为 0；瞬态组最大滑差 < 800 拍；固定 U 对照 70 空帧/70 多帧，说明控制环有效。
- 192 项原厂配方逐字节一致；W253–W266 全部历史镜像重建逐字节一致。
- 15 组泵/优先级/协议检查、524 拍 Crystal E1 回放（130 次 ACK、129 次接受）、540 组有线与无线 UI/寄存器往返、310 组增益与净分门槛、PowerShell UI 560–590 组与 720 组参数往返全部通过。

## 复核

```powershell
Push-Location ../../research/W267-LAB
python build267.py
python test267.py
python test_kick267.py
python test_wireless267.py
python test_options267.py
python verify267.py
Pop-Location
Push-Location h20-driver
python build_driver.py --w267
python test_driver.py --w267
powershell -NoProfile -File test_r1_w267.ps1
Pop-Location
```

未实机验证：无法证明真实主机 8 kHz 送达、逐帧曝光锁定或无线 delta 已消除；请以「采样 2 秒」的主机位移与单事件 Δ、以及 MousePlotter 的 Δt/Counts 分布对照 W266。
