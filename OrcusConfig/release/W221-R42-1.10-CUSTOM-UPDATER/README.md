# W221 / R42 1.10 无线 8K 优化候选固件更新器（社区实验构建）

> 两份更新器以官方 1.10 更新器为母本，使用该更新器内置的打包组件封装本地候选固件。原厂安装器未修改；生成的副本没有 Authenticode 数字签名，本轮也没有连接硬件测试。请在可恢复的实验环境中评估兼容性。

## 文件

| 文件 | 目标 | 载荷 |
|---|---|---|
| [`ORCUS-H20-W221-MOUSE-ONLY.exe`](ORCUS-H20-W221-MOUSE-ONLY.exe) | ORCUS H20 8K Mouse，VID:PID 37B0:0042 | W221 CPURAD（1.hex） |
| [`CRYSTAL-8K-R42-RECEIVER-ONLY.exe`](CRYSTAL-8K-R42-RECEIVER-ONLY.exe) | Crystal 8K Receiver，VID:PID 37B0:0036 | 官方 CPUAPP-1.10（1.hex）+ R42 CPURAD（2.hex） |

鼠标包仍然只有 CPURAD；1.10 官方包和本包都没有独立鼠标 CPUAPP 镜像。接收器包包含原厂 CPUAPP，不会改写它；R42 CPURAD 替换在第二个槽。

W221 是 W221-LAB 中的无线参考与切换修复版：完全移除 ack208 对 RADIO_STATE（+0/+1/+2）的门禁，让任一格式正确的 0xE1 ACK 都能经格式/时钟/节拍校验发布参考并驱动五相相位闭环；传输切换按方向处理，忽略过渡标记 4，无线→有线由原厂完成 USB 切换，仅有线→无线调用原厂完整复位入口（含电源准备与复位原因记录）；保留抬起位屏蔽、重复 ACK 抑制与 32、416、768、1120、1616 五相时序。接收器 R42 CPURAD 与 W215–W219 包逐字节相同；如果接收器已刷入同一 R42，无需为了本包重复写入。候选说明见 [W221-LAB README](../../research/W221-LAB/README.md)，不是本升级器构建过程新增的硬件验证。

## 构建方式

- 更新器以官方 1.10 的 `FirmwareUpdate.exe` 为母本；`.text`、`.sdata`、`.reloc` 逐字节保留，只替换内嵌的 `HSTXVI01` 载荷资源。
- 内嵌 Config 使用 `IsFactoryProduceMode=0`（Lab 模式）：界面显示 Experimental，启动后需用户显式点击更新，不会自动开始。
- 固件槽位、VID/PID、传输和校验设置沿用官方 1.10。载荷为本地实验候选。
- 构建和校验过程不运行生成的更新器、不连接设备；实际设备兼容性需在目标硬件上单独确认。

## 验证

每个 EXE 已用两条路径验证：

1. Python 侧再次解析生成后的 `HSTXVI01`，核对各层 HMAC、ZIP 成员与 XVI1 载荷，并确认解出的 HEX 与候选文件逐字节一致；
2. 调用官方 1.10 程序集内置的 `XviProtect.TryExtractHostPayload`（不启动界面）重新提取并核对六个主机文件。

- 鼠标 EXE SHA-256：`a626c122ab66c9855c6996106768d558a30306f699066504f3b79feaa7cad7aa`
- 接收器 EXE SHA-256：`a73f13a7314f0d1d5435d7349de13c7aa8c8658e59234bc7a54986dfc939146d`
- 完整哈希、槽位、salt/MAC 验证和候选来源见 [`manifest.json`](manifest.json)。
- 文件清单见 [`SHA256SUMS.txt`](SHA256SUMS.txt)。
- 载荷副本在 [`Firmware`](Firmware)；构建脚本位于 [W221-LAB/build_updater_1.10.py](../../research/W221-LAB/build_updater_1.10.py)。
- 打包原理、工具链、更换新候选和故障排查见 [打包教程（同一套 1.10 打包流程）](../../research/W215-LAB/UPDATER-PACKAGING.md)。
- 重建入口：[`Build-W221-R42-Updater.ps1`](Build-W221-R42-Updater.ps1)；`-Replace` 显式覆盖，`-Help` 查看参数。

构建脚本使用官方更新器的打包函数创建新的随机 salt/IV，所以重新构建会得到不同哈希，但应是同一候选固件语义。重新运行不会执行生成的 EXE；若输出目录已存在，需要用 `--replace` 明确替换。
