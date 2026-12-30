# Endgame Gear EL1 固件：可解析的封装与不可解析的密文

日期：2026-12-26。范围：公开官方 EL1 固件升级器、已提取的 `FWFILE` 资源、公开第三方实机读回证据和静态分析。
**没有运行升级器、没有连接/刷写鼠标、没有绕过任何校验或密钥保护。**

## 结论

**能解析外层容器和资源映射；不能从公开材料还原出可反汇编的 EL1 固件。**

- 官方 EL1 固件升级器 1.03 含 6 个 `FWFILE` 资源，每个 66,560 B = 65×1024 B。升级器实际装载/发送的是 **资源 143**；其 SHA-256 为 `5d6c46cbcc91fb5519228973782d40396d0bb5aa4686b56ae9cfd01a980189fb`。
- 资源 143 的页结构是 **页 0–31（32 页）逐页不同，页 32–63 是同一个 1024 B 页重复 32 次，页 64 又是独立页**。全部页熵约 7.77–7.84 bit/B；没有明文头、代码或可读资源。
- 升级器在 PC 端只取资源、计算 32 位累加校验、按块经 HID 发给设备；导入表中没有加密/解压/哈希库，PC 端**没有解密或解压 EL1 固件**。
- 独立第三方 `daohhuynh/egg-mouse` 对同代 OP1 8k v2 的实机研究显示：用 bootloader 读回应用区，65 块中 64 块与官方 `FWFILE` **逐字节一致**，最后一块也只是被运行时改写，熵仍在 7.80 bit/B 左右。也就是说，**即使有设备读回，拿到的也是同一份密文/封装，并不是可执行明文**。
- 因此无法对 EL1 做指令级反编译，也不能从该固件确认/否认 SensorLock 相关实现。公开 OpenMouse EL1 协议支持只是**配置工具**的 HID 协议，不是固件代码。

## 1. 官方升级器与来源

