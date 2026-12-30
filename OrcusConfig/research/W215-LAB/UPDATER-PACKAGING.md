# ORCUS / Crystal 1.10 固件更新器本地打包说明

本文说明如何在本地使用官方 1.10 更新器内置的打包组件，为候选固件生成更新器。实现可在本目录复现：
[build_updater_1.10.py](build_updater_1.10.py)、[UpdaterPackager.cs](UpdaterPackager.cs)。

> **任意新候选的通用入口**：如果输入是其他 AI 或外部生成的鼠标/接收器 Intel HEX，请使用
> [`OrcusConfig/updater-builder/build_orcus_updater.py`](../../updater-builder/build_orcus_updater.py)；
> 用法、参数、输入地址窗口和重建方法见其
> [`README`](../../updater-builder/README.md)。本页余下内容说明其底层打包流程。

> **构建范围**
>
> 这是本地社区实验构建：载荷使用官方 1.10 更新器内置的打包组件重新生成，原厂安装器不改动。
> 生成的更新器副本未做数字签名，构建过程不连接设备、不执行生成的 EXE。实际设备兼容性需在目标硬件上验证。

> **W216 说明**：W216/R42 使用同一流程。本目录构建 W215；`research/W216-LAB` 中的同源脚本
> 改为 W216 候选、`0x021F` 语义对应的 W216 HEX 和独立输出
> `release/W216-R42-1.10-CUSTOM-UPDATER`。R42 CPURAD 与 W215/R42 包完全相同。

## 1. 最终产物

当前构建输出在
[`release/W215-R42-1.10-CUSTOM-UPDATER`](../../release/W215-R42-1.10-CUSTOM-UPDATER/README.md)：

| 文件 | 目标 | 固件槽位 |
|---|---|---|
| `ORCUS-H20-W215-MOUSE-ONLY.exe` | ORCUS H20 8K 鼠标，37B0:0042 | `1.hex` = W215 CPURAD |
| `CRYSTAL-8K-R42-RECEIVER-ONLY.exe` | Crystal 8K 接收器，37B0:0036 | `1.hex` = 原厂 CPUAPP-1.10；`2.hex` = R42 CPURAD |

鼠标包仍然只有通信核镜像，因为官方 1.10 鼠标包没有提供独立 CPUAPP。接收器包保留原厂 CPUAPP。
两个 EXE 都来自官方更新器的副本，标题加入 Experimental，`IsFactoryProduceMode` 改为 `0`
（Lab 模式，必须由用户显式点击更新）。

## 2. 前置条件

构建只在 Windows 上进行，需要：

1. **PowerShell**（当前构建在 Windows PowerShell / PowerShell 7 均可运行）。
2. **Python 3.13**，以及 `pefile`、`cryptography`：

   ```powershell
   python -c "import pefile, cryptography; print('ok')"
   ```

3. **.NET Framework 4.x 的 C# 编译器**，当前脚本固化为：

   ```text
   C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe
   ```

   如果系统路径不同，修改 `build_updater_1.10.py` 顶部的 `CSC`。
4. 两份官方 1.10 安装器，默认位于 `D:\Orcus\1.10`。脚本固定核对 SHA-256，不能悄悄替换成别的版本：

   | 角色 | 官方文件 | SHA-256 |
   |---|---|---|
   | 鼠标 | `LAMZU ORCUS H20 8K Mouse 00.00.01.10 Fac 37B0 0042 37B0 0043 1 20261207_14_16_16.exe` | `a0a1d69f7ed81afe9b389ae91c44cdfa1cc9dc9d8e65c81fcecd75ce8e31818f` |
   | 接收器 | `LAMZU Crystal 8K Receiver 00.00.01.10 Fac 37B0 0036 37B0 0037 2 20261207_14_17_42.exe` | `5d4f40cf70d5bce7d9b16dcfc8b3dd87eeea207fe75429e8b606b29047a5df1f` |

   不需要 7-Zip、不需要运行安装器，也不需要连接鼠标或接收器。
5. 三个固件输入：

   | 代码内文件 | 实际源 | 预期 SHA-256 |
   |---|---|---|
   | 鼠标 `1.hex` | [W215.hex](W215.hex) | `cac21ecd4b8396bb660b166145b75442dde12e6d6e006d53134f1bf850571fe1` |
   | 接收器 `1.hex` | [receiver_cpuapp.hex](../DEEPSEEK-STOCK-LAB/v1.10/inputs/receiver_cpuapp.hex) | `d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1` |
   | 接收器 `2.hex` | [rx/R42.hex](rx/R42.hex) | `214218a288a8c68f2b58df67d8dffc175557140a703d19ccf92b52520b7da0f0` |

   脚本还会确认它们与旧离线交付
   [`W215-R42-1.10-OFFLINE`](../../release/W215-R42-1.10-OFFLINE/README.md)
   中对应副本逐字节一致，避免“研究目录已改、发布目录还是旧文件”。

