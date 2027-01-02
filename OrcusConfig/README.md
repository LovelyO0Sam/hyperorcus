# ORCUS OpenConfig ZERO β10 · MOTION/SOF 相位研究与接收器调度优化

## W266 有线与无线 SensorLock · 配置器 1.48（实验版）

[鼠标更新器、设置与回退](research/W266-LAB/README.md) · [配置器](h20-driver/OrcusH20Config-W266.exe) · [离线验证](research/W266-LAB/RESULTS.md)

协议 0x024E。辅助读取延迟时调整标记窗口，保护下一拍位移读取。增加一份待解码缓存，过滤抬鼠残留位移，恢复方向后验证轴寄存器。原有相位、U、增益、门槛和高级选项保留。未实机验证，尚不能确认 8 kHz 主机送达或逐帧曝光锁定。

## W264 有线与无线 SensorLock · 配置器 1.46（实验版）

[鼠标更新器及使用说明](research/W264-LAB/README.md) · [配置器](h20-driver/OrcusH20Config-W264.exe) · [离线对照与限制](research/W264-LAB/RESULTS.md)

针对 W263 有线无线标记全部跳过及无线读取掉速，改为两组标记，允许有界后移。驱动显示超时阶段、回调、跨拍和本机无线提交结果，修正 Raw Input 到达通知误判。保留原配置选项。未实机验证，重负载仍可能全部跳过。

## W263 有线与无线 SensorLock · 驱动 1.45（实验版）

[版本说明与更新器](research/W263-LAB/README.md) · [驱动](h20-driver/OrcusH20Config-W263.exe) · [验证结果](research/W263-LAB/RESULTS.md)

修复自适应标记缺地址仍读数据、超时未释放片选和周期写入未重试的问题。普通逐拍门控重新安排暂停和释放。保留相位、U、增益、门槛和高级调节。仅离线验证，启动阶段仍可能出现零帧或多帧，实机移动延迟和曝光同步待测。

## W248 有线和无线 SensorLock 实验 · 配置器 1.32

[验证范围、鼠标更新器与退出方法](research/W248-LAB/RESULTS.md) · [配置器](h20-driver/OrcusH20Config-W248.exe)。修复过期 SOF 与无线校正残留，保留高级调节。仅离线验证，尚未实测曝光和延迟。

## W233 有线固定脉宽实验 · 配置器 1.18

[实验说明和回退](research/W225-LAB/W233.md) · [驱动](h20-driver/OrcusH20Config-W233.exe)

在 W232 基础上整体平移两笔事务 4 µs，保持间隔 24 µs。新增四档读取点、调相补偿和分组比较。仅离线验证，未刷写，尚未证实逐帧曝光。Crystal 无需更新。

> 需要为外部生成的 ORCUS/Crystal 1.10 候选 HEX 构建本地更新器 EXE 时，使用
> [`updater-builder`](updater-builder/README.md)。它支持鼠标 CPURAD、接收器 CPURAD 和可选 CPUAPP，
> 自动生成构建清单与重建脚本。

## W15 / R14 无线相位复查与报告复制实验

[Hyperdrako 移植评估](W15-R14.md) · [手动安装包及 W14/R13 回退](release/LOW-LATENCY-W15-R14.zip) · [固件回放](phase_bridge_w15.py) · [离线模型](phase_direct_shadow.py)

W15 根据本地无线相位误差分档复查，R14 缩短 16 字节报告入队和取出路径。未在设备上启用 USB Direct 或跨设备 PLL，未测量实际延迟。

## W14 / R13 无线队列和 USB 提交实验

[Hyperdrako 对照与验证范围](W14-R13.md) · [手动安装包及 W13/R12 回退](release/LOW-LATENCY-W14-R13.zip) · [回放源码](phase_handoff_w14.py)

W14 缩短按键、滚轮、运动样本的出队路径，其他长度非空记录多执行 4 条指令。R13 内联 USB 提交前第二次原子交换。未改变物理发射时隙和 USB 轮询间隔，未测量端到端延迟。


## W13 / R12 无线时隙与接收实验

[实验结果及限制](W13-R12.md) · [手动安装器及 W12/R11 回退](release/LOW-LATENCY-W13-R12.zip) · [回放源码](phase_dispatch_w13.py)

W13 缩短无线倒计时回调和组帧路径，复查相位时增加两条指令。R12 优化接收器解码、8 字节记录复制与 USB 完成后的队列处理。未移动物理发射时隙或改变 USB 轮询率，尚未实机测量延迟。


## W12 / R11 无线队列实验

[测试范围与风险](W12-R11.md) · [完整安装包及 W11/R10 回退](release/LOW-LATENCY-W12-R11.zip) · [回放源码](phase_queue_w12.py)

W12 缩短无线组帧前的 4 字节出队路径，R11 缩短 USB 提交前的 16 字节入队路径。四种新旧组合均完成离线回放。未修改空口时隙或主机轮询率，尚未实机测量延迟。


## W11 / R10 无线时序实验

[时隙复查与接收器测试](W11-R10.md) · [独立安装器及 W10/R9 回退](release/LOW-LATENCY-W11-R10.zip) · [离线回放](phase_slot_w11.py)

