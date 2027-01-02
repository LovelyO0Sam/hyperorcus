# W223 / R43 1.10 无线 8K 优化候选固件更新器（社区实验构建）

> 两份更新器以官方 1.10 更新器为母本，使用该更新器内置的打包组件封装本地候选固件。原厂安装器未修改；生成的副本没有 Authenticode 数字签名，本轮也没有连接硬件测试。请在可恢复的实验环境中评估兼容性。

## 文件

| 文件 | 目标 | 载荷 |
|---|---|---|
| [`ORCUS-H20-W223-MOUSE-ONLY.exe`](ORCUS-H20-W223-MOUSE-ONLY.exe) | ORCUS H20 8K Mouse，VID:PID 37B0:0042 | W223 CPURAD（1.hex） |
| [`CRYSTAL-8K-R43-RECEIVER-ONLY.exe`](CRYSTAL-8K-R43-RECEIVER-ONLY.exe) | Crystal 8K Receiver，VID:PID 37B0:0036 | 官方 CPUAPP-1.10（1.hex）+ R43 CPURAD（2.hex） |

鼠标包仍然只有 CPURAD；1.10 官方包和本包都没有独立鼠标 CPUAPP 镜像。接收器包包含原厂 CPUAPP，不会改写它；R43 CPURAD 替换在第二个槽。

W223 在 W222 基础上新增 320 MHz 全局时钟启动请求：鼠标 CPURAD 0xe079134 与接收器 CPURAD 0xe0b84a4 各只把启动指令 movs r0,#3 改为 movs r0,#0（1 字节），保留原厂 64/128/256/320 MHz 时钟表、init 互斥量初始化、0x0901 IPC 请求包装与释放生命周期（参考 Nuitfanee/superoyrein 的 install_global_clock）。其余继承 W222：无线参考闭环、传输切换、32/416/768/1120/1616 五相硬件 SensorLock，以及私有配置页 8（GET/SET 魔数 0x7f58）：可设置 Force max Sensor fps 预设（8k–20k 共 13 档，写 06:53/06:62/07:42）、CPI downshift 修复（写 00:4E/4F/51/52 为 PAW3955 最高 CPI 40000 对应值 0x031F，或写 05:44=0x45 关闭降档）以及 SensorLock 禁用位（bit4，自动接管与驱动开关均遵循）；为腾出代码空间移除了旧 W166 身份处理和 page6 寄存器快照，原厂配置命令仍经 stock handler 正常处理。接收器 R43 CPURAD 相对 R42 仅新增同一 1 字节时钟选择；如果接收器已刷入 R42，需要重新刷入 R43 才带时钟改动。候选说明见 [W223-LAB README](../../research/W223-LAB/README.md)，不是本升级器构建过程新增的硬件验证。

## 构建方式

- 更新器以官方 1.10 的 `FirmwareUpdate.exe` 为母本；`.text`、`.sdata`、`.reloc` 逐字节保留，只替换内嵌的 `HSTXVI01` 载荷资源。
- 内嵌 Config 使用 `IsFactoryProduceMode=0`（Lab 模式）：界面显示 Experimental，启动后需用户显式点击更新，不会自动开始。
- 固件槽位、VID/PID、传输和校验设置沿用官方 1.10。载荷为本地实验候选。
- 构建和校验过程不运行生成的更新器、不连接设备；实际设备兼容性需在目标硬件上单独确认。

## 验证

每个 EXE 已用两条路径验证：

1. Python 侧再次解析生成后的 `HSTXVI01`，核对各层 HMAC、ZIP 成员与 XVI1 载荷，并确认解出的 HEX 与候选文件逐字节一致；
2. 调用官方 1.10 程序集内置的 `XviProtect.TryExtractHostPayload`（不启动界面）重新提取并核对六个主机文件。

- 鼠标 EXE SHA-256：`365f1a725db19979846ea746af40d146779dd5504ef19d593602a6f0a368cf30`
- 接收器 EXE SHA-256：`02ee67fc122eceb6cc324ca4f5ec22a15abdc800b15868efd8c830276047e949`
- 完整哈希、槽位、salt/MAC 验证和候选来源见 [`manifest.json`](manifest.json)。
- 文件清单见 [`SHA256SUMS.txt`](SHA256SUMS.txt)。
- 载荷副本在 [`Firmware`](Firmware)；构建脚本位于 [W223-LAB/build_updater_1.10.py](../../research/W223-LAB/build_updater_1.10.py)。
- 打包原理、工具链、更换新候选和故障排查见 [打包教程（同一套 1.10 打包流程）](../../research/W215-LAB/UPDATER-PACKAGING.md)。
- 重建入口：[`Build-W223-R43-Updater.ps1`](Build-W223-R43-Updater.ps1)；`-Replace` 显式覆盖，`-Help` 查看参数。

构建脚本使用官方更新器的打包函数创建新的随机 salt/IV，所以重新构建会得到不同哈希，但应是同一候选固件语义。重新运行不会执行生成的 EXE；若输出目录已存在，需要用 `--replace` 明确替换。
