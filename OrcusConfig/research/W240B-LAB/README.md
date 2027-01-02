# W240B 修复版：W240 中断恢复热修复 + legacy 写校验

**协议仍 0x0235，仅鼠标，Crystal 接收器无需更新。修复版尚未刷机、未实机验证。**

W240B 是 W240 的紧急修复版本，代码与修复后的 `../W240-LAB/W240.hex` 相同（SHA-256 相同）。它包含两轮修复：

1. **PRIMASK 修复（首轮）**：已刷 W240 在页 8 SET 成功保存 NVM 后，`cfg_set8` 用来保存 PRIMASK 的 r3 被原厂 `NVM_WRITE` 改成奇数 MRAM 地址，随后 `msr primask, r3` 把 PRIMASK 设为 1，**中断被禁用**。表现为 APPLY 后驱动报“应用后传感器配置或接管状态不符”或“诊断读取失败”，鼠标短时/较长时间不响应，之后才恢复。
2. **legacy 写校验修复（第二轮，2026-12-30 晚）**：`legacy_apply` 原先对死区/高 DPI 的内联寄存器写、bank 切换和最终恢复 bank 7 完全不检查返回值，`run_tab` 表写失败也被忽略。仿真注入 (7f,13) 传输失败后，(0D:4F) 落在 bank 6——这正是“偶发左右反向”的头号嫌疑。修复后：每个 bank 切换、每个 `run_tab` 表写对、最终 bank 7 恢复都检查返回值；任何一笔失败 → 恢复 bank 0（stock mode-0 resting bank，与 stop 路径一致）并返回 0，`hw_sync_enter` 报 `first_failed (0x12)`，驱动显示“接管失败或状态不确定”，不会带着半写配置接管。数据值写（06:6B、0D:4F、00:47）仍不检查以适配已验证代码池预算；失败只跳过该值，且前面是已检查的 bank 切换，不存在跨 bank 写。配套压缩了 `legacy_load/save`（半字读写 + 0x5AA5 字异或校验，字节净减）为检查腾出代码池空间，并新增 `test240.legacy_guards=7` 故障注入用例锁定语义。

## 修复内容

- `legacy_save` 的 push/pop 包含 r3，NVM 写调用不再破坏 `cfg_set8` 的 PRIMASK 副本。
- `cfg_set8` 在 legacy_save 路径使用 `push {r3,lr}` / `pop {r3,pc}`，保持 8 字节栈对齐；NVM 写失败改为 `cbnz r0,locked`，同样执行 `msr primask, r3`。
- `test240.py` 新增真实 stock NVM 路径断言：SET 后 PRIMASK=0，NVM 记录正确，arm 后仍为 0；legacy=4。

## 产物

| 文件 | SHA-256 |
|---|---|
| [W240B.hex](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/research/W240B-LAB/W240B.hex>) | `21997f2b4568d879945b24b38a832076a0a8fea8b5521a08c0adb3fbfbc7f58d` |
| [W240B 鼠标更新器](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/release/W240B-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240B-R1-NVM-LAB-MOUSE-ONLY.exe>) | `a57384339d2dd17cb9e4851b54351add23ddff2991e6ca217dcd9e60a47612a8` |
| [驱动 1.24（不变）](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/h20-driver/OrcusH20Config-W240-1.24.exe>) | `90d79a81273223966489f2d5dd004ca566edc6b2db4b5f01fb42af8d1511a0f9` |

W240 更新器也已用同一修复后的 HEX 重建（每次重建 salt/IV 不同，EXE 哈希随构建变化，载荷 HEX 一致）：`release/W240-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240-R1-NVM-LAB-MOUSE-ONLY.exe`，SHA-256 `c8af5bcc40439e47b4cf8c6be0a62fee1882f46d405c6f39108f46ca853e69a7`。**旧 W240B 更新器 `95ce4f44…`、旧 W240 更新器 `bca69703…`/`b497c69d…` 和旧 HEX `c35f08cf…`/`f5b091cd…` 不含写校验修复，请使用本表新哈希的产物。**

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

W240B.hex 与 W240.hex 字节相同，因此 W240 的测试即覆盖 W240B 的代码。`test240.py` 的 `legacy=4` 中包含真实 NVM 写路径的 PRIMASK 断言，`legacy_guards=7` 覆盖 bank 切换/表写/恢复失败的中止与部分应用语义。

详细原理、寄存器写序列、未验证边界见 [W240 README](../W240-LAB/README.md) 与 [W240 RESULTS](../W240-LAB/RESULTS.md)。

## 已知风险：偶发左右移动反向（2026-12-30 用户报告，部分嫌疑已修复）

用户报告 W240 状态下有时传感器左右移动反向。**这不是 SensorLock 的正常现象，也不是接近 SensorLock 成功的证据**；正确的 SensorLock 只调整帧读取时序，不应改变 X/Y 符号。相关风险现状：

- ~~`legacy_apply` 不检查旧调节逐项写寄存器的失败返回~~ **已修复（本轮）**：bank 切换/表写/最终恢复失败现在会中止接管并恢复 bank 0，不再留下错误 bank 或半写配置。若刷入本轮修复后反向消失，即坐实该路径是成因。
- 当前 `highDpi=1` 会写 `0D:4F=0x00`。已知可靠资料只确认 `0x80` 为 Ripple/平滑关闭、`0x82` 为开启；`0x00`/`0x81` 是旧配置映射，实际效果尚未标定。若刷入后反向仍存在，请把高 DPI 滤波设回“跟随 Ripple”再观察。

在定位修复前，请把 CPI Downshift、Set-down 平滑、死区、高 DPI 滤波恢复默认，或回退 W239/W238/原厂；不要继续用这些状态作为 SensorLock 进展的证据。另一可能是与更新中的帧竞争导致 X 数据撕裂，这同样属于时序故障，需用逐报告/原始帧数据区分，不能用“接近成功”解释。**反向是否已由本轮写校验修复，需刷机后确认。**

官方公开资料也确认了这是早期 SensorLock-alternative 的已知失效模式：tekkusai 2026-12-23 公告列出传感器卡死与 inverted cursor；XBAB 技术文章说明早期 SensorLock 在某些表面会让传感器完全停住，且帧时机控制与传感器模式切换不兼容。官方延迟证据是 XA25 有线 37 µs / Kunai 无线 80 µs（采帧到对应 USB 传输，XBAB 测量），详见 [SensorLock 公开资料与差距分析](../SENSORLOCK-REF-LAB/README.md)。