脚本还会读取：

- [extract_v110.py](../DEEPSEEK-STOCK-LAB/v1.10/extract_v110.py)：只使用其中的官方容器解析、
  密钥派生、HMAC/AES 解密辅助函数。
- 官方 1.10 安装器内的 `FirmwareUpdate.exe`：作为**打包引擎**和最终更新的母本，不运行它的界面或刷写流程。

## 3. 为什么不能沿用 0.0.1.9 的 7-Zip SFX 方案

0.0.1.9 的自定义固件更新器采用自解压 SFX，主要处理 `XVI.zip` 和旧升级引擎。1.10 改为 .NET PE 的
RCDATA 资源 `HSTXVI01`，其中是带 HMAC 的 `XVIH` 主机包；主机包内的 `XVI.zip` 又被 `XVIZ` 包装，
固件成员各自为 `XVI1`，最后才是 Intel HEX。只改 7-Zip 成员或直接替换 `1.hex` 文本不能保持这层结构。

1.10 官方更新器程序集本身带有完整的打包实现。它公开的 `XviProtect` 方法包括：

- `PrepareZipInputs`
- `ZipHelper.ZipManyFilesOrDictorys`
- `SealZip`
- `CleanupStage`
- `BuildHostBlob`
- `TryExtractHostPayload`

所以本教程调用官方方法生成新包，而不是在 Python 里重写全部密码学细节。

## 4. 打包流程

### 4.1 读取官方母本

`read_official()` 对两份官方 EXE 做：

1. 固定核对官方 EXE SHA-256；
2. 读取 PE RCDATA 资源 `HSTXVI01`；
3. 用官方 1.10 的 `XVIH` 格式解密主机包，并核对 MAC；
4. 从主机包取出六个成员：

   ```text
   HidSharp.dll
   ICSharpCode.SharpZipLib.dll
   INIFileParser.dll
   SmoothProgressBar.dll
   XVI.meta
   XVI.zip
   ```

5. 解开旧 `XVI.zip`，取 `Config.ini` 和 `logo.ico` 作为载荷输入。

主机包内的四个 DLL 在构建后必须保持哈希不变。它们不是要替换的固件；只是更新器的运行依赖。

### 4.2 准备打包工作目录

每个角色独立创建临时目录。以鼠标为例，工作目录最终包含：

```text
Config.ini                  # 来自官方鼠标 ZIP，局部改写
logo.ico                    # 官方原样
1.hex                       # 候选 W215 明文 HEX
HidSharp.dll                # 原厂主机包依赖，原样
ICSharpCode.SharpZipLib.dll
INIFileParser.dll
SmoothProgressBar.dll
```

接收器目录则同时放 `1.hex`（原厂 CPUAPP）和 `2.hex`（R42 CPURAD）。

`Config.ini` 只做两处有意的文本修改：

```text
[App]
Title =LAMZU ORCUS H20 8K Mouse W215 EXPERIMENTAL UPDATER

[Debug]
IsFactoryProduceMode =0
```

接收器使用对应标题。`FwVersion`、VID/PID、`FWFile`/`FWFile2` 顺序和其他更新参数沿用官方 1.10。
不要随意改动槽位顺序：接收器官方顺序是 `1.hex` CPUAPP、`2.hex` CPURAD。

### 4.3 用官方方法生成 XVI1/XVIZ

`UpdaterPackager.cs` 是一个很小的 .NET Framework 控制台调用器。它只调用打包方法，不实例化更新器窗口，
也不调用刷写/HID 路径。
它会把官方 EXE 复制为同目录的 `FirmwareUpdate.exe`，把四个原厂 DLL 放在旁边，以便 CLR 能解析官方程序集的依赖。

编译：

```powershell
& 'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe' `
  /nologo /target:exe /platform:x64 `
  /out:UpdaterPackager.exe UpdaterPackager.cs `
  /r:FirmwareUpdate.exe
```

这一步只编译辅助器。`UpdaterPackager.exe pack` 的调用顺序是：

```text
XviProtect.PrepareZipInputs(stage, [Config.ini, 1.hex, (2.hex), logo.ico], model, fw, out zipFiles)
  └─ 生成随机 16 字节 salt，把每个 HEX 加密成 XVI1 成员，写新的 XVI.meta，返回 ZIP 密码
