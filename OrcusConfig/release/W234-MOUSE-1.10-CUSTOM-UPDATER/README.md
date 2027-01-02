# W234-MOUSE 1.10 固件更新器（社区实验构建）

本目录由通用构建脚本在本地生成。载荷使用官方 1.10 更新器内置的打包组件封装，原厂安装器未修改；生成的更新器副本没有 Authenticode 数字签名，本轮没有连接硬件测试。请在可恢复的实验环境中评估兼容性。

## 版本备注

W234 仅鼠标 CPURAD，协议 0x022E。静止态帧寄存器扫描 + 07:40/07:42 时序实验固件：不改原厂运动热路径，只在有线 HID 命令期间短时接管 SPI 做轮询读，退出时按实机验证过的序列恢复 SPIM 并强制回放原厂配方。未刷写、未实机验证；寄存器是否逐帧变化、07:40 是否触发曝光均待测。保留 W233 回退。

## 文件

| 文件 | 目标 | 载荷 |
|---|---|---|
| [`ORCUS-H20-W234-MOUSE-ONLY.exe`](ORCUS-H20-W234-MOUSE-ONLY.exe) | ORCUS H20 8K Mouse，VID:PID 37B0:0042 | W234 CPURAD（1.hex） |

鼠标更新器只包含 CPURAD；官方 1.10 鼠标安装器没有独立 CPUAPP 镜像。

## 输入镜像

| 用途 | 来源 | 地址范围 | HEX SHA-256 |
|---|---|---|---|
| W234-CPURAD | W234.hex（本地候选） | 0x0e067000–0x0e091f94 | `52cc251b8fa00b6ba7fdc0cc135503ce6034e41125184811a9c1c11bbd09e0b9` |

输入的原始 Intel HEX 副本保存在 [`Firmware`](Firmware)。公开的 EXE 中只包含封装后的载荷。

## 构建与验证

- 更新器以官方 1.10 的 `FirmwareUpdate.exe` 为母本；`.text`、`.sdata`、`.reloc` 逐字节保留，只替换 `HSTXVI01` 资源。
- 内嵌 Config 使用 `IsFactoryProduceMode=0`（Lab 模式）；启动后需要在界面中显式确认更新，不会自动开始。
- 固件槽位、VID/PID、传输与校验设置沿用官方 1.10。
- Python 侧重新解析生成后的 `HSTXVI01`，核对 HMAC、ZIP 成员和 XVI1 载荷，并确认解出的 HEX 与输入逐字节一致。
- 同时调用官方 1.10 程序集内置的 `XviProtect.TryExtractHostPayload` 检查主机文件；具体结果见 [`manifest.json`](manifest.json)。

## 重建

本目录提供 [`Build-W234-MOUSE-Updater.ps1`](Build-W234-MOUSE-Updater.ps1) 和 [`build-config.json`](build-config.json)。在仓库环境中运行：

```powershell
.\Build-W234-MOUSE-Updater.ps1 -Replace
```

脚本会调用通用构建器。每次重建都会生成新的随机 salt 和 AES IV，因此 EXE 哈希会变化，但解出的固件明文应保持一致。`-Help` 可查看用法；不传 `-Replace` 时不会覆盖目录。

工具说明：[updater-builder README](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/updater-builder/README.md>)。
容器与打包细节：[1.10 打包说明](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/research/W215-LAB/UPDATER-PACKAGING.md>)。

输入路径记录在 `build-config.json`；若原候选 HEX 被移动，重建前需要更新其中的路径。
