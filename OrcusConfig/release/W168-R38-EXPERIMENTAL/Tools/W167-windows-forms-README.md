# W167 Windows Forms 面板源码说明

`W167Panel.cs` 与 W166 面板使用同一 `Transport.cs`（`OrcusConfig.Orcus` HID 传输类）。
本环境的安全策略阻止直接编译任意 C#，因此本目录未附带已编译的 W167 面板 EXE。

可用两种方式使用 W167 私有诊断页：

1. 直接使用 Python 命令行工具：`python w167_diag.py snapshot|grant|probe|stats|arm|stop`。
2. 在有 .NET Framework 4 的 Windows 机器上，将 `W167Panel.cs` 与本仓库
   `OrcusConfig/control-studio-w76-r29/test-output/Transport.cs` 一起编译为
   `OrcusW167Diagnostics.exe`，入口为 `OrcusConfig.Panel167`。

注意：`arm` 需要用户显式确认；运行前先读取 `snapshot` 与 `grant`，并用 `probe` 确认
DPPIC133 至少有 3 个通道可置位。结束后必须执行 `stop` 恢复原厂 SPIM130/TIMER131 配置。