W11 在无线 split LOCK 误差为 4–7 µs 时加快复查。R10 缩短 16 字节队列记录复制路径。空口调度、USB 轮询率与有线控制保持原值。尚未实机验证端到端延迟。


## W10 / R9 时序实验

[六组扰动回放与说明](W10-R9.md) · [手动安装包及 W9/R8 回退](release/LOW-LATENCY-W10-R9.zip) · [离线验证](phase_timing_w10.py)

W10 将有线 SOF 修正比例改为 3/4，R9 合并接收器 USB 首次和连续提交时的缓冲区写入。合成回放平均误差略降，最坏峰值未降低。未在硬件上验证延迟。


## W9 / R8 时序实验

[实验说明与分档数据](W9-R8.md) · [安装包及 W8/R7 回退](release/LOW-LATENCY-W9-R8.zip) · [回放校验](phase_timing_w9.py)

有线 SOF 采用半误差修正，无线 split LOCK 缩短稳态复查间隔，接收器精简 USB 提交前的忙碌检查。合成回放中 2/4 kHz 峰值相位误差增加 1 µs。尚未实机验收或测得端到端延迟。


## W8 / R7 传输路径实验

[实验说明](W8-R7.md) · [手动安装包](release/LOW-LATENCY-W8-R7.zip) · [离线对照](phase_transport_w8.py)

基于 W7 / R6 缩短 SPI 启动、USB 提交后返回及接收器 RF 记录初始化路径。暂缓 SensorLock。未改变轮询率或无线时隙，尚未实机验证。


## 2026-12-26 新增离线实验

- [W7 / R6](W7-R6.md) 分别优化有线鼠标和无线接收器固定报告组装。[独立安装包](release/LOW-LATENCY-W7-R6.zip) 内含 W5 / R4 回退。
- [E8](MOTION-OBS-E8-README.md) 在有线模式联合记录 P0.08 和 SPI 启动计数变化。[观测包](release/ORCUS-H20-8K-MOTION-OBS-E8-MOUSE-ONLY.zip) 内含读取工具和 beta7 回退。E8 与 W7 占用同一鼠标固件位置，不能叠加。