ZipHelper.ZipManyFilesOrDictorys(zipFiles, stage\XVI.zip, password)
  └─ 生成带密码的 ZIP
XviProtect.SealZip(stage\XVI.zip)
  └─ 把 ZIP 包装成带 magic=2、MAC、随机 IV 的 XVIZ
XviProtect.CleanupStage(stage)
  └─ 清理 XVI1 临时文件
```

其中：

- `1.hex`/`2.hex` 是 **ZIP 内的成员名**，不是输出文件名的前缀；
- `XVI.meta` 会写入 `ver=2`、原模型名、`fw=00.00.01.10`、新随机 salt 和新文件列表；
- 每个固件成员是 `XVI1`，不是把十六进制文本直接塞进 ZIP；
- `XVIZ` 的认证上下文包含模型和版本；
- 随机 salt/IV 是正常设计，所以每次重建的 EXE SHA-256 会变化。载荷解出的明文 HEX 应保持不变。

### 4.4 生成主机包 XVIH

官方 `XviProtect.BuildHostBlob(files, salt, saltHex)` 重新生成主机载荷。传给它的成员固定为：

```text
HidSharp.dll
ICSharpCode.SharpZipLib.dll
INIFileParser.dll
SmoothProgressBar.dll
XVI.meta
XVI.zip
```

它负责序列化成员、压缩、主机对称密钥派生、AES/HMAC、salt 和尾部 `HSTXVI01` footer。
辅助器将返回值写入临时 `*-host-blob.bin`，之后才进行 PE 注入。

### 4.5 替换 PE 的 RCDATA 资源

Python 标准库 `ctypes` 调用 Windows API：

```text
BeginUpdateResourceW(copy_of_official.exe, FALSE)
UpdateResourceW(handle, RT_RCDATA=10, name="HSTXVI01", language=0, blob, len(blob))
EndUpdateResourceW(handle, FALSE)
```

这里是替换已有资源，而不是新增第二个同名资源。只改 PE 的 `.rsrc` 资源内容及其布局；
官方母本的 `.text`、`.sdata`、`.reloc` 保持不变。生成副本没有 Authenticode 签名。

原厂安装器本身不被写入。脚本先将官方 EXE 复制到临时输出目录，修改副本后才发布到 release。

## 5. 验证过程

构建脚本在发布前做四层检查，不会运行生成 EXE：

### 5.1 候选和官方输入

- 官方安装器 SHA-256 与固定值一致；
- 候选 HEX 的 SHA-256 与固定值一致；
- 候选文件与旧离线目录副本逐字节一致；
- 官方母本的 `.text`、`.sdata`、`.reloc` 哈希在注入前后逐一比对；脚本不把母本代码段改动算作“打包”。

### 5.2 独立解密生成物

对生成后的 EXE 再读一次 `HSTXVI01`，按 Python 独立实现解析：

1. 校验主机 XVIH 的 HMAC、AES、footer；
2. 校验 XVIZ 的 MAC；
3. 解出密码保护的 ZIP；
4. 校验每个 XVI1 的上下文和 MAC；
5. 将解密后的 Intel HEX 与原始候选文件逐字节比较；
6. 检查 Config 的标题、`IsFactoryProduceMode=0`、`FWFile/FWFile2` 槽位；
7. 检查四个主机 DLL 没变，主机 meta 和 ZIP 内 meta 相同。

### 5.3 原厂程序集自己的提取路径

用官方 `XviProtect.TryExtractHostPayload`（由辅助器 `extract` 子命令调用）重新从生成 EXE 中提取六个主机文件，
并逐字节核对。该动作不显示更新器窗口、不访问设备。当前两份成品的 6/6 文件均匹配。

### 5.4 发布清单

- `.text`、`.sdata`、`.reloc` 与官方母本一致；
- 生成文件没有签名目录；
- 生成后的资源、载荷、容器和候选哈希写入 `manifest.json`；
- `SHA256SUMS.txt` 覆盖最终目录中的文件。

真实生成时，检查结果在
[`manifest.json`](../../release/W215-R42-1.10-CUSTOM-UPDATER/manifest.json)；
`automatic_flash=false`、`authenticode_signed=false`、`hardware_validation="not performed in this build"`
等字段用于说明这是本地社区实验构建。

## 6. 一条命令重建

在管理员权限**不是必需**的普通 PowerShell 中：

```powershell
cd D:\code\ViperV4Pro-OpenConfig\OrcusConfig\research\W215-LAB

