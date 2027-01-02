# W225 / R43 1.10 固件更新器（社区实验构建）

> 两份更新器以官方 1.10 更新器为母本，使用该更新器内置的打包组件封装本地候选固件。原厂安装器未修改；生成的副本没有 Authenticode 数字签名，本轮也没有连接硬件测试。请在可恢复的实验环境中评估兼容性。

## 文件

| 文件 | 目标 | 载荷 |
|---|---|---|
| [`ORCUS-H20-W225-MOUSE-ONLY.exe`](ORCUS-H20-W225-MOUSE-ONLY.exe) | ORCUS H20 8K Mouse，VID:PID 37B0:0042 | W225 CPURAD（1.hex） |
| [`CRYSTAL-8K-R43-RECEIVER-ONLY.exe`](CRYSTAL-8K-R43-RECEIVER-ONLY.exe) | Crystal 8K Receiver，VID:PID 37B0:0036 | CPUAPP-1.10（1.hex）+ R43 CPURAD（2.hex） |

鼠标更新器只包含 CPURAD；官方 1.10 鼠标安装器同样未提供独立 CPUAPP 镜像。接收器更新器包含 CPUAPP-1.10 与当前 R43 CPURAD，R43 放在第二个写入槽位。

W225 以 W223/R43 为基线，加入 set-down 平滑模式：配置页 8（GET/SET 魔数 0x7f58）的 flags bits5-6 选择原厂或 reduced 模式。reduced 模式在 arm 时写 `0C:4D=0x02`、`18:54=0x02`，并逐项读回校验；不修改 `0D:4F`（Ripple_Control）。W225 的 `cfg_get8` 删除 w3/w4 返回字段，驱动不应依赖残留回复缓冲。其余参数沿用 W223/W222：320 MHz 启动时钟、无线参考闭环、传输切换、五相 SensorLock 与私有配置页 8。接收器使用当前 R43 CPURAD，与 W223/R43 包逐字节相同；候选说明见 [W225-LAB README](../../research/W225-LAB/README.md)。

## 构建方式

- 更新器以官方 1.10 的 `FirmwareUpdate.exe` 为母本；`.text`、`.sdata`、`.reloc` 逐字节保留，只替换内嵌的 `HSTXVI01` 载荷资源。
- 内嵌 Config 使用 `IsFactoryProduceMode=0`（Lab 模式）：界面显示 Experimental，启动后需用户显式点击更新，不会自动开始。
- 固件槽位、VID/PID、传输和校验设置沿用官方 1.10。载荷为本地实验候选。
- 构建和校验过程不运行生成的更新器、不连接设备；实际设备兼容性需在目标硬件上单独确认。

## 验证

每个 EXE 已用两条路径验证：

1. Python 侧再次解析生成后的 `HSTXVI01`，核对各层 HMAC、ZIP 成员与 XVI1 载荷，并确认解出的 HEX 与候选文件逐字节一致；
2. 调用官方 1.10 程序集内置的 `XviProtect.TryExtractHostPayload`（不启动界面）重新提取并核对六个主机文件。

- 鼠标 EXE SHA-256：`286824508489f0197f35bfea548a657e9a33c59ebbf2b8f7684c2bbad8145465`
- 接收器 EXE SHA-256：`fe8c0a85b26ef871c9baf666b66695341300f8c281c5b5c8e9a306f03449ae11`
- 文件哈希见 [`SHA256SUMS.txt`](SHA256SUMS.txt)，载荷与容器详情见 [`manifest.json`](manifest.json)。
- 载荷副本保存在 [`Firmware`](Firmware)。

## 重建脚本

本目录附有 [`Build-W225-R43-Updater.ps1`](Build-W225-R43-Updater.ps1)。在仓库环境中运行：

```powershell
cd D:\code\ViperV4Pro-OpenConfig\OrcusConfig\release\W225-R43-1.10-CUSTOM-UPDATER
.\Build-W225-R43-Updater.ps1 -Replace
```

脚本会调用 [W225-LAB 构建脚本](../../research/W225-LAB/build_updater_1.10.py)，依赖 [UpdaterPackager.cs](../../research/W225-LAB/UpdaterPackager.cs)、官方 1.10 安装器、W225/R43 候选源以及本机 Python/.NET Framework 4.x。`-Help` 可查看用法；不传 `-Replace` 时不会覆盖已经存在的输出目录。

官方打包组件在每次重建时生成新的 salt 和 AES IV，所以 EXE 的 SHA-256 会变化，但解出的固件明文应保持一致。更完整的容器结构、前置条件和故障排查见 [1.10 打包教程](../../research/W215-LAB/UPDATER-PACKAGING.md)。