从官方英国产品页 [EL1 Gaming Mouse – Black](https://www.endgamegear.co.uk/en-gb/el1-gaming-mouse-black/PER-EGG-09433.html) 的下载项取得：

- 官方 ZIP：`Endgame_Gear_EL1_Firmware_Updater_1.03.zip`，1,166,109 B，SHA-256 `63ba2f13a6b8f9d53b8fa9cfba88d5b3e9d667844ae5eed50859c19f1d1cebd8`。
- ZIP 内 `Endgame Gear EL1 Firmware Updater 1.03.exe`：2,500,608 B，SHA-256 `8dfdb2ffaf6b792cb693ed624b2bb6269fac092210171ab9b7f95856b1f8235b`；与之前本地分析的 EL1 1.03 完全一致。
- `Changelog.txt` 注明：1.02 以减少运动延迟和报告间隔抖动为目的，加入“使传感器 SPI 读取与 USB Start-of-Frame (SOF) token 同步”；1.03 修复关闭 Max Sensor FPS 后滚轮无响应。注意：**USB SOF 对齐读取并不是锁定传感器曝光帧的 SensorLock**，官方变更说明也没有声称 EL1 支持 SensorLock。

`FWFILE` 资源 143 由升级器 `0x0040433e` 处的 `push 0x8f` / `FindResourceW(..., L"FWFILE")` 选择；此前报告已核对 EL1 1.03 调用链。PC 端只把资源逐字节复制到发送缓冲并计算校验和。

## 2. 外层结构审计（EL1 1.03）

新增工具：[el1_fwfile_audit.py](el1_fwfile_audit.py)，结果：[el1-fwfile-audit-20261226.json](measurements/el1-fwfile-audit-20261226.json)。输入为 EL1 1.03 的六个 `FWFILE` 资源，未调用设备或升级器。

| FWFILE id | SHA-256（前 16） | 不同页数 | 最高频重复页次数 | 重复页位置 | 页 0–63 中非填入页数 |
|---:|---|---:|---:|---|---:|
| 133 | `09ba52978e0b72a4` | 31 | 35 | 29–63 连续 | 29 |
| 135 | `4fb2c174736683e6` | 31 | 35 | 29–63 连续 | 29 |
| 137 | `9cf31ca802ae2864` | 31 | 35 | 29–63 连续 | 29 |
| 140 | `0e3e299558d94aec` | 31 | 35 | 29–63 连续 | 29 |
| 142 | `8dbf143e1363159d` | 31 | 35 | 29–63 连续 | 29 |
| **143** | **`5d6c46cbcc91fb55`** | **34** | **32** | **32–63 连续** | **32** |

- 每个资源 65 页、每页 1024 B；页 64 都是独立页，长度正好 0x10400。
- 全部页的熵在 7.757–7.855 bit/B 之间；整包熵 7.94–7.96。没有低熵明文页。
- 不同资源 ID 之间没有任何 1024 B 页共享；同一资源内重复页只出现在上述填充区，说明变换不依赖页在文件中的位置，或是按单一资源键重复产生相同页。该结构也存在于同代 OP1 8k v2 升级器，并在 `daohhuynh/egg-mouse` 中被独立记录为“位置无关、确定的按页变换”。
- 资源 143 的“32 页实内容 + 32 页重复填充 + 1 页独立页”与旧资源 133/135/137/140/142 的“29 + 35 + 1”不同；143 是 EL1 1.03 实际使用的更大固件镜像。

这最多说明真实的 firmware 载荷约 32 KiB（外加上下文页 64），填充区重复；它**不给出任何明文指令**，也不能据重复页断定具体的密码模式、密钥或压缩算法。

## 3. 为什么“设备读回”也解决不了

第三方的 [egg-mouse 研究](https://github.com/daohhuynh/egg-mouse)（克隆版本提交 `9f77b098…`）针对 **OP1 8k v2**（同为 Endgame Gear、Nuvoton M483）做了实机实验：

- README 说明其 `egg-flash` 在真实硬件上完成 65 块固件写入/校验，设备回到应用模式；它也实现了 `A0 07` 从 bootloader 读回固件。
- `notes/prediction-read-firmware.md` 记录：两次读回逐字节一致，**64/65 块与官方 `FWFILE/140` 完全一致**，仅设备运行时改写的最后一块 `0x74` 不同；所有块熵约 7.76–7.84 bit/B。
- `notes/updater-protocol.md` §8 独立确认 `FWFILE` 是位置无关的确定性按页变换；设备端解密，PC 从不处理明文。

这是对同厂商/同 MCU 的相近固件更新机制的独立实机证据，不是 EL1 1.03 的直接实机验证；但它足以说明，**“从设备把 flash 读出来”通常只会得到同样的密文镜像**，并不能恢复源码。必须取得真正的解密后应用区或芯片调试访问，不能靠当前公开读回命令。

## 4. 公开社区能解析到哪一层

OpenMouse 的 [EL1 支持 PR #392](https://github.com/OpenMouse-Project/mouse-protocol/pull/392) 静态逆向的是 `EL1 Configuration Tool v1.01` 的 USB 配置协议：VID `0x3367` / PID `0x1988`、CPI、轮询率、LOD、Downshift/Smoothing Tuning、传感器角度等。它不是固件镜像，也不含固件代码或解密密钥。该协议资料对控制面板/寄存器研究有用，但不能用于“反编译固件”。

## 5. 是否可能继续解析

在**公开资料 + 静态文件**范围内，已经没有可继续推进的合法解包入口：

- 寻找 EL1/OP1 的全部官方发布物与历史升级器后，`FWFILE` 始终是同样的加密封装（OP1 8k v2 的 1.04–1.10 也如此）；没有发现明文 EL1 固件；
- 升级器无本地解密/解压/密钥；设备读回研究显示读回的是密文；
- 没有公开 EL1 固件源码或解密后的镜像；配置工具只有参数协议。

若以后要跨过这一步，需要合法获得的**解密后 EL1 应用区镜像**或厂商资料。不能在当前证据下从 65 KiB 高熵 `FWFILE` 中恢复指令。本轮没有将 FWFILE 当作明文、没有用任何第三方凭据尝试解密或擦写设备。

## 6. 复现

```powershell
cd D:\code\ViperV4Pro-OpenConfig\OrcusConfig
D:\SuperLamzu\.venv\Scripts\python.exe -B el1_fwfile_audit.py `
  --output measurements\el1-fwfile-audit-20261226.json
```

相关既有证据：[ENCRYPTION_ANALYSIS_2026-12-24.md](<D:\code\xa25\ENCRYPTION_ANALYSIS_2026-12-24.md>)（EL1/OP1/ XA25 的原始加密与调用链分析）、`D:\code\xa25\egg_web\updater_103` 的官方包解压内容、以及 `D:\code\egg-mouse\notes\prediction-read-firmware.md` 的设备读回实验。
