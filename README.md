# HyperOrcus · ORCUS ZERO β7 源码

## 来源与致谢

本项目是 LAMZU ORCUS H20 8K（ZERO）的非商业、非官方研究项目，受以下项目与公开资料启发，并基于其中相关工作二次开发：

- [Nuitfanee/SuperLamzu](https://github.com/Nuitfanee/SuperLamzu) — 固件补丁构建框架、SLZ1 协议与 ORCUS 适配基础（MIT）。
- [Qiye-Theideamaker/ViperV4Pro-OpenConfig](https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig) — 原生 C# WinForms 配置器风格、UI 组件与交互结构（非商业、署名、二次开发许可）。
- [LovelyO0Sam/SuperLamzu-ORCUS](https://github.com/LovelyO0Sam/SuperLamzu-ORCUS) — ORCUS 相关的整理与二次开发参考。
- [XBAB Tech](https://xbabtech.com/) 及其 [Ctrl 固件/工具站](https://ctrl.xbabtech.com/) — 传感器平滑、DPI downshift、固件时序、Motion Sync 与 SensorLock 的公开研究文章、控制页和固件封装线索；相关文章包括 [smoothing](https://xbabtech.com/blog/smoothing/)、[downshift](https://xbabtech.com/blog/downshift/)、[firmware](https://xbabtech.com/blog/firmware/) 与 [sensorlock](https://xbabtech.com/blog/sensorlock/)。
- [Hyperdrako](https://gitlab.jaceee.dev/open/hyperdrako) 与 [ChuJianXx/v6s-research](https://github.com/ChuJianXx/v6s-research) — 软件帧锁、PAW3955 帧时序坐标与离线复核的参考研究。
- [OpenMouse-Project/mouse-protocol](https://github.com/OpenMouse-Project/mouse-protocol) — Endgame Gear EL1/OP1 配置协议的公开逆向资料；Endgame Gear EL1/OP1 的官方配置工具和升级器仅作本地静态参考。
- LAMZU 官方 ORCUS H20 8K / Crystal 8K 接收器 0.0.1.9 固件与升级器 — 仅作本地基线、补丁原像和恢复路径。

本项目不是上述个人或厂商的官方分支，也不代表其认可或背书。原厂固件、升级器、HEX/EXE/ZIP、厂商网页资源与本地下载的分析文件**不随本仓库分发**；各上游代码、固件、资料与商标归其权利人所有。详细许可见 [LICENSE](LICENSE)、[LICENSE-SuperLamzu.txt](LICENSE-SuperLamzu.txt) 与 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 项目内容

本仓库保存 ORCUS ZERO **β7** 的源码与离线研究文档。它是当前本地项目 `OrcusConfig/` 的发布快照，不包含构建输出、厂商固件或升级器。β7 的重点如下：

- 修正 Crystal 8K 接收器 CPURAD 的 SOF 捕获：恢复 `STATE+13 = 本次`、`STATE+14 = 上一次` 的 stock 顺序；去掉此前掩盖该回归的测试归一化，并增加 7 步 IRQ→回调序列。
- 保留 β6 的冷启动/传感器重启设置重放、精细记录范围校验、寄存器/手感/FPS/无线 LOCK/有线 SOF/GUI 修复。
- 新增 `Usb[27]` 的仅应答 β7 版本位；β7 未新增未知寄存器写入，也没有新增已实测的延迟优化。
- 接收器 CPUAPP 保持原厂，CPURAD 继续使用 SOF 捕获与 ABS 差分；鼠标核心逻辑沿用 β6。

**状态：仅完成离线构建、指令仿真和升级包完整性验证；未刷写 β7 实机，也不代表硬件延迟/稳定性已验证。**

详细功能、试用边界、刷写和回退步骤见 [OrcusConfig/README.md](OrcusConfig/README.md)。研究记录：

- [FRAMESYNC_RESEARCH.md](OrcusConfig/FRAMESYNC_RESEARCH.md)
- [SOFTWARE_SYNC_RESEARCH.md](OrcusConfig/SOFTWARE_SYNC_RESEARCH.md)
- [REGISTER_LATENCY_RESEARCH.md](OrcusConfig/REGISTER_LATENCY_RESEARCH.md)

## 目录

- `OrcusConfig/` — ORCUS 的 C# 配置器、Python 固件生成/staging/验证脚本、回归检查和说明文档。
  - `stage.py` 从外部 SuperLamzu 检出复制源码，并按 `zero.py`、`wired.py`、`radio8.py`、`fine.py`、`beta6.py`、`beta7.py` 的顺序叠加补丁。
  - `build.ps1` 生成鼠标与 Crystal 8K 接收器 HEX、升级器并运行发布验证。
  - `CHANGELOG.md` 记录 β7 的实际改动。

本仓库**不包含** `OrcusConfig/bin/`、`OrcusConfig/release/`、原厂官方代码或固件、编译的 EXE/HEX/ZIP，以及本地研究目录（如 XA25 固件和 Endgame Gear 工具）。

## 依赖与构建

构建需要自行准备上游和原厂输入，这些文件因许可与体积原因不在仓库中：

1. `Nuitfanee/SuperLamzu` 的源码与 Python 虚拟环境（unicorn、capstone、keystone 等），默认路径 `D:\SuperLamzu`；可通过 `build.ps1 -Source <path>` 指定。`stage.py` 会复制其中的 `ORCUS/`、`superlamzu/` 和原厂 ORCUS 输入。
2. 官方 ORCUS 0.0.1.9 鼠标和 Crystal 8K 接收器升级器，默认放在 `D:\Orcus`；可通过 `build.ps1 -Stock <path>` 指定。只使用自己合法取得的官方文件。
3. `Qiye-Theideamaker/ViperV4Pro-OpenConfig` 的共享 GUI 源文件：`ViperConfig4/UiTheme.cs`、`ViperConfig4/UiControls.cs`、`ViperConfig4/app.ico`。本仓库不复制这些上游文件；构建脚本的相对路径默认它们位于 `..\ViperConfig4`，可将本仓库置于上游工作树的 `OrcusConfig` 位置，或从上游合法检出后放到 `OrcusConfig` 的同级目录。
4. Windows PowerShell 5.1、.NET Framework 4.8（`csc.exe`）、7-Zip，以及构建 `package-gui.ps1` 所需的本地环境。含中文字面量的 `.ps1` 需保存为 UTF-8 BOM，以免生成乱码文件名。

在 `OrcusConfig/` 下运行，例如：

```powershell
.\build.ps1 -Source D:\SuperLamzu -Stock D:\Orcus
```

更详细的依赖、验证项和预期输出路径见 [OrcusConfig/README.md](OrcusConfig/README.md)。不要将 `bin/source` 生成副本当成源码修改；改顶层生成器后重新 stage/build。

## 安全与许可

以上来源说明不构成对任何厂商固件、密钥、商标或受保护资料的再分发许可。请只使用自己合法拥有的设备和官方软件；未知寄存器写入、实验固件刷写和永久配置改变需由设备持有人明确确认。尤其不要把本仓库内容理解为允许规避签名、加密、bootloader 校验或提取厂商密钥。

本仓库中的 SuperLamzu 衍生部分按 MIT 许可提供，见 [LICENSE-SuperLamzu.txt](LICENSE-SuperLamzu.txt)。ViperV4Pro-OpenConfig 衍生部分按 Qiye-Theideamaker 的非商业、署名、二次开发许可提供，完整条款见 [LICENSE](LICENSE)；其他参考项目与厂商资料的权利归各自权利人，见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
