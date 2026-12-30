> **2026-12-30 研究源码归档更新：** 已同步本地 ORCUS 研究至 W240/W240B 代际，包含历史实验与离线测试源码。W240B 仍未完成实机验收。请先阅读 [研究归档索引](OrcusConfig/RESEARCH-INDEX.md)。本次不发布固件镜像或升级器。

# HyperOrcus · ORCUS ZERO β10 源码

## 来源与致谢

本项目是 LAMZU ORCUS H20 8K（ZERO）的非商业、非官方研究项目，受以下项目与公开资料启发，并基于其中相关工作二次开发：

- [Nuitfanee/SuperLamzu](https://github.com/Nuitfanee/SuperLamzu) — 固件补丁构建框架、SLZ1 协议与 ORCUS 适配基础（MIT）。
- [Qiye-Theideamaker/ViperV4Pro-OpenConfig](https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig) — 原生 C# WinForms 配置器风格、UI 组件与交互结构（非商业、署名、二次开发许可）。
- [LovelyO0Sam/SuperLamzu-ORCUS](https://github.com/LovelyO0Sam/SuperLamzu-ORCUS) — ORCUS 相关的整理与二次开发参考。
- [XBAB Tech](https://xbabtech.com/) 及其 [Ctrl 固件/工具站](https://ctrl.xbabtech.com/) — 传感器平滑、DPI downshift、固件时序、Motion Sync 与 SensorLock 的公开研究文章、控制页和固件封装线索；相关文章包括 [smoothing](https://xbabtech.com/blog/smoothing/)、[downshift](https://xbabtech.com/blog/downshift/)、[firmware](https://xbabtech.com/blog/firmware/) 与 [sensorlock](https://xbabtech.com/blog/sensorlock/)。
- [Hyperdrako](https://gitlab.jaceee.dev/open/hyperdrako) 与 [ChuJianXx/v6s-research](https://github.com/ChuJianXx/v6s-research) — 软件帧锁、PAW3955 帧时序坐标与离线复核的参考研究。
- [OpenMouse-Project/mouse-protocol](https://github.com/OpenMouse-Project/mouse-protocol) — Endgame Gear EL1/OP1 配置协议的公开逆向资料；Endgame Gear EL1/OP1 的官方配置工具和升级器仅作本地静态参考。
- LAMZU 官方 ORCUS H20 8K / Crystal 8K 接收器 0.0.1.9 固件与升级器 — 仅作本地基线、补丁原像和恢复路径。

本项目不是上述个人或厂商的官方分支，也不代表其认可或背书。本仓库的**项目构建产物**（ORCUS 鼠标/接收器 HEX、自编译升级器 EXE、发布 ZIP）不随仓库分发；但 `xa25/` 目录按用户要求原样收录了一组**公开下载的一手资料与本地取证快照**，其中包含第三方厂商的 updater EXE、`FWFILE` 提取块和加密固件包，用于让离线分析结论可复现。这些第三方文件与商标归各自权利人所有，收录不构成任何再分发授权，权利人提出异议时应移除。详细许可见 [LICENSE](LICENSE)、[LICENSE-SuperLamzu.txt](LICENSE-SuperLamzu.txt) 与 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 项目内容

本仓库保存 ORCUS ZERO **β10** 的源码与离线研究文档，以及 `xa25/` 的公开资料/取证快照和一份本地设备运动轨迹采集。它是当前本地项目 `OrcusConfig/` 的发布快照，不包含**本项目**的构建输出与自编译升级器。β8–β10 的重点如下：

- **β8**：有线 SOF 增加 ±1 μs 调相死区；无线 LOCK 倒计时期间跳过队列快照；接收器 CPURAD 把 CAPTURE1 提前到 CC2 写入之前。
- **β9**：缩短有线 SOF 与 SPI 时间戳入口、精简接收器 8K USB 分流解码；新增 GPIO/运动状态/SOF 启动/无线比较值的仿真与离线波形分析工具。
- **β10**：接收器 CPURAD 射频状态 6 相位调度分支等价精简（删 `ldrh` 后冗余 `uxth`、复用已在寄存器的 P），660 例 stock/patched 差分仿真逐例比对写序列、结束 PC 与寄存器全部一致，每条路径少 1–5 条指令（均值 2.667）；鼠标只更新 `Usb[27]` bit 1 版本位。
- **传感器逐帧反馈与无线相位闭环研究**（[SENSORLOCK_GAP.md](OrcusConfig/SENSORLOCK_GAP.md)）：定位逐 SPI burst 软件反馈链（`0x0E07EEE0` 解码 → `k_msgq_put(0x2300DE70)` → `0x0E07EF64` 线程 → `0x0E072D64` 回调）；确认 `0x23002614` 是 GPIOTE Task 输出而非 MOTION 输入、SOF START `0x0E0B1B90` 无静态调用者、`STATE+13/14` 无消费者。`phase_loop.py` 用离线事件模型量化与 SensorLock 的差距：8k/20k 仅读取相位闭环仍是每报告 2/3 帧交替、62.50 ± 12.50 μs，帧捕获锁相是 37 μs 有线 / 80 μs 无线且零抖动。**未实现 SensorLock、曝光锁相或无线 SOF 闭环。**
- 各版均保留 β6 的冷启动重放、精细记录校验、寄存器/手感/FPS/无线 LOCK/有线 SOF/GUI 修复；接收器 CPUAPP 与原厂射频时间窗保持原样，未写未知传感器寄存器。

**状态：仅完成离线构建、指令仿真和升级包完整性验证；未刷写 β8/β9/β10 实机，也不代表硬件延迟/稳定性已验证。**

详细功能、试用边界、刷写和回退步骤见 [OrcusConfig/README.md](OrcusConfig/README.md)。研究记录：

- [FRAMESYNC_RESEARCH.md](OrcusConfig/FRAMESYNC_RESEARCH.md)
- [SOFTWARE_SYNC_RESEARCH.md](OrcusConfig/SOFTWARE_SYNC_RESEARCH.md)
- [REGISTER_LATENCY_RESEARCH.md](OrcusConfig/REGISTER_LATENCY_RESEARCH.md)
- [PHASE_RESEARCH.md](OrcusConfig/PHASE_RESEARCH.md) — β9 逐帧反馈与接收器调度
- [SENSORLOCK_GAP.md](OrcusConfig/SENSORLOCK_GAP.md) — β10 MOTION/SOF 证据链与 SensorLock 可达性

## 目录

- `OrcusConfig/` — ORCUS 的 C# 配置器、Python 固件生成/staging/验证脚本、回归检查和说明文档。
  - `stage.py` 从外部 SuperLamzu 检出复制源码，并按 `zero.py`、`wired.py`、`radio8.py`、`fine.py`、`beta6.py`、`beta7.py`、`beta8.py`、`beta9.py`、`beta10.py` 的顺序叠加补丁。
  - `build.ps1` 生成鼠标与 Crystal 8K 接收器 HEX、升级器并运行发布验证；`package-gui.ps1` 运行离线波形/相位模型自检与 GUI 回归。
  - `beta10_checks.py`（接收器状态 6 差分与相位链证据探针）、`phase_loop.py`（可达性模型）、`phase_trace.py` / `test_phase_trace.py`（波形分析）、`compare_timing.py`（版本时序对照）均无需设备即可运行。
  - `CHANGELOG.md` 记录 β6–β10 的实际改动。
- `xa25/` — 69 个文件、约 5 MB 的离线取证快照，原样收录：公开下载的 XA25 v2.00/2.01/2.02 `.fw`、Endgame Gear OP1 8k v2 updater EXE 与 `FWFILE` 提取块、公开 PAW3950 SDK 模式脚本 `paw3950_sdk_modes.c`、控制页 `index.html`/`settings.js`、GitHub API 元数据，以及自写的取证脚本与 `.out` 报告（`ENCRYPTION_ANALYSIS_2026-12-24.md`、`orcus_reg_compare.py`、`sof_law_model.py`、`dispatch_cost.py`、`orcus_phase2.py` 等）。用于复核「公开资料不可解密/不可移植」的结论与 ORCUS 寄存器证据，不是可运行的固件或安装工具。
- `LAMZU Crystal 8K Dongle_KG47.json` — 一只本地 Crystal 8K 接收器的 HID 运动轨迹采集（约 1 MB），含时间戳与位移计数，用于离线相位/波形分析；文件内含主机相关的 HID 设备路径字符串。

本仓库**不包含** `OrcusConfig/bin/`（构建副本与 Nordic 头文件）、`OrcusConfig/release/`（β10 升级器 EXE、GUI EXE、发布 ZIP）、官方 ORCUS 0.0.1.9 鼠标/接收器升级器与备份，以及本地助手状态目录。

`.gitignore` 默认排除 EXE/HEX/BIN/FW/ZIP 等，但末尾用 `!xa25/**` 明确放行 `xa25/` 下的取证快照；不要把它理解为可以往其他目录提交二进制。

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

以上来源说明不构成对任何厂商固件、密钥、商标或受保护资料的再分发许可。`xa25/` 中的第三方 EXE、加密固件包与网页资源仅为**公开可下载的一手资料快照**，用于让本仓库的离线取证结论可复现，权利仍归各自厂商；如权利人不希望被收录，可随时移除该目录。请只使用自己合法拥有的设备和官方软件；未知寄存器写入、实验固件刷写和永久配置改变需由设备持有人明确确认。尤其不要把本仓库内容理解为允许规避签名、加密、bootloader 校验或提取厂商密钥——`xa25/` 里的 `fw_decrypt_probe.py` 等脚本记录的正是「公开资料不足以解包」的证伪过程，而非解密方法。`LAMZU Crystal 8K Dongle_KG47.json` 含主机相关的 HID 设备路径，公开分享前请自行确认是否需要脱敏。

本仓库中的 SuperLamzu 衍生部分按 MIT 许可提供，见 [LICENSE-SuperLamzu.txt](LICENSE-SuperLamzu.txt)。ViperV4Pro-OpenConfig 衍生部分按 Qiye-Theideamaker 的非商业、署名、二次开发许可提供，完整条款见 [LICENSE](LICENSE)；其他参考项目与厂商资料的权利归各自权利人，见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
