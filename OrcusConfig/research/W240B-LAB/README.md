# W240B 修复版：W240 中断恢复热修复

**协议仍 0x0235，仅鼠标，Crystal 接收器无需更新。修复版尚未刷机、未实机验证。**

W240B 是 W240 的紧急修复版本，代码与修复后的 `../W240-LAB/W240.hex` 相同（SHA-256 相同）。它修复了已刷 W240 的一个严重问题：页 8 SET 成功保存 NVM 后，`cfg_set8` 用来保存 PRIMASK 的 r3 被原厂 `NVM_WRITE` 改成奇数 MRAM 地址，随后 `msr primask, r3` 把 PRIMASK 设为 1，**中断被禁用**。表现为 APPLY 后驱动报“应用后传感器配置或接管状态不符”或“诊断读取失败”，鼠标短时/较长时间不响应，之后才恢复。

## 修复内容

- `legacy_save` 的 push/pop 包含 r3，NVM 写调用不再破坏 `cfg_set8` 的 PRIMASK 副本。
- `cfg_set8` 在 legacy_save 路径使用 `push {r3,lr}` / `pop {r3,pc}`，保持 8 字节栈对齐；NVM 写失败改为 `cbnz r0,locked`，同样执行 `msr primask, r3`。
- `test240.py` 新增真实 stock NVM 路径断言：SET 后 PRIMASK=0，NVM 记录正确，arm 后仍为 0；legacy=4。

## 产物

| 文件 | SHA-256 |
|---|---|
| [W240B.hex](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/research/W240B-LAB/W240B.hex>) | `c35f08cf0aa3e131044699f65270c40cb1d205b91403e074eaf2dfe5c646039b` |
| [W240B 鼠标更新器](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/release/W240B-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240B-R1-NVM-LAB-MOUSE-ONLY.exe>) | `95ce4f445950da2fc5ae4a002e1b64bce48f431701d2ae9f691633a49b197434` |
| [驱动 1.24（不变）](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/h20-driver/OrcusH20Config-W240-1.24.exe>) | `90d79a81273223966489f2d5dd004ca566edc6b2db4b5f01fb42af8d1511a0f9` |

W240 更新器也已用修复后的 HEX 重建：`release/W240-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240-R1-NVM-LAB-MOUSE-ONLY.exe`，SHA-256 `bca69703343a73b655daab8c1aec8d0f2a8c072143d17e34f493bddff1b7a4f9`。**旧的 W240 更新器 `b497c69d…` 和旧 HEX `f5b091cd…` 是问题版本，请勿使用。**

## 使用

1. 关闭驱动，手动运行 W240B 更新器（只刷鼠标）。
2. 打开驱动 1.24，读取鼠标，确认 W240 / 0x0235。
3. 重新 APPLY 一次；设备会保存旧调节字并 arm。之后断电重启，固件在启动时从 `0x1A72E0` 载入旧调节字，在接管时写传感器寄存器。

修复版只通过了离线仿真（包括真实 stock NVM 路径的 PRIMASK 检查），**尚未在鼠标上实测**。旧 W240 的实机测试见 `../W240-LAB/RESULTS.md` 的热修复段。驱动 1.24 与 W240B 无需更新。

## 复现与测试

```powershell
cd ..\W240B-LAB
python -B build240b.py
cd ..\W240-LAB
python -B test240.py
python -B test_wireless240.py
```

W240B.hex 与 W240.hex 字节相同，因此 W240 的测试即覆盖 W240B 的代码。`test240.py` 的 `legacy=4` 中包含真实 NVM 写路径的 PRIMASK 断言。

详细原理、寄存器写序列、未验证边界见 [W240 README](../W240-LAB/README.md) 与 [W240 RESULTS](../W240-LAB/RESULTS.md)。

## 已知风险：偶发左右移动反向（2026-12-30 用户报告，尚未定位）

用户报告 W240 状态下有时传感器左右移动反向。**这不是 SensorLock 的正常现象，也不是接近 SensorLock 成功的证据**；正确的 SensorLock 只调整帧读取时序，不应改变 X/Y 符号。当前 W240/W240B 仍保留两项相关风险：

- `legacy_apply` 为代码空间**不检查旧调节逐项写寄存器的失败返回**。bank 切换或某个 WR 失败后，后续写可能落到错误 bank，足以破坏传感器配置。
- 当前 `highDpi=1` 会写 `0D:4F=0x00`。已知可靠资料只确认 `0x80` 为 Ripple/平滑关闭、`0x82` 为开启；`0x00`/`0x81` 是旧配置映射，实际效果尚未标定。

在定位修复前，请把 CPI Downshift、Set-down 平滑、死区、高 DPI 滤波恢复默认（尤其 highDpi=0 不写 0D:4F），或回退 W239/W238/原厂；不要继续用这些状态作为 SensorLock 进展的证据。另一可能是与更新中的帧竞争导致 X 数据撕裂，这同样属于时序故障，需用逐报告/原始帧数据区分，不能用“接近成功”解释。**此问题尚未修复。**

官方公开资料也确认了这是早期 SensorLock-alternative 的已知失效模式：tekkusai 2026-12-23 公告列出传感器卡死与 inverted cursor；XBAB 技术文章说明早期 SensorLock 在某些表面会让传感器完全停住，且帧时机控制与传感器模式切换不兼容。官方延迟证据是 XA25 有线 37 µs / Kunai 无线 80 µs（采帧到对应 USB 传输，XBAB 测量），详见 [SensorLock 公开资料与差距分析](../SENSORLOCK-REF-LAB/README.md)。
