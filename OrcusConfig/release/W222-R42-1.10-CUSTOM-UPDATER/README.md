# W222 / R42 1.10 无线 8K 优化候选固件更新器（社区实验构建）

> 两份更新器以官方 1.10 更新器为母本，使用该更新器内置的打包组件封装本地候选固件。原厂安装器未修改；生成的副本没有 Authenticode 数字签名，本轮也没有连接硬件测试。请在可恢复的实验环境中评估兼容性。

## 文件

| 文件 | 目标 | 载荷 |
|---|---|---|
| [`ORCUS-H20-W222-MOUSE-ONLY.exe`](ORCUS-H20-W222-MOUSE-ONLY.exe) | ORCUS H20 8K Mouse，VID:PID 37B0:0042 | W222 CPURAD（1.hex） |
| [`CRYSTAL-8K-R42-RECEIVER-ONLY.exe`](CRYSTAL-8K-R42-RECEIVER-ONLY.exe) | Crystal 8K Receiver，VID:PID 37B0:0036 | 官方 CPUAPP-1.10（1.hex）+ R42 CPURAD（2.hex） |

鼠标包仍然只有 CPURAD；1.10 官方包和本包都没有独立鼠标 CPUAPP 镜像。接收器包包含原厂 CPUAPP，不会改写它；R42 CPURAD 替换在第二个槽。

W222 在 W221 的无线参考闭环、传输切换与 32/416/768/1120/1616 五相硬件 SensorLock 基础上，新增私有配置页 8（GET/SET 魔数 0x7f58）：可设置 Force max Sensor fps 预设（8k–20k 共 13 档，写 06:53/06:62/07:42）、CPI downshift 修复（写 00:4E/4F/51/52 为 PAW3955 最高 CPI 40000 对应值 0x031F，或写 05:44=0x45 关闭降档）以及 SensorLock 禁用位（bit4，自动接管与驱动开关均遵循）；为腾出代码空间移除了旧 W166 身份处理和 page6 寄存器快照，原厂配置命令仍经 stock handler 正常处理。接收器 R42 CPURAD 与 W215–W219 包逐字节相同；如果接收器已刷入同一 R42，无需为了本包重复写入。候选说明见 [W222-LAB README](../../research/W222-LAB/README.md)，不是本升级器构建过程新增的硬件验证。

## 构建方式

- 更新器以官方 1.10 的 `FirmwareUpdate.exe` 为母本；`.text`、`.sdata`、`.reloc` 逐字节保留，只替换内嵌的 `HSTXVI01` 载荷资源。
- 内嵌 Config 使用 `IsFactoryProduceMode=0`（Lab 模式）：界面显示 Experimental，启动后需用户显式点击更新，不会自动开始。
- 固件槽位、VID/PID、传输和校验设置沿用官方 1.10。载荷为本地实验候选。
- 构建和校验过程不运行生成的更新器、不连接设备；实际设备兼容性需在目标硬件上单独确认。

## 验证

每个 EXE 已用两条路径验证：

1. Python 侧再次解析生成后的 `HSTXVI01`，核对各层 HMAC、ZIP 成员与 XVI1 载荷，并确认解出的 HEX 与候选文件逐字节一致；
2. 调用官方 1.10 程序集内置的 `XviProtect.TryExtractHostPayload`（不启动界面）重新提取并核对六个主机文件。

- 鼠标 EXE SHA-256：`0d5d930b2918b6e7172a84b25a1b351b3b006ebecbefb56b16b721268e08155e`
- 接收器 EXE SHA-256：`10298032d9b53601ab2861027e55a5108075a65213e180c9881ffa47a773d895`
- 完整哈希、槽位、salt/MAC 验证和候选来源见 [`manifest.json`](manifest.json)。
- 文件清单见 [`SHA256SUMS.txt`](SHA256SUMS.txt)。
- 载荷副本在 [`Firmware`](Firmware)；构建脚本位于 [W222-LAB/build_updater_1.10.py](../../research/W222-LAB/build_updater_1.10.py)。
- 打包原理、工具链、更换新候选和故障排查见 [打包教程（同一套 1.10 打包流程）](../../research/W215-LAB/UPDATER-PACKAGING.md)。
- 重建入口：[`Build-W222-R42-Updater.ps1`](Build-W222-R42-Updater.ps1)；`-Replace` 显式覆盖，`-Help` 查看参数。

构建脚本使用官方更新器的打包函数创建新的随机 salt/IV，所以重新构建会得到不同哈希，但应是同一候选固件语义。重新运行不会执行生成的 EXE；若输出目录已存在，需要用 `--replace` 明确替换。