两组均未实机验证，尚无端到端延迟结论。依据 [XBAB 公开说明](https://xbabtech.com/blog/sensorlock/)，完整同步仍需要验证曝光、读取、无线传输和 USB 轮询的相位关系。当前没有启用传感器锁相。


## 来源与致谢

本项目是 LAMZU ORCUS H20 8K（ZERO）的非商业、非官方研究项目，受以下项目与公开资料启发并基于其中相关工作二次开发：

- [Nuitfanee/SuperLamzu](https://github.com/Nuitfanee/SuperLamzu) — 固件补丁构建框架、SLZ1 协议与 ORCUS 适配基础（MIT）。
- [Qiye-Theideamaker/ViperV4Pro-OpenConfig](https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig) — 原生 C# WinForms 配置器风格、UI 组件与交互结构（非商业、署名、二次开发许可）。
- [LovelyO0Sam/SuperLamzu-ORCUS](https://github.com/LovelyO0Sam/SuperLamzu-ORCUS) — ORCUS 相关的整理与二次开发参考。
- [XBAB Tech](https://xbabtech.com/) 及其 [Ctrl 固件/工具站](https://ctrl.xbabtech.com/) — 传感器平滑、DPI downshift、固件时序、Motion Sync 与 SensorLock 的公开研究文章、控制页和固件封装线索；相关文章包括 [smoothing](https://xbabtech.com/blog/smoothing/)、[downshift](https://xbabtech.com/blog/downshift/)、[firmware](https://xbabtech.com/blog/firmware/) 与 [sensorlock](https://xbabtech.com/blog/sensorlock/)。
- [Hyperdrako](https://gitlab.jaceee.dev/open/hyperdrako) 与 [ChuJianXx/v6s-research](https://github.com/ChuJianXx/v6s-research) — 软件帧锁、PAW3955 帧时序坐标与离线复核的参考研究。
- [OpenMouse-Project/mouse-protocol](https://github.com/OpenMouse-Project/mouse-protocol) — Endgame Gear EL1/OP1 配置协议的公开逆向资料；Endgame Gear EL1/OP1 的官方配置工具和升级器仅作本地静态参考。
- LAMZU 官方 ORCUS H20 8K / Crystal 8K 接收器 0.0.1.9 固件与升级器 — 仅作本地基线、补丁原像和恢复路径；本项目不为其官方分支，也不代表上述个人或厂商的认可或背书。

原厂固件、升级器、HEX/EXE/ZIP、厂商网页资源与下载的分析文件不随本仓库分发；各上游代码、固件、资料与商标归其权利人所有。许可、非商业使用和第三方归属详见仓库根目录的 `LICENSE`、`LICENSE-SuperLamzu.txt` 与 `THIRD_PARTY_NOTICES.md`。

仅限 LAMZU ORCUS H20 8K（USB 有线 `37B0:0042`）和配套 Crystal 8K 接收器，基于 SuperLamzu 0.0.1.9。**β10 为实验固件，仅完成离线构建、指令仿真与升级包验证，未刷写实机。** 历史硬件记录只覆盖更早的 SuperLamzu RC1 / β3 读取路径，不能当作 β10 的稳定性、延迟或功耗验证。刷写可能导致鼠标无法启动，USB 恢复也可能失败；先准备备用鼠标和匹配的官方升级包，请勿混刷其他型号。

## 2026-12-26 最新实机结果：E7 边沿观测与 R5 接收器

[E7 实机结果与三轮时序对照](E7_LIVE_RESULTS.md) · [E7 实验说明](MOTION-OBS-E7-README.md) · [E7 汇总 JSON](measurements/e7-live-evidence.json) · [时序对照 JSON](measurements/e7-rate-comparison.json)

- E7 鼠标专用只读实验包已**真实刷入并通过更新器 PASS**，实测静置 20 窗、非受控 100 窗无变化；人工运动 70 窗记录 423 个 P0.08 边沿。E7 的入口只检查有线 transport，每个私有诊断 GET 最多忙采 1 ms、记录 14 个边沿；普通输入路径不改，不是 SensorLock。
- 在同一鼠标上临时切换名义 20k / 8k 传感器时序并自动恢复原 ID 35：平均边沿数/窗为 6.582 / 5.800，20k÷8k 仅 1.135 倍（名义帧率比 2.5）。三组均无 14 条溢出、单窗最大 10 条；该观测不支持 P0.08 是独立逐曝光帧时钟，不能作为帧锁反馈直接使用。没有实测端到端最低延迟。
- 已把此前 W6/R5 离线候选封装为[独立手动升级包](release/LOW-LATENCY-W6-R5/README-READ-FIRST.md)。**R5 接收器已真实刷入并显示 PASS、重新枚举及配对读取正常**；W6 鼠标安装器已生成并校验，但鼠标当前仍为 E7 实验固件（W6 的桌面启动授权超时，未刷入）。W6 与 R5 各自只在固定报告路径少 3 条执行指令，不是 SensorLock，也未测物理延迟。
- **SensorLock 外部进展**：用户 2026-12-26 转述 XBAB 回复称，对方目前繁忙、优先已联系的公司，并将在数周后面向其他询问者分享说明文档。尚未收到文档；状态为等待对方资料，不继续猜测寄存器序列或绕过固件封装。见 [SOFTWARE_SYNC_RESEARCH.md](SOFTWARE_SYNC_RESEARCH.md#L9)。

## E5 实机测量与断连排查

[实机结果与复测步骤](E5_LIVE_RESULTS.md) · [有线和无线连接检查](Test-OrcusLink.ps1) · [E6 采样说明](MOTION-OBS-E6-README.md)

E5 已在有线 ORCUS 上读到运动相关电平和已有 SOF、SPI 状态。Crystal 的 8K 配置与前台 Raw Input 已实测。有线运动测试期间 Windows 记录了 USB 设备移除，相关样本已排除。连接不稳定时请勿刷写。E6 只增加 SPI 计数对照，尚未实机验证，未开启逐帧锁相。

## W6 / R5 离线候选与帧相位仿真

[实验说明](W6-R5.md) · [两端报告优化与校验](phase_hid_fused.py) · [8 kHz 锁相仿真](phase_frame_shadow.py)

基于 W5 / R4，鼠标有线与接收器无线的固定 HID 报告路径各减少 3 条执行指令。未测物理延迟。帧相位控制器仅运行在独立仿真中，固件未启用 SensorLock。现有安装器及恢复包保持原样。

## 2026-12-25 后续研究（未发布固件）
[SENSORLOCK_CONTINUATION_20261225.md](SENSORLOCK_CONTINUATION_20261225.md) 记录本轮证据复核与新增离线审计：原厂 84 个非空启动/配方轨迹均以 Bank `07:40` `0x41→0x40` 包住时序配置，原厂启动组与公开 PAW3950 SDK 一致，但未证明逐曝光帧控制；Hyperdrako 的第三方运行记录与 Nuitfanee 设计稿分别属于其他平台实测证据和未验证设计。**用户已确认 PAW NEXT I 是定制 PAW3955**，因此 PAW3955 的时序模型与 SensorLock 归属成为第一优先参考，但 ORCUS 观测路径、定制差异与安全写入窗仍需实测。**仍未实现 SensorLock；未生成 W5/R5/V4 或更改现有 W4/R4/V3 发布物。** 新审计工具为 `phase_sensor_timing_gate_audit.py`，结果在 `measurements/sensor-timing-gate-audit-20261225.json`；多核/CPUAPP、8 Mbps SPI 和微优化收益边界见 [MULTICORE_FEASIBILITY.md](MULTICORE_FEASIBILITY.md)。

## β10 · MOTION 反馈与 SOF 启动路径的结论

本轮新增 [SENSORLOCK_GAP.md](SENSORLOCK_GAP.md)（完整证据链）与 `phase_loop.py`（离线可达性模型），`beta10_checks.py` 把关键事实做成回归探针。结论：

- **有逐 SPI burst 软件反馈链**：`0x0E07EEE0` 六字节解码 → `k_msgq_put(0x2300DE70)` → `0x0E07EF64` 消费线程 → `0x0E072D64` 回调。它反馈的是**读取完成**，不是帧捕获边沿。
- **没有找到 MOTION 引脚输入事件**：`0x23002614` 配的是 GPIOTE `MODE=3(Task)` 输出，`0x0E06C2DA` 是普通输入扫描；没有 `EVENTS_IN → DPPIC → TIMER CAPTURE` 的帧边沿捕获。
- **SOF 定时器 START 无静态调用者**：init `0x0E0B1B50` 由 `0x0E0B1D96` 调用；start `0x0E0B1B90` 在 CPURAD 全镜像任意对齐常量扫描、分支扫描和 CPUAPP 扫描中都是 0 命中；`STATE+13/14` 只在 SOF 回调自己的字面量表出现，无下游消费者。因此当前固件尚无已证实的无线 SOF 闭环生产者。后续发现现有原厂 RF 正向伸长执行器，且确认其 ACK 所有权缺陷；详见 [PHASE_SOFTWARE.md](PHASE_SOFTWARE.md)，未启用、未安装新闭环。
- 接收器已有的是原厂**开环时隙相位累加调度**（`0x23002FD6` 用 `CC5 + 保存的 CC0` 与 P 比较），不是以 USB SOF 为参考的闭环。

`phase_loop.py` 用离散事件模型量化差距：8 kHz 报告 / 20 kfps 下，仅靠读取相位闭环仍是每报告 2/3 帧交替、捕获→USB 62.50 ± 12.50 μs；SensorLock 式帧捕获锁相是每报告恰好 1 帧、37 μs（无线 80 μs）且零抖动。修正模型后，提前 9 μs 与 110 μs 的模型均值分别为 62.5 与 162.5 μs。提前读取旧帧不能等同于错过 USB 时隙；读取相位优化**不能消除帧年龄 aliasing**。模型不是 ORCUS 实测数据。

**β10 实际改动**：接收器 CPURAD 的 STATE 6 相位调度分支等价精简（660 例差分仿真，每条路径少 1–5 条指令，均值 2.667），鼠标只更新版本识别位 `Usb[27]` bit 1。未实现 SensorLock、曝光锁相、逐帧反馈或无线相位闭环。

## β10 后续未发布研究

[PHASE_NEXT.md](PHASE_NEXT.md) 记录修正后的分析模型、真正按样本标识关联有线与无线各延迟阶段的工具、可复现的有线配对 freshness guard 内存候选。仍未实现 SensorLock；没有修改 β10 安装包或实机。

## β9 逐帧反馈与无线调度

[研究记录和波形分析用法](PHASE_RESEARCH.md) 覆盖 SPI 信号、六字节运动回调、SOF 定时器启动路径、无线比较值与 USB 分流。β9 缩短了有线时间戳和接收器分流路径，未实现传感器曝光锁相或实测端到端提速。鼠标应答 Usb[27] bit 2 用于识别 β9，接收器需独立核对。默认提前量和原厂 RF 时间窗保持不变。

使用构建环境运行 `python compare_timing.py` 对比本地 β8 和 β9。历史数据使用 `python compare_timing.py beta7 beta8`。波形工具无需连接设备，可运行 `python -m unittest test_phase_trace test_phase_trace_coverage test_phase_loop test_phase_observe` 检查；`python phase_loop.py` 输出读取相位闭环与帧捕获锁相的可达性对照（纯离线模型）。

## β8 时序优化与实测边界

- **有线** 以 1 μs 为单位的计时器在目标附近容易来回修正。β8 对 ±1 μs 误差使用标称周期，±2 μs 起继续修正，保留 −8 至 +7 μs 限幅。USB 和 SPI 时间戳入口也减少了条件判断指令。
- **无线** LOCK 已进入分离比较模式且倒计时未归零时，省去无线状态和队列快照。旧版 LOCK 与校准时隙仍在原厂处理前读取快照。在仿真的倒计时路径上，从 SLOT 入口到原厂续执行点前的指令数由 46 降到 34。指令数不能换算成实际节省的微秒。
- **Crystal 8K** 接收器 CPURAD 先把上次 CC1 保存在 r2，触发 CAPTURE1 后再写 CC2，采样前少一次外设写操作。回调仍保持本次在前、上次在后。CPUAPP 保持原厂字节。鼠标应答 Usb[27] bit 3 标识 β8，不能据此判断接收器版本。
- [SensorLock](https://xbabtech.com/blog/sensorlock/) 涉及从传感器帧捕获到 USB 轮询的相位控制。ORCUS 尚缺逐帧捕获反馈与接收器 SOF 到无线调度的闭环。β8 未实现曝光锁相，未改动传感器未知寄存器，也没有实测最低延迟。

有 β7、β8 两份本地鼠标 HEX 和对应 installers.json 时，可用构建环境运行 `python compare_timing.py beta7 beta8`。脚本核对哈希后，以 48 μs 提前量、5–7 μs 模拟 SPI 启动偏移和 ±1 μs 主机周期扰动运行，跳过前 100 周期后统计 1,000 周期。下表均为 β7 → β8。

| 回报率 | 非标称周期数 | 平均绝对周期修正 (μs) | 平均绝对相位误差 (μs) | 峰值相位误差 (μs) |
|---|---:|---:|---:|---:|
| 1 kHz | 730 → 251 | 1.017 → 0.555 | 1.103 → 1.119 | 4 → 5 |
| 2 kHz | 701 → 253 | 0.979 → 0.552 | 1.105 → 1.151 | 4 → 4 |
| 4 kHz | 704 → 270 | 1.008 → 0.593 | 1.126 → 1.151 | 4 → 4 |
| 8 kHz | 721 → 279 | 1.043 → 0.604 | 1.134 → 1.139 | 4 → 4 |

代价是允许小幅相位偏差。表中相位误差指 SPI 启动相对于目标提前量的偏差。实机对照应固定 DPI、回报率及运动轨迹，分别记录运动到首个有效 USB 报告的中位数、P99、漏报和间隔分布。提前量过短可能错过整个时隙。未实测前保留按需开启和原有默认值。

## β7 重点修复

- **接收器 SOF 捕获顺序**：Crystal 8K 的 CPURAD 中，stock 的 `STATE+13` 是“本次/最新”时间戳，`STATE+14` 是“上一次”。β6 的 IRQ 助手已留下 `CC1=本次、CC2=上一次`，但回调把两个字节按 CC2→+13、CC1→+14 写反。β7 仅交换两个目标偏移，不需要新 RAM、新代码尺寸或 CC0。该修复让接收器的 SOF 两字节时间戳恢复 stock 的同一 AB 语义，为后续只读相位实验提供可信来源；目前未找到其消费者，因此不把它当作已经完成的无线相位闭环。
- **测试不再掩盖错误**：β6 的 `_compare_callbacks` 曾在 state=3 分支硬编码 `78 34` 并改写 stock 输出；β7 删除这段归一化，改为断言 `STATE+13=本次(CC1低字节)`、`STATE+14=上一次(CC2低字节)`，并新增 7 步 IRQ 助手→回调序列与 stock CC0 参考逐项对照。其余状态机、计数器和阈值用例保持 1080 项。
- **CPUAPP 不改**：USB/HID、无线、TIMER131 与 SOF 状态全部在 CPURAD；CPUAPP 是 IPC/系统控制/DVFS 侧，没有这些路径的引用。保留 CPUAPP 原厂字节可降低跨核 IPC/系统服务风险，接收器负载仅改 CPURAD。
- **β7 识别**：鼠标有线状态应答的 `Usb[27]` 继续保留 bit 5（β6 标记），新增仅应答位 bit 4；bit 6/7 与 bit 0 含义不变。新 GUI 显示 `ZERO β7`，β6 显示 `ZERO β6`；旧 GUI 不解析新位，ABI 未变。鼠标 β7 的主要字节变化是版本识别；核心软件同步/手感逻辑沿用 β6。

## β6 引入并保留的修复

- **冷启动恢复**：β5 在队列初始化时把板载设置写入 RAM 并置为待应用，但此时传感器未就绪，而且没有在传感器就绪后再次请求配方。β6 在原厂传感器启动调用 `0x0E07F876`（原目标 `0x0E087D66`）之后保留原调用，再以当前传感器模式调用 `0x0E07EE48`。传感器工作线程重新执行当前配置，覆盖“保存后断电再上电”以及工作线程重启；休眠/唤醒的实际系统路径仍需实机确认。
- **板载精细记录校验**：加载时重新组合平滑值并限制在 `0..144`；超界记录不加载。GUI 的板载记录解析也做相同检查。板载记录格式、版本 5 与兼容旧记录的降级规则未变。
- **编辑保护**：切换主题会保留所有尚未应用的输入；有线页“刷新读数”只更新有线状态，不覆盖寄存器页编辑，也不会再误报“已应用并校验”；操作失败时保留最后一次已验证的设备显示，但暂停写入，重新读取成功后才恢复。
- **输入安全**：接入共享 `WheelGuardFilter`，滚轮不会在数值输入框获得焦点时误改参数。
- **β6/β7 识别**：有线状态应答的 `Usb[27]` 保留仅应答位 bit 5（β6），β7 另加 bit 4；新 GUI 显示 `ZERO β7` / `ZERO β6`，未改变 SLZ1 命令号、能力应答长度、40 字节传感器快照或板载记录版本。

版本变更详见 [CHANGELOG.md](CHANGELOG.md)，原生 Frame Sync 与寄存器证据详见 [FRAMESYNC_RESEARCH.md](FRAMESYNC_RESEARCH.md)，软件同步/EL1/XA25 对照见 [SOFTWARE_SYNC_RESEARCH.md](SOFTWARE_SYNC_RESEARCH.md)。

## 手感、死区与平滑

先用 USB 数据线直连，确认界面显示 `ZERO β10`、`ZERO β9`、`ZERO β8`、`ZERO β7`、`ZERO β6` 或 `ZERO β5`。打开「寄存器」先读取 SPI 并记录原值。

- 「静止死区」用十进制 `0–32`（`0x00–0x20`）调 `06:6B`。β5 沿用 Viper 文档的叫法；xbabtech 在 PAW3950 上报道 `06:6B=0x20/0x3F` 与停止后的 anti-jitter 超时相关，ORCUS 真机语义未确认，写 `00` 不证明所有静止处理或平滑都已关闭。
- 「双平滑」用十进制 `0–144` 同时调 `0C:4D` 和 `18:54`。原厂 15 组模式下这两个值始终相同，因此联动写入；界面提供十六进制预览。允许的中间值属于实验值，原厂没有逐项验证。
- 「CPI 降档 B 位」仅操作 `05:44` 的 bit 6。开沿用 SuperLamzu 的 `44/45`，关在当前支持的传感器配方中恢复 `04/05`，保留低位。xbabtech 在 PAW3950/DeathAdder v3 上报称 `05:44=0x45` 可禁用降档，副作用与其它型号行为未完全确认；这里保留 SuperLamzu 的默认值和独立开关。初始化、未覆盖的配方和时序异常回退仍可能使用原值。

这些值在传感器工作线程执行原厂配方和 FPS 之后应用，只对模式 `2/3/4/6/7` 的变体 `1–3` 生效。写入后会回读校验；失败时尝试恢复当前原厂配方，并可能同时回退自定义 FPS。物理作用、延迟与噪声未实测；寄存器为零不代表全部信号处理都被关闭。手感预设与自定义寄存器模式互相替代。

## 标称 FPS 与帧率跟随

- 「FPS」页包含原厂时序、37 个扩展预设、帧率跟随 ×1/×2 选项（ID 38/39）和自定义 `U / Slow / Fast`（均为 1–255，Slow ≥ Fast）。
- 帧率跟随读取每毫秒节拍（1/2/4/8），以 `U=25`、`Slow=Fast=32/ticks`（×1）或 `16/ticks`（×2）写入 `07:42 / 06:53 / 06:62` 并回读。它们表示标称 1/2/4/8 kFPS 或 2/4/8/16 kFPS 的候选配置，**不是实际传感器帧率的测量结果**。
- 无效节拍会保持待应用并回退原配方。只改变 USB 回报率而未重新运行传感器配方时，不保证立即更新；切换连接或回报率后应重新读 SPI，必要时重新应用。退出跟随请选择原厂时序或其他 FPS 预设。
- 勾选「同时开启有线 SOF」会在跟随时序回读通过后开启读取调相。已有有线提前量保留，未开启时使用 48 μs；这是两步提交，后一步失败时请重新读取。取消跟随不会自动关闭已生效的有线 SOF。
- 所有 FPS 数值都只描述传感器时序寄存器，不代表曝光已锁相。菜单/界面中“帧率跟随”与 Viper V4 Pro 的原生 Frame Sync 是不同机制。

## Frame Sync 证据边界

对本地 Viper V4 Pro 原厂镜像的只读反汇编确认：8K Mode A 在模式切换时向 bank 24 写 `24:40=0x11`、`24:43=0x80`，执行 40 轮等待并调用专用辅助函数，再写 `24:43=0`、`24:41=0x11`、`24:40=0x41`。其他档使用不同的等待参数，不能概括为“五档都是 40 个脉冲”。辅助函数最终跳到 `0x0401EF41`，其 GPIO 引脚、电平和是否由硬件定时器驱动未在镜像中确认；“曝光相位”仍是合理推断，尚无厂家说明或外部光学测量。

相反，ORCUS 0.0.1.9 启动时只写 `18:41=0x02`、`18:43=0x80`、`18:46=0x82`，**不写 `18:40`**；15 组原厂配方均未访问 `18:40/41/43/46`；未观察到同样的训练循环。数值 `80` 相同不代表语义一致。因此 **β6/β7 没有实现、也没有冒称实现传感器内部 Frame Sync**；这些地址和 `06:54` 等未知寄存器继续只读，不复制 Viper 序列，不做 GPIO 试探。

现有 β5–β10 三项功能实际边界：

- 帧率跟随：只改标称 FPS 寄存器 `07:42/06:53/06:62` 并读回。
- 有线 SOF：用软件保存 USB DSTS 参考帧时间，并在运动 SPI DMA 启动点之后取软件时间戳，调整共享报告定时器，单次修正约 −8..+7 μs；不是硬件 SOF 捕获，更不是传感器曝光调相。
- 无线 LOCK/8K LOCK：只调整 MCU 报告定时器相对于无线时隙的比较相位；`8K LOCK` 仅无线 8 kHz 且条件满足时启用，32 μs 只是试验起点。

`18:43=0x80`、`06:54`、`06:6D/6E`、`18:61/62`、`05:5B/61/6E` 的逐项证据与待确认项见 [FRAMESYNC_RESEARCH.md](FRAMESYNC_RESEARCH.md)。寄存器 CSV 记录的是原厂写入轨迹，不是数据手册，也不能说明物理延迟。

## 软件同步研究增补（2026-12-24）

详见 [SOFTWARE_SYNC_RESEARCH.md](SOFTWARE_SYNC_RESEARCH.md)。已经公开下载 XA25 v2.02 的 `.fw`（20,680 字节），但网页只把它以 8 字节块交给 bootloader；错误信息明确要求加密签名包，网页没有解密/验签逻辑，因此无法从包中提取 SensorLock 算法，也不能把 Nuvoton M483 的 XA25 镜像装到 ORCUS。EL1 的 Motion Sync、Smoothing Tuning、CPI Downshift Tuning 在公开逆向协议中只是配置字节，由 EL1 固件再映射，不能直接翻译成 ORCUS 寄存器；EL1 升级器的 FWFILE 载荷同样不可读。XA25 官方说明 SensorLock 是固件级传感器帧对齐，且与 Motion Sync 冲突；Motion Sync 本身是增加缓冲延迟的传感器内部算法，不是 SPI 同步。

Hyperdrako 的软件帧锁公开设计需要传感器 `MOTION` 引脚边沿作为相位反馈，并每读调制 `07:42` U，附带写入保护带与停帧恢复；ORCUS 目前没有找到对应的相位观测和热路径写入证据。因此 β7 **不新增**未知寄存器写入、Motion Sync 开关、逐读 U 调制或 EL1/XA25 载荷的移植；只修正接收器已有的原始 SOF 捕获字段。当前 ORCUS 上已有证据的“软件侧同步”仍仅是读取/报告定时器层面的有线 SOF 调相与无线 LOCK/8K LOCK；接收器 SOF 捕获目前是只读时间来源，不是无线相位闭环；三者都需要实机波形和延迟验证。

## 无线 LOCK 与 8K LOCK 试用

在「无线」页打开 `8K LOCK` 会同时开启 `LOCK`；提前量不在 16–54 μs 时自动填入 32 μs，各无线档共享该提前量。本开关不切换 USB 回报率。建议先点「仅本次应用」，切回无线 8 kHz 测试，确认后再「应用并保存」。原厂 8 kHz 比较值为 115；β4 起仅在显式启用且无线、时钟、档位条件满足时采用 125 μs 周期，读取比较值为 `125 − 提前量`，条件不满足则走原厂或回退路径。

`0` 表示无线 LOCK 的自动 80 μs；1/2/4 kHz 上限分别约 492/242/117 μs。提前量越大读取越早，但过高可能落入前一时隙；没有实测最优值。若出现跳点、间歇断报、休眠唤醒异常或卡顿，关闭 8K LOCK 并保存。`ABS` 默认关闭，需配套 SUPER 接收器；它用累计位移恢复漏包净位移，无法还原中间轨迹与时刻。

## 有线 USB SOF 试用

1. 在「有线」页勾选对齐，先以 48 μs 点「仅本次应用」。48 μs 是试验起点，不是最优值；默认关闭，与无线 LOCK 的提前量独立。
2. 支持原厂 1/2/4/8 kHz 档。移动鼠标同时点「刷新读数」，检查 SOF 参考帧与 SPI 启动计数是否变化；计数为 16 位，会自然回绕。一次估计误差 ≤3 μs 不能证明长期稳定。
3. 可比较 32/48/80 μs 或 16–110 μs；值越大采样越早。观察慢移、快速移动、点击、滚轮、抬起、休眠唤醒、切换回报率和插拔。若卡顿或计数停滞，关闭并应用；未确认前只做临时应用，断电可恢复板载值。

共享报告定时器同时服务按键、滚轮任务，相关周期仍需实机回归。界面读数来自中断和 DMA 启动后的软件时间戳，不能代表端到端延迟或曝光相位。

## 高级配置器（OrcusConfig10.exe）

原生 C# WinForms 风格与 ViperConfig4 一致，支持 `--preview-offline` 离线生成界面预览。退出旧 GUI 后用 USB 直连鼠标；手感、寄存器、FPS、有线、无线、消抖等页分别提交本页内容。

- 「仅本次应用」在断电重启后恢复板载值。「应用并保存」会把设备上的全部高级设置写入，包括其他页之前临时应用的设置；其他页尚未提交的编辑不会写入。重新读取会丢弃未应用的编辑。连续写入若中途失败，前面已应用的选项可能保留，请重新读取。
- 消抖页可读取三个原生配置档并修改 `PRE / POST / PLOCK / RELOCK`（0–255 ms），由原厂机制安排保存；不会切换当前活动档。过低的消抖可能造成误触或连击。
- 监测页可按需读取 24 个白名单传感器地址（含 `05:44/4A/60`、`06:54/6D/6E`、`18:61/62`、`18:40/41/43/46`、`06:57`、`00:00/0F/10`）。`05:5B/61/6E` 不在快照白名单，本版不新增读取或写入路径。
- 操作失败时保留最后显示并禁止写入，重新读取成功后恢复按钮；有线“刷新读数”为只读，不会覆盖寄存器编辑；切换主题保留未应用编辑；滚轮不会误改数值框。

## 安装、回退与恢复

1. **备份与恢复路径**：开发环境已有 β5 发布目录、源码及两份官方 0.0.1.9 恢复包的独立备份（`D:\Orcus\backup-before-beta6-20261224-131116`，含 SHA-256 清单）。恢复固件使用对应型号的官方 0.0.1.9 升级器；官方工厂包可能启动即刷，请先核对窗口中的型号和 PID。不要删除原有恢复文件。
2. **接收器**：β10 的接收器修正只在 CPURAD，CPUAPP 保持原厂字节。建议先插 Crystal 8K，运行 `01` β10 接收器升级包并等待 PASS；即使已刷 SuperLamzu RC1，也建议按同一流程更新，才能得到修正后的 SOF 捕获字段与精简后的状态 6 调度。
3. **鼠标**：关闭配置软件，用 USB 数据线直连鼠标，运行 `02-...ZERO-beta10.exe`，确认窗口为 `ORCUS H20 8K Mouse ZERO beta10`，点击 Update，保持供电直到 PASS；不要中途拔线、休眠或断电。升级器不备份、不自动回滚。完成后打开 `OrcusConfig10.exe`。
4. **回退**：降级到 β5/β4 或更早前，先在 FPS 页选择普通预设、在手感页选择普通档，关闭 8K LOCK，再「应用并保存」。β5 自定义档位或精细记录借用原记录字节，旧固件可能拒绝整条记录；降到 β2 或更早还要关闭有线 SOF。恢复原厂手感可选原厂预设并保存；恢复原厂固件使用官方升级器。设备无法枚举时停止重试并联系厂商。

## 实现与验证范围

- 0.0.1.9 鼠标 SPI 传输 `0x0E06DA7C` 经 `0x23006D04` 取 SPIM130 基址；启动初始化 `0x0E06D8EE–0x0E06D900` 选择分频 2。按 Nordic 外设定义，SPIM130 为该实例上至 8 Mbps 的规格，β7 保留原厂分频与 DMA 路由，不设置 16 MHz、不切换 SPIM120（未确认板级管脚/DMA 路由）。
- USB IN 描述符 `bInterval` 已为 1；本版未提高 CPU、SPI、USB 或无线时钟，未新增中断搬 SPI。未修改按键/滚轮原生功能代码，只通过共享报告定时器间接调相；硬件回归仍待做。
- 离线测试：`verify_release.py` 解包并逐字节比对升级包载荷与构建产物，执行 SLZ1 协议、原厂配方、FPS、手感、保存、快照、消抖、路径、有线 SOF、无线 LOCK、ABS 和接收器回归；`beta6_checks.py` 保持 4 项冷启动/启动重放、7 项精细记录边界；`beta7_checks.py` 新增 7 步接收器 SOF IRQ→回调序列，并与 stock CC0 语义逐项对照。接收器 callback 的 1080 项状态机用例与 7 项 IRQ 用例也已更新，不再把错误顺序写成期望值。仿真使用桩 SPI、参考帧与定时器模型，不能替代真实传感器/无线/PCB。
- 构建：在本目录运行 `build.ps1`（需要 `D:\SuperLamzu` 及其 `.venv`、`D:\Orcus`/`bin\stock` 官方 0.0.1.9 安装器、7-Zip、.NET Framework 4.8）；可单独运行 `build-gui.ps1` 编译 `release\beta10\OrcusConfig10.exe`。`stage.py` 从 SuperLamzu 源码复制到 `bin/source` 并依次应用 `zero.py`、`wired.py`、`radio8.py`、`fine.py`、`beta6.py`、`beta7.py`、`beta8.py`、`beta9.py`、`beta10.py` 与检查脚本；修改顶层生成器后需重新 stage/build，不要手改生成副本。`package-gui.ps1` 另用 `GuiRegression.cs` 编译并运行 EMULATE 窗体回归，确认主题重建保留草稿、异常后保留最后设备状态并禁用写入，并运行 `phase_loop.py` 与 `test_phase_trace`。输出在 `release\beta10`。
- β10 离线验证：接收器 1080 项 SOF 回调、7 项 IRQ、7 项 IRQ→回调序列、256 项速率解码、112 项无线比较值、**660 项状态 6 stock/patched 差分**、`phase_chain` 静态证据探针；鼠标 48 组理想 SOF 用例、190 步独立时间线、120 组配方/帧率组合；`verify_release.py` 逐字节比对升级包载荷与构建产物。全部是仿真/静态证据，`hardware_validated=false`。


### 后续纯软件 RF/GPIO 研究（未发布）
[PHASE_SOFTWARE.md](PHASE_SOFTWARE.md) 记录原厂已有的 RF 时隙伸长执行器、其序号与队列所有权危险、与真实 Thumb 路径结合的离线闭环，以及无须刷写的 GPIO 只读诊断入口。27 项离线测试已通过；传感器逐帧状态和曝光控制、运行态 RF/SOF 观测仍未证实。当前 β10 的固件和默认设置保持不变。

## 后续实机证据
经用户许可，实际有线 ZERO β7 完成四轮共 200 个 GPIO 快照；P0.08 静止 0/100 低电平，移动 17/100 低电平。第一轮移动未达到预设 20% 保守阈值，仍为优先研究线索而非已确认 MOTION/帧时钟。详见 [PHASE_LIVE.md](PHASE_LIVE.md)。该次仅查询已确认版本及原厂 GPIO GET，没有改配置或刷机；β10 实机仍未验证。
## P0.08 独立实机复测与被动候选证据
见 [PHASE_REPEAT_RESULTS.md](PHASE_REPEAT_RESULTS.md)：用户确认完整六轮及抬起时光标不动。静止0/183低、移动43/181低、抬起0/182低；两个预注册数值门槛通过，是有效表面追踪相关线索，非逐帧证明。仅内存验证安全recipe池可容纳被动夹取/一致性发布候选，且14B记录不超出现有15B算术尾部；44项离线phase回归及现有构建全套过。RAM独占、GPIO真实方向、观测挂钩、SOF/RF和曝光控制仍未证实，未安装、未刷写或启用新功能。
## 独立实验观测固件 MOTION-OBS-E1（未刷写）
[PHASE_OBS_E1.md](PHASE_OBS_E1.md) 记录用户授权准备的鼠标only、手动更新实验包、严格的一次性方向/GRTC观测GET及完整离线验证。已生成独立 release/ORCUS-H20-8K-MOTION-OBS-E1-MOUSE-ONLY.zip；47项phase单测和全套已有/29组新Thumb回归通过。没有运行updater或更改原正式β10、接收器或用户实际β7。不是SensorLock，不宣称实机提速，安装风险与β7恢复步骤见包内README。