# 建立新的输出目录
python -B build_updater_1.10.py

# 已存在同名输出目录时，明确覆盖
python -B build_updater_1.10.py --replace
```

默认拒绝覆盖现有输出目录；只有传 `--replace` 才会替换。脚本只写
`release/W215-R42-1.10-CUSTOM-UPDATER`，不写官方安装器、候选源或旧离线目录。

当前输出会包含：

```text
release/W215-R42-1.10-CUSTOM-UPDATER/
  ORCUS-H20-W215-MOUSE-ONLY.exe
  CRYSTAL-8K-R42-RECEIVER-ONLY.exe
  Firmware/
    W215.hex
    R42.hex
    receiver_cpuapp.hex
  README.md
  manifest.json
  SHA256SUMS.txt
```

`Firmware/` 是输入副本，不参与 EXE 的资源覆盖；它是方便审计和重新打包而保留的。

## 7. 换成别的候选固件

本脚本针对这两个官方 1.10 安装器写死角色和固定哈希。要换成新的 W/R 候选：

1. 准备保持地址空间有效的 Intel HEX，确认你确实要写入对应设备。
2. 修改 `SPECS[role]["images"]` 中对应的源文件路径、角色、预期 SHA-256 和旧离线副本路径。
3. 保留 ZIP 成员名 `1.hex`（鼠标/接收器 CPUAPP）和 `2.hex`（接收器 CPURAD）。重命名输出 EXE 可以，
   但不要随意改 Config 的槽位，除非你已核对更新器行为。
4. 若替换接收器 CPUAPP，需同时对固定官方 CPUAPP 哈希、候选校验和旧离线副本做同样更新。
5. 先不刷机，运行构建脚本查看 `manifest.json` 的载荷明文 SHA-256 是否等于新候选 SHA-256。
6. 再评估硬件兼容性、Bootloader 接受和恢复方案。

不要把“主机端打包校验通过”当成“设备端升级保证”。更新器验证的是主机包和载荷的对称认证；设备端
Bootloader/固件是否另有版本、签名、地址或回滚策略，未由本教程证明。

## 8. 故障排查

| 现象 | 原因与处理 |
|---|---|
| `official installer hash changed` | `D:\Orcus\1.10` 下不是固定原厂包，或有文件被改写。核对 SHA-256/来源；不要盲目改期望哈希。 |
| `candidate hash changed` / `release copy differs` | 新候选与旧离线副本不同步，或路径被替换。更新研究源并同步离线副本，或重新构建。 |
| `candidate list does not match official Config.ini slots` | Config 的 `FWFile`/`FWFile2` 与脚本传入槽位顺序不一致。不要改槽位绕过；先确认官方配置。 |
| `could not patch title and Lab mode exactly once` | 官方 Config 文本结构变化，或传入了非 1.10 版本。不要跳过。 |
| `host member order mismatch` / `unexpected host member set` | 官方主机包结构不是本教程对应的 1.10。需要重新分析，不要按本脚本硬套。 |
| `Resource update failed` | 必须 Windows；确认 PE 中 `HSTXVI01` 是 RT_RCDATA/language 0，且文件未被占用。 |
| 报告“文件被另一个进程占用” | 先关闭占用该 EXE 的检查器/杀毒扫描/资源编辑器。本文使用的代码在读取 PE 后会关闭句柄；自行修改时也要关闭。 |
| 重新构建导致 EXE SHA 改变 | 正常：官方打包器每次随机生成 salt 和 AES IV。比较载荷明文，而不是要求容器哈希不变。 |
| 窗口提示或运行被拦截 | 官方更新器本身使用混淆代码，二次打包 EXE 可能触发启发式检测。不要关闭安全软件来跳过检查；使用哈希与隔离环境确认来源。 |

## 9. 文件与参考

- [构建脚本](build_updater_1.10.py)：提取、调用官方打包 API、PE 注入及全流程校验。
- [UpdaterPackager.cs](UpdaterPackager.cs)：仅离线调用官方 `XviProtect`/`ZipHelper` 打包接口。
- [运行产物说明](../../release/W215-R42-1.10-CUSTOM-UPDATER/README.md)
- [产物 manifest](../../release/W215-R42-1.10-CUSTOM-UPDATER/manifest.json)
- [1.10 官方容器提取与报告](../DEEPSEEK-STOCK-LAB/v1.10/REPORT.md)
- [1.10 容器提取实现](../DEEPSEEK-STOCK-LAB/v1.10/extract_v110.py)
- [升级路径审计（含本地构建后续说明）](UPDATER-AUDIT.md)
