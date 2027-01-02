# ORCUS / Crystal 1.10 通用固件更新器构建工具

`build_orcus_updater.py` 是一个通用入口：给定 AI 或其他来源生成的 Intel HEX 候选固件，它会在本机生成对应的
Windows 固件更新 EXE。它支持鼠标 CPURAD、接收器 CPURAD，以及可选的接收器 CPUAPP。

工具以官方 1.10 更新器为母本，调用更新器内置的打包组件生成新的 XVI 载荷，再替换副本的 `HSTXVI01` 资源。
生成过程不运行生成的更新器、不连接设备。生成的副本未做 Authenticode 签名，也未进行硬件实机验证。

当前工具只支持 **ORCUS H20 8K Mouse / Crystal 8K Receiver 的官方 1.10 更新器**。

## 前置条件

- Windows，Python 3.13。
- Python 包：`pefile`、`cryptography`。
- .NET Framework 4.x 的 `csc.exe`（默认路径
  `C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe`），或通过 `--csc` 指定。
- 两份官方 1.10 安装器位于 `D:\Orcus\1.10`（可用 `--official-dir` 指定其他目录）。
- 仓库内的官方容器解析模块
  [`extract_v110.py`](../research/DEEPSEEK-STOCK-LAB/v1.10/extract_v110.py)、
  接收器 CPUAPP 原厂镜像
  [`receiver_cpuapp.hex`](../research/DEEPSEEK-STOCK-LAB/v1.10/inputs/receiver_cpuapp.hex)、
  本目录的 [`UpdaterPackager.cs`](UpdaterPackager.cs)。

安装器会核对固定 SHA-256，不会接受其他版本的更新器作为母本。

## 快速使用

在本目录运行：

```powershell
cd D:\code\ViperV4Pro-OpenConfig\OrcusConfig\updater-builder
```

同时生成鼠标和接收器更新器：

```powershell
python -B build_orcus_updater.py `
  --mouse "D:\ai-firmware\W230.hex" `
  --receiver "D:\ai-firmware\R45.hex" `
  --label W230-R45
```

只生成鼠标更新器：

```powershell
python -B build_orcus_updater.py `
  --mouse "D:\ai-firmware\W230.hex" `
  --label W230
```

只生成接收器更新器：

```powershell
python -B build_orcus_updater.py `
  --receiver "D:\ai-firmware\R45.hex" `
  --label R45
```

接收器默认使用官方 CPUAPP-1.10。如果 AI 同时给出了自定义 CPUAPP，可显式传入：

```powershell
python -B build_orcus_updater.py `
  --receiver "D:\ai-firmware\R45.hex" `
  --cpuapp "D:\ai-firmware\CPUAPP.hex" `
  --label R45
```

也可用 PowerShell 包装器透传参数：

```powershell
.\Build-Orcus-Updater.ps1 --mouse "D:\ai-firmware\W230.hex" --label W230
```

使用 `--help` 查看完整参数。

## 参数

| 参数 | 说明 |
|---|---|
| `--mouse <HEX>` | 鼠标 CPURAD Intel HEX。 |
| `--receiver <HEX>` | 接收器 CPURAD Intel HEX。 |
| `--cpuapp <HEX>` | 可选，需同时提供 `--receiver`；接收器 CPUAPP Intel HEX。省略时使用官方 1.10 镜像。 |
| `--label <name>` | 输出名称和版本标签，如 `W230-R45`。应为单行 ASCII；可省略，默认取输入文件名。 |
| `--mouse-label <tag>` | 鼠标标题/文件名中的标签；`--label` 为 `W230-R45` 时默认用前半段。 |
| `--receiver-label <tag>` | 接收器标签；`--label` 为 `W230-R45` 时默认用后半段。 |
| `--mouse-title <text>` | 覆盖鼠标更新器窗口标题（单行 ASCII）。 |
| `--receiver-title <text>` | 覆盖接收器更新器窗口标题（单行 ASCII）。 |
| `--note <text>` | 可选的版本说明，写入生成目录的 README。 |
| `--output <dir>` | 自定义输出目录；默认是 `OrcusConfig\release\<label>-1.10-CUSTOM-UPDATER`。 |
| `--replace` | 允许替换已有的生成目录；只替换带本项目 manifest 的目录。 |
| `--config <json>` | 使用输出目录里的 `build-config.json` 重建；由生成的重建脚本调用。 |
| `--official-dir <dir>` | 官方 1.10 安装器目录；默认 `D:\Orcus\1.10`。 |
| `--csc <exe>` | 指定 .NET Framework C# 编译器。 |

