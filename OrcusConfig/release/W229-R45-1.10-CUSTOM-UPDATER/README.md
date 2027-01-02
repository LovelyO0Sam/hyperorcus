# W229-R45 1.10 固件更新器（社区实验构建）

本目录由通用构建脚本在本地生成。载荷使用官方 1.10 更新器内置的打包组件封装，原厂安装器未修改；生成的更新器副本没有 Authenticode 数字签名，本轮没有连接硬件测试。请在可恢复的实验环境中评估兼容性。

## 版本备注

W229 修复无线页 8 SET 的 16 字节中继封包，保留 W228 的 07:40 A/B 对照；无线修改传感器配置需要驱动 1.14。

## 文件

| 文件 | 目标 | 载荷 |
|---|---|---|
| [`ORCUS-H20-W229-MOUSE-ONLY.exe`](ORCUS-H20-W229-MOUSE-ONLY.exe) | ORCUS H20 8K Mouse，VID:PID 37B0:0042 | W229 CPURAD（1.hex） |
| [`CRYSTAL-8K-R45-RECEIVER-ONLY.exe`](CRYSTAL-8K-R45-RECEIVER-ONLY.exe) | Crystal 8K Receiver，VID:PID 37B0:0036 | CPUAPP-1.10（1.hex） + R45 CPURAD（2.hex） |

鼠标更新器只包含 CPURAD；官方 1.10 鼠标安装器没有独立 CPUAPP 镜像。

接收器更新器包含 CPUAPP 与 CPURAD 两个载荷；CPUAPP 默认使用官方 1.10 镜像，也可用 `--cpuapp` 指定。写入顺序沿用官方槽位。

## 输入镜像

| 用途 | 来源 | 地址范围 | HEX SHA-256 |
|---|---|---|---|
| W229-CPURAD | W229.hex（本地候选） | 0x0e067000–0x0e091f94 | `00cdfb5638c16c8a2197b6fc05b10d5c6e9fb2e56855242dd45be9602f946715` |
| CPUAPP-1.10 | receiver_cpuapp.hex（官方 1.10） | 0x0e03a800–0x0e045044 | `d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1` |
| R45-CPURAD | R45.hex（本地候选） | 0x0e0b1000–0x0e0c8000 | `474ac22ecac55151b729d6e029e7a387b36a1853c80e0422d1ab99624b81031a` |

> **Intel HEX 行尾规范化：** 下列输入在封装前仅将 LF 或 CR 行尾统一为原厂更新器使用的 CRLF；输入文件本身未修改，Intel HEX 记录内容不变。`Firmware` 中保留的是原始输入副本。原始文件哈希与封装副本哈希均记录在 `manifest.json`。
- `R45.hex`：原始 `474ac22ecac55151b729d6e029e7a387b36a1853c80e0422d1ab99624b81031a`；封装副本 `91158d367132dd324023b3538d392eadab00954a632daceea61fc02e3c793834`

输入的原始 Intel HEX 副本保存在 [`Firmware`](Firmware)。公开的 EXE 中只包含封装后的载荷。

## 构建与验证

- 更新器以官方 1.10 的 `FirmwareUpdate.exe` 为母本；`.text`、`.sdata`、`.reloc` 逐字节保留，只替换 `HSTXVI01` 资源。
- 内嵌 Config 使用 `IsFactoryProduceMode=0`（Lab 模式）；启动后需要在界面中显式确认更新，不会自动开始。
- 固件槽位、VID/PID、传输与校验设置沿用官方 1.10。
- Python 侧重新解析生成后的 `HSTXVI01`，核对 HMAC、ZIP 成员和 XVI1 载荷，并确认解出的 HEX 与输入逐字节一致。
- 同时调用官方 1.10 程序集内置的 `XviProtect.TryExtractHostPayload` 检查主机文件；具体结果见 [`manifest.json`](manifest.json)。

## 重建

本目录提供 [`Build-W229-R45-Updater.ps1`](Build-W229-R45-Updater.ps1) 和 [`build-config.json`](build-config.json)。在仓库环境中运行：

```powershell
.\Build-W229-R45-Updater.ps1 -Replace
```

脚本会调用通用构建器。每次重建都会生成新的随机 salt 和 AES IV，因此 EXE 哈希会变化，但解出的固件明文应保持一致。`-Help` 可查看用法；不传 `-Replace` 时不会覆盖目录。

工具说明：[updater-builder README](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/updater-builder/README.md>)。
容器与打包细节：[1.10 打包说明](<D:/code/ViperV4Pro-OpenConfig/OrcusConfig/research/W215-LAB/UPDATER-PACKAGING.md>)。

输入路径记录在 `build-config.json`；若原候选 HEX 被移动，重建前需要更新其中的路径。