`--label` 省略时会由输入文件的主文件名推导。例如 `W230.hex` 与 `R45.hex` 会得到 `W230-R45`。

## 输出

默认输出目录：

```text
OrcusConfig\release\<label>-1.10-CUSTOM-UPDATER\
  ORCUS-H20-<mouse-label>-MOUSE-ONLY.exe
  CRYSTAL-8K-<receiver-label>-RECEIVER-ONLY.exe
  Firmware\
  README.md
  manifest.json
  build-config.json
  Build-<label>-Updater.ps1
  SHA256SUMS.txt
```

只指定一种角色时，只生成该角色对应的 EXE。所有生成物都会记录到 `manifest.json` 和 `SHA256SUMS.txt`。

生成的 EXE 文件名由标签推导；例如 `--label W230-R45`：

- `ORCUS-H20-W230-MOUSE-ONLY.exe`
- `CRYSTAL-8K-R45-RECEIVER-ONLY.exe`

内嵌的 Config 使用 `IsFactoryProduceMode=0`，界面显示 Experimental。启动后不会自动开始写入，需要用户在界面中确认。

## 输入检查

脚本对每个候选文件执行以下检查：

1. 严格解析 Intel HEX：记录长度、校验和、地址类型、重复地址和 EOF；
2. 检查地址位于对应角色的内存窗口：

   | 角色 | 允许地址窗口 |
   |---|---|
   | 鼠标 CPURAD | `0x0E067000–0x0E0A0000` |
   | 接收器 CPURAD | `0x0E0B1000–0x0E0E0000` |
   | 接收器 CPUAPP | `0x0E030000–0x0E050000` |

3. 记录输入 HEX 的文件哈希、地址范围、跨度和定义字节数；
4. 记录该 HEX 的地址范围是否与原厂 1.10 完全一致（`stock_layout_equal`）。

Intel HEX 输入可以是 CRLF、LF 或 CR 行尾。封装前，工具只把行尾统一成原厂更新器使用的 CRLF；
原始输入文件不会被改写，封装副本的哈希会单独记入 `manifest.json` 的 `packed_sha256`。

地址窗口用于拒绝明显错误的角色输入；它不代替硬件/协议兼容性检查。若 AI 给出的版本改变了布局、但仍在窗口内，工具仍会构建，并在
`manifest.json` 中保留地址范围与 `stock_layout_equal` 供核对。

输入只接受 Intel HEX。若 AI 给出的是 `.bin`，请先确认地址并转换为 Intel HEX；本工具不会猜测 BIN 的加载地址。

## 构建和验证过程

1. 读取官方安装器并核对固定 SHA-256。
2. 取出官方主机资源和原始配置。
3. 用更新器自己的 `XviProtect.PrepareZipInputs` 把候选 HEX 封装为 XVI1；
4. 用 `ZipHelper` 打包并用 `XviProtect.SealZip` 生成 XVIZ；
5. 用 `XviProtect.BuildHostBlob` 生成主机 XVIH；
6. 用 Windows `UpdateResourceW` 只替换更新器副本的 `HSTXVI01`；
7. 重新解包生成物，校验各层 HMAC、ZIP 成员、XVI1 密文/明文、槽位和标题；
8. 调用官方程序集内置的 `XviProtect.TryExtractHostPayload` 再次提取核对；
9. 确认 `.text`、`.sdata`、`.reloc` 与母本一致，且生成物没有签名；
10. 写出 `README.md`、`manifest.json`、`build-config.json`、重建脚本和 SHA-256 清单。

这些步骤不会执行生成出来的更新器。生成的 EXE 仍属于本地社区实验构建，正式硬件验证需要在目标设备上完成。

## 重建生成物

每个生成目录都会带一个 `Build-<label>-Updater.ps1` 和 `build-config.json`：

```powershell
cd D:\code\ViperV4Pro-OpenConfig\OrcusConfig\release\W230-R45-1.10-CUSTOM-UPDATER
.\Build-W230-R45-Updater.ps1 -Replace
```

- `-Help` 查看用法；
- 不带 `-Replace` 时不会覆盖目录；
- 脚本会调用本目录的 `build_orcus_updater.py --config ...`；
- `build-config.json` 记录候选 HEX 的绝对路径。原文件移动后，需更新配置。

也可以直接重建：

```powershell
python -B D:\code\ViperV4Pro-OpenConfig\OrcusConfig\updater-builder\build_orcus_updater.py `
  --config "D:\code\ViperV4Pro-OpenConfig\OrcusConfig\release\W230-R45-1.10-CUSTOM-UPDATER\build-config.json" `
  --output "D:\code\ViperV4Pro-OpenConfig\OrcusConfig\release\W230-R45-1.10-CUSTOM-UPDATER" `
  --replace
```

每次重建都会生成新的随机 salt 和 AES IV，所以 EXE 的 SHA-256 会变化；应比较解出的固件明文，而不是期待容器哈希不变。

## 常见错误

- `decrypted data is not ASCII Intel HEX`：通常是旧版构建器遇到 LF-only 或其他非 CRLF 行尾的
  Intel HEX。当前版本会自动规范化行尾；请确认使用的是本目录最新脚本后重跑。如果仍然出现，先检查输入是否被截断或混入非 HEX 内容。
- `[WinError 32]` 且路径位于 `%TEMP%\orcus-updater-build-*`：这是 Windows 实时防护或索引器短暂占用刚生成的
  EXE，旧版临时目录清理会把这个占用当作构建失败。当前版本把清理改为重试且不让它覆盖原始构建结果，
  请更新脚本后直接重跑。若提示临时目录被保留，可在确认没有构建器正在运行后删除该目录。
- 失败运行不会把半成品发布到 `release` 目录；成功后才复制完整输出并校验 `SHA256SUMS.txt`。

## 面向新版本时的注意事项

- 候选 HEX 应是对应完整镜像或明确的分区写入文件；工具只检查地址窗口，不会自动判断某个缺失区段是否应当保留旧值。
- 不同内存布局或新的设备角色需要先扩展脚本中的 `ROLE_WINDOWS` 与 `STOCK_RANGES`，并重新核对地址来源。
- 鼠标固件通常需要与设备当前的 CPUAPP 版本配合；本工具不检查两者的内部版本兼容性。
- 对 `IsFactoryProduceMode`、VID/PID、写入顺序等官方参数，工具会保留 1.10 默认值，只修改标题和 Lab 模式。
- 生成的 EXE 没有厂商数字签名，不能当作厂商发行物分发。
- 若厂商发布新的基础更新器，需要重新适配容器逻辑和固定哈希；本工具刻意不自动接受未知的官方安装器。

## 与固定版本脚本的关系

仓库中的 W215–W223、W225 构建链使用各自的固定输入、预期哈希和版本标题；它们与这个通用入口共用同一套思路：
调用官方 1.10 更新器内置的打包组件，只替换副本资源并验证结果。

需要构建这些已登记版本时使用各自的 `Build-<target>-Updater.ps1`；需要构建新的 AI 候选版本时使用本目录的通用脚本。

更完整的容器格式、命令说明和故障排查见
[`UPDATER-PACKAGING.md`](../research/W215-LAB/UPDATER-PACKAGING.md)。
