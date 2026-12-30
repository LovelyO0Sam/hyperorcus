# ORCUS ZERO 后续研究：07:40 时序门控、第三方真实帧锁证据与剩余硬件门槛

日期：2026-12-25。适用基线：鼠标 W4、Crystal 8K 接收器 R4、Control Studio V3。
性质：只读源码核查、原厂指令离线重放和公开资料核对。**没有访问设备、采样、写寄存器、刷写或更改现有发布包。**

> **型号信息更正（2026-12-25，用户确认）：PAW NEXT I 是定制 PAW3955。** 此前依据公开资料保留的“不能确认是否为 PAW3955”判断撤回。本报告中关于传感器家族、可行性优先级和 G1 的表述已按此修订；该信息目前属于用户领域确认，并非厂家随附 datasheet。

## 结论先行

1. **仍未找到可直接、安全移植到 ORCUS 的完整 SensorLock 实现。** 用户确认 PAW NEXT I 是定制 PAW3955，使“SensorLock 是否在传感器家族上可行”的型号疑问基本消除：XBAB 明确把 PAW3955 列为适用对象。但 ORCUS 的观测路径、定制参数和安全写入窗仍未实测，本轮没有生成新固件、新控制面板或新回退包。W4、R4、V3 保持原样。
2. **新增本地证据：** 原厂 0.0.1.9 的 84 个非空启动/配方执行中，Bank `07:40` 只出现 `0x41 → 0x40` 的“整段配置括号”；`07:42`、`06:53/62` 的改写都位于括号内。原厂启动的 Bank 07 序列与公开 PAW3950 SDK 初始化组逐项一致。它把 `07:40.bit0` 证实为“时序配置期间被置位、配置结束后清零”的控制位，**没有证实它是曝光触发、逐帧锁相或 SensorLock 执行器。**
3. **一个需要关注的差异：** 现有 ZERO FPS 功能在原厂配方结束后直接改 `06:53 / 06:62 / 07:42`，没有再建立 `07:40=0x41 → 0x40` 括号。读回成功不能证明物理帧时序安全；在进一步高频写入之前必须先确认这一点。
4. **公开项目已出现真实帧锁的可运行级证据，但不是 ORCUS 或 XBAB 的证据。** Hyperdrako `dev` 的 PAW3950 + nRF54H20 项目以 `MOTION` 硬件捕获为相位反馈、以 `07:42` 为周期执行器，报告了 18–21 µs 的“运动边沿→读取”数据年龄和多次上电锁定；同一记录也保留罕见停帧。其平台地址、增益、保护带和校准流程不可复制到 ORCUS。
5. **多核和继续压指令不是主要路线。** CPURAD 固定 256 MHz，全部直接热路径移到 320 MHz CPUAPP 的理想上限只有 0.175 µs，且尚未计 IPC；SPIM130 的硬件上限仍是 8 Mbps。它们与 8 kHz 的 125 µs 周期、每报告 2/3 帧 aliasing 不在一个量级。真正的收益仍只能来自“每报告恰好一帧”的曝光帧相位控制。

## 1. 已核查的既有证据（不重复分析）

| 既有结论 | 依据 | 本轮处置 |
|---|---|---|
| Viper 8K Mode A 是 40 次 SPI burst 的原厂传感器训练，不能直接移植 | `SENSORLOCK_VIPER_SPI_TRAINING_EVIDENCE.md` / `phase_viper_spi_training_readonly.py` | 沿用；未重跑 Viper 指令 |
| ORCUS 的 `18:41` 是 LOD preset 路径；`18:40` 无原厂写入，无 Viper 训练循环 | `SENSORLOCK_ORCUS_RUNTIME_BANK_EVIDENCE.md` / `phase_orcus_native_lod_bank_audit.py` | 沿用；未触碰相关寄存器 |
| P0.08 与有效表面运动相关，最可靠实机证据是移动 43/181 低、静止 0/183 低、离垫 0/182 低；不是逐曝光帧计数 | `PHASE_REPEAT_RESULTS.md` / `PHASE_LIVE.md` / `PHASE_OBS_E1.md` | 沿用；不再重复 5 Hz 采样 |
| E2 显示 GPIO→GRTC 软件位图门槛、GRTC CC7/13/14 仍在软件可分配集合，但不能证明 GPIOTE Event 权限、跨域桥或运行期所有权 | `PHASE_EDGE_NEXT.md` 第 7–9 节 | 沿用；未申请资源或启用捕获 |
| 接收器 SOF TIMER 的 START 无静态生产者，`STATE+13/14` 无已证消费者；原厂只有开环 RF 时隙调度 | `SENSORLOCK_GAP.md` 第 3–4 节 | 沿用；未强启 TIMER131 |
| 0xAA RF 伸长执行器缺安全 pending 所有权、可靠 ACK 反馈与恢复生命周期 | `PHASE_SOFTWARE.md` / `phase_rf_ack_lifecycle.py` | 沿用；未启用无线闭环 |
| CPURAD 256 MHz 固定；CPUAPP 最高 320 MHz；主要实时路径在 CPURAD；SPIM130 8 Mbps | `MULTICORE_FEASIBILITY.md` / `phase_multicore_budget.py` | 本轮仅复核预算输出，无新实现 |
| W4/R4 是离线真实 Thumb 对比后的普通报告路径微优化；没有实机刷写或端到端延迟数据 | `release/LOW-LATENCY-W4-R3/W4-R3-manifest.json`、`release/LOW-LATENCY-R4/R4-manifest.json` | 哈希已复核；不作为 SensorLock |

发布物 SHA-256 本轮只读复核：

- `ORCUS-H20-8K-W4-MOUSE-ONLY.exe`：`76160f74ca2f06d74e4f49ef65c73f1bf9c8d4352168e402ec05375aa2d89eb9`（与 W4 清单一致）。
- `CRYSTAL-8K-R4-RECEIVER-ONLY.exe`：`aa840b4dd147d82b410df1bd2aaa8842dc234fe5c8c7cae3a11d1429f81ec809`（与 R4 清单一致）。
- `OrcusCtrlStudioV3.exe`：`1ae306f8fb731b0b2a7f2ce2eef45a444a5c220d36d9235e8d6ea7e4712a4bc7`（与 V3 `SHA256SUMS.txt` 一致）。

## 2. 本轮新增本地证据：Bank 07 时序门控审计

### 2.1 方法与复现

新增 [phase_sensor_timing_gate_audit.py](phase_sensor_timing_gate_audit.py) 与 [test_sensor_timing_gate_audit.py](test_sensor_timing_gate_audit.py)，输出 [sensor-timing-gate-audit-20261225.json](measurements/sensor-timing-gate-audit-20261225.json)。

- 输入是原厂鼠标镜像，SHA-256 `a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed`。
- 通过现有 Unicorn 环境执行真实 Thumb 代码；每次 SPI 读固定返回 `0x00`、`0xA5` 或 `0xFF`，只记录 SPI 写轨迹，不执行真实外设访问。
- 覆盖：启动 1 个、7 个 flash recipe、`DISPATCH` 的全部 8 mode × 4 variant（其中 20 个非空、12 个空分派）；每个读桩值 28 个非空脚本，共 **84 个非空执行轨迹**。
- 同时解析公开 PAW3950 SDK `paw3950_sdk_modes.c`（SHA-256 `2414064cc6d1938819870cfd4583c6be44cdbc33aa961089360c6f23c1e54334`）的 Bank 07 写组做结构对照。

复现命令（只读，不打开 HID）：

```powershell
cd D:\code\ViperV4Pro-OpenConfig\OrcusConfig
D:\SuperLamzu\.venv\Scripts\python.exe -B phase_sensor_timing_gate_audit.py `
  --sdk D:\code\xa25\paw3950_sdk_modes.c `
  --output measurements\sensor-timing-gate-audit-20261225.json
D:\SuperLamzu\.venv\Scripts\python.exe -B -m unittest -v test_sensor_timing_gate_audit.py
```

### 2.2 结果（E1 离线指令轨迹）

| 审计项 | 结果 |
|---|---|
| 非空原厂脚本 / 读桩值 | 28 × 3 = 84 |
| Bank 07 `0x40` 写入 | **每条脚本恰好两次**：时序配置前 `0x41`，末尾 `0x40` |
| 其他 `0x40` 值 | 未出现；`0x40` 的 bit0 以外位保持 `0x40` |
| `07:42` 等 Bank 07 时序写 | **全部位于 `0x41` 与 `0x40` 之间** |
| 除 `0x40/41/42/43` 外的 07 组 | 各脚本中同一括号内还写 `0x4A=0x08`、`0x51=0x16`、`0x53=0x04` |
| 原厂启动 Bank 07 序列 | `40=41, 41=0F, 42=28, 43=00, 4A=08, 51=16, 53=04`，末尾再 `40=40` |
| 与公开 PAW3950 SDK 初始化组 | 上述 7 项**逐项、顺序相同**，SDK 随后亦以 `07:40=0x40` 结束 |
| 模拟分支中出现的完整 `(07:42,06:53,06:62)` 组合 | `(14,03,02)`、`(25,01,01)`、`(28,01,01)`、`(28,03,01)`（十六进制） |

对后三寄存器的解释仍需保持层级：`07:42` 是公开 PAW3950/3955 资料中的周期单位；既然用户确认 PAW NEXT I 是定制 3955，第三方 `U / slow=06:53 / fast=06:62`、名义周期 `U × fast × 1.25 µs` 的 PAW3955 模型应作为首选假设。按该模型，上述四组分别对应“变速 13.3–20 kFPS”“固定约 21.6 kFPS”“固定 20 kFPS”“变速 6.67–20 kFPS”。**即使传感器是定制 3955，这仍是第三方名义模型，不是 ORCUS 的实测帧率、步长、曝光周期或定制差异的验证。** 原厂启动轨迹在本次读桩下没有写 `06:62`，不把它补成假设值。

### 2.3 这条证据能说明什么、不能说明什么

能说明：

- 原厂并非把 `07:40` 当作普通只读状态；它确实在**每次 Bank 07 时序相关配置**时统一置位 `bit0`，配置完成后再清零。
- 原厂 ORCUS 的初始化在这一段直接复用了公开 PAW3950 SDK 同源脚本，这提高了“Bank 07 是传感器时序/配置空间”的同族证据等级。
- 若有人提议用 `07:40=0x41 → 0x40` 做逐帧控制，这个序列**形式上**确实与 Nuitfanee 设计稿相符；但原厂只把它跨度覆盖整段配置，不曾逐帧切换。

不能说明：

- `07:40.bit0` 是曝光开始/帧捕获触发，还是时序更新原子提交、暂停/恢复帧时钟、配置写使能，或其它复合用途。
- 每帧写 `07:40=0x41 → 0x40` 会生成一帧、对齐一帧或改变相位。那只在 Nuitfanee 的设计稿里出现，未有实现或硬件结果。
- 原厂 `07:42` 的数值在 ORCUS / PAW NEXT I 上的真实周期步长、生效时机、保护带或失锁行为。
- 该 bit 是否可高频写而不影响跟踪、功耗或唤醒。

### 2.4 对现有 ZERO FPS 功能的直接提醒

`zero.py:75-96` 的现有 FPS 功能在所有原厂配方执行完后，直接向 `06:53`、`06:62`、`07:42` 写入新值并读回；其生成事务表位于 `bin/source/superlamzu/advanced.py:464-512`，其中同样没有 `07:40` 写命令。也就是说，**没有再设置和清除 `07:40.bit0` 配置括号**。在本次捕获的 84 条原厂轨迹中，`07:42` 从未在括号外被写入。这构成一个此前未单列的“寄存器写序差异”，不是已经证明的故障：

- 原有测试和用户可观察到的功能不能替代对物理帧时序的验证；读回仅证明 SPI 值相等。
- 在此差异被解释之前，不应把同一路径扩展为逐帧 `07:42` 闭环，也不应擅自写 `07:40` 给旧功能“补门”。至少要单独验证：无括号写入是否同样生效、是否改变帧相位、是否造成停帧，以及括号在 ORCUS 上是否必要。
- 这条提醒来自本次源码轨迹，不是官方文档、不是实机缺陷报告，也不改变 W4 已发布包。

## 3. 公开资料和第三方进展更新

| 来源 | 证据类型 | 能支持什么 | 不能支持什么 |
|---|---|---|---|
| [XBAB SensorLock 原文](https://xbabtech.com/blog/sensorlock/) | 官方项目方文章；E2 | 其目标是 USB 轮询、无线、SPI、传感器帧捕获四级同步；声称 PAW3950/3955 上每 8K 报告恰好一帧；报告有线 37 µs、无线 80 µs，文中约 28 µs 帧处理 + 5 µs SPI | 未公开寄存器、反馈信号、写入时序、保护带和恢复流程；不是 ORCUS 的测量或说明 |
| [Hyperdrako dev 变更记录](https://gitlab.jaceee.dev/open/hyperdrako/-/raw/dev/CHANGELOG.md)、[延迟说明](https://gitlab.jaceee.dev/open/hyperdrako/-/raw/dev/README_latency.md)、版本 `0.5.2-alpha.10` | 第三方公开源码与作者记录；E2，未经本轮独立实测 | 在 PAW3950 + nRF54H20 上存在可运行的帧相位闭环：`MOTION` 边沿硬件捕获 → PI + 一阶 sigma-delta → 改写 `07:42`；记录了 30/30、24/24 等上电锁定数据和约 18–21 µs 的边沿到读取年龄；说明了启动时钟校准、写入保护带、模式脚本重设 P 后重新学习 | 不是 ORCUS；其数据年龄不是 XBAB 的“曝光→USB”37/80 µs；同一记录仍有约 8–10 分钟出现 1–2 次停帧/重置的报告，不能称已稳健；其地址、寄存器表、保护带、增益和 0x6C 校准细节均不可照搬 |
| [Nuitfanee 设计稿](https://github.com/Nuitfanee/PAW3950-PAW3955-Frame-Sync) 及[中文全文](https://raw.githubusercontent.com/Nuitfanee/PAW3950-PAW3955-Frame-Sync/main/README.md) | 设计建议；E4。该仓库截至核查只有 `README.md` / `README.en.md` 两个文件、单次提交，没有固件/驱动代码、测试或硬件记录 | 面向 PAW3950/PAW3955 提出了可讨论假设：把 `07:42` 作周期执行器，把 Bank `07:40.bit0` 置/清与读取组合成每次“两写一读”，并讨论 USB/RF/SOF 两级相位和异常恢复 | 不能作为已验证实现：文中没有证明 bit0 是帧触发，也未给出硬件测得的锁定数据；它的参数和寄存器序列不能直接写进 ORCUS。但它比此前更贴近 ORCUS 的定制 PAW3955 家族，值得作为待验证假设保留 |
| [US12293031B2](https://patents.google.com/patent/US12293031B2/en)（PixArt，授权 2025-05-06，优先权 2023-09-22） | 官方公开专利；E2 方法级 | 描述了通过调整 reporting frame 之间的时间间隔把运动报告帧时间调到目标轮询时刻；允许在报告帧之间插入非报告帧、周期性/模式切换时调整、以参数变化百分比逐步逼近 | 是宽泛的方法专利，不提供 ORCUS / PAW NEXT I 的寄存器地址、引脚、具体控制器或产品实测；不证明 ORCUS 已采用，也不能替代上面缺失的相位观测和执行器数据 |
| 公开 `paw3950_sdk_modes.c`（本地 `D:\code\xa25`，哈希见上） | 公开 SDK 源文件；E2 | 原厂 PAW3950 初始化也以 `07:40=0x41` 开始、在后续 Bank 07 访问中以 `07:40=0x40` 收尾，并包含与 ORCUS 完全相同的启动组 | 不是 ORCUS 数据手册；用户确认 PAW NEXT I 是定制 PAW3955，不是 PAW3950。同族同址和相同初始化组只用于提出验证目标，不能推定定制后的逐帧语义或全部参数 |

补充判断：

- **用户确认 PAW NEXT I 是定制 PAW3955。** 结合原厂 `0x6E` 驱动分支和 `07:42/06:53/06:62` 的实际写轨迹，现在应把公开的 PAW3955 `U/slow/fast` 模型和 XBAB 对 PAW3955 的 SensorLock 声明作为第一优先参考。XBAB 的公开适用型号声明因而覆盖 ORCUS 的传感器家族；这是**家族可行性增强**，仍不是 ORCUS 已实现、可安全写入的证据。
- 定制 3955 仍意味着不能未经实测照搬公开数值：需要验证 ORCUS 的定制品在 `U` 步长、slow/fast 行为、MOTION 引脚与读取的关系、启动时钟校准、写入保护带和停帧恢复上是否与公开 3950/3955 相同。Hyperdrako 的 PAW3950 `MOTION → 07:42` 帧锁方法可作为第一迁移候选，但同样要在这颗定制 3955 上重新建立 plant 与安全边界。
- Hyperdrako 的 `07:42` 闭环和 Nuitfanee 的 `07:40` 两写一读不是同一个方案；本轮没有把任一方案移植到 ORCUS。
- `US12293031B2` 与普通的“固定整数 FPS”“SPI 校准读取时刻”有区别：它明确涉及报告帧时间间隔的调整，但这仍是**传感器帧时间目标**，不是“把现有 SPR 读完成时间当作曝光”的依据。

## 4. 离真正 SensorLock 还差哪些硬门槛

| 门槛 | 必须能证明的事 | 目前状态 |
|---|---|---|
| G1 型号与帧语义 | 用户已确认是定制 PAW3955；仍需 ORCUS 定制的帧捕获/上报结构、寄存器功能、支持模式和版本差异 | 型号疑问已消除；缺完整 datasheet、定制差异和实测验证，不能把全套 3950/3955 参数直接套用 |
| G2 独立相位反馈 | 在静止、移动、表面切换、抬起、睡眠唤醒时，有一个持续代表真实帧/曝光时刻的信号或计数，而非移动时才出现的状态 | 仅 P0.08 运动相关性；未证明逐曝光，GPIOTE/DPPI/GRTC 运行权限未证 |
| G3 相位执行器 | 能在合法时机改变帧捕获相位/周期，并测出响应曲线、生效延迟、量化步长、失败复位 | `07:42` 在同族平台有第三方证据；ORCUS 的 plant 响应未知；`07:40` 仅确认整段配置括号 |
| G4 写入安全与保护带 | 哪些帧内时刻不能写、写坏后如何检测并恢复、是否会停帧 | 第三方记录 PAW3950 写 P 可导致约 2.5 s 停走并在后续修复；ORCUS 无实机保护带数据 |
| G5 有线闭环 | 以真实 USB SOF + 真实帧反馈同时约束读取相位与传感器相位；使每 8K 报告对应固定一帧而不是 2/3 帧交替 | 现有有线 SOF 只调 SPI 启动时刻，没有传感器帧反馈；`phase_loop.py` 已量化其上限 |
| G6 无线闭环 | 两端统一时基、可靠关联/确认、SOF 到 RF 时隙到传感器帧的固定相位；ACK 校正确实送达且旧数据不生效 | 接收器 SOF 捕获无消费者、TIMER131 START 无生产者；0xAA 伸长缺安全所有权 |
| G7 生命周期 | 切换模式/回报率/DPI/有线无线、断连、低电、睡眠唤醒、读失败时无丢数据、无重复、无旧校正，默认关闭且可完全恢复 | 只有离线状态机与部分原厂函数仿真，无真机全链验证 |

**结论：G1 的型号不确定性已由用户确认解除，但 G2、G3、G4 仍缺 ORCUS 观测与实机参数，G1 的定制差异也未验证。** 因此当前不能生成 SensorLock 固件；这不是靠再编译一版微优化或 GUI 开关能解决的。

## 5. 延迟预算：为什么本轮不继续做“更多微优化”

### 5.1 数量级

- 8 kHz 的 USB 报告周期是 125 µs；每报告 2/3 帧交替带来的是整帧周期级（几十 µs）的年龄差。W4 在成功记录路径每条减少 64 条 Thumb 指令，R4 减少 78 条；即使按 256 MHz、每指令 1 周期的极理想模型，64/78 条仅约 0.25/0.30 µs，且不是实际 CPI。继续挤若干条指令无法消除帧年龄 aliasing。
- 原厂 SPIM130 = 8 Mbps，7 字节事务至少 56 bit 串行时间 7 µs，另加片选、DMA/IRQ 和传感器响应；更高时钟受硬件上限和板级约束。现有路径已经使用 EasyDMA，W4/R4 的收益是减少 CPU 路径上的少量指令与内存操作，不是把 8 Mbps 变为 16 Mbps。
- Hyperdrako 指出 `TIMER → DPPI → SPIM TASKS_START` 可移除约 1–4 µs 的软件启动尾，但 ORCUS 的 secure 资源归属/桥向/合法通道未证实。它属于 G2 之后的低延迟工程，不是当前可安全启用的开关。

### 5.2 CPURAD / CPUAPP 复核

本轮复跑 `phase_multicore_budget.py` 的独立数值模型：CPURAD 固定 256 MHz、CPUAPP 最高 320 MHz，以及原厂 SPI 8 Mbps 不变。以无抢占、每指令 1 周期、APP 与 RAD 同代码成本的最有利模型：

- 把全部 224 条 Direct 热路径指令移到 CPUAPP，最多只节省 0.175 µs；两方向 IPC 加同步合计超过 0.175 µs 就为负收益（每方向仅 0.0875 µs 的预算）。
- 只移 END/解码 131 条，最好仅省 0.1023 µs；Thread 路径 190 条全部移走也只省 0.1484 µs。
- 真实 IPC 需要两侧中断、共享内存同步、cache/内存序和生命周期管理，未计抢占；模型也显示几微秒 IPC 就可能把 8K 截止错过整周期。且无 CPUAPP 热路径工程或合法的共享端点授权。

所以本轮不新增“多核开关”、不移动 IRQ、不修改中断优先级或时钟，继续把 SPI DMA 和热路径留在 CPURAD。

### 5.3 当前可安全保留的低延迟边界

- 保留 W4/R4 的普通 HID 路径精简；它们没有改变 RF 协议、回报率、传感器、时钟或资源所有权，且仍只有离线验证。
- 保留现有有线 SOF 修正范围（−8..+7 µs）、48 µs 只是起点不是最优值；无线 LOCK/8K LOCK 默认关闭、按需开启。
- 不因为“想更低延迟”继续压低提前量或放宽自动修正：漏一次时隙就会多等一个 125 µs/其它报告周期；没有实机测量就不能把某个值称为最优。

## 6. 可加入控制面板的真实功能（建议，不在本轮生成 V4）

以下都只依赖现有已证读回/设置，不需要新固件，也不冒充 SensorLock：

1. **“时序写序与读数”只读卡片**：在已有的 24 项快照中，对 `07:40` 标注“原厂用于包住 Bank 07 配置：0x41→0x40；逐帧曝光触发未证实”，对 `07:41` 标注“同族启动常量，ORCUS 运行语义未知”，`07:42` 标注“名义周期单位/需实际测量”，`06:53/06:62` 区分“读回值”与“实际帧率”。数据用实际快照，不显示猜测。
2. **层级标签**：在 FPS、有线 SOF、无线 LOCK 页明确显示“这是名义参数/读取或报告定时器调相/无线时隙比较，不是传感器帧捕获锁相”。同步中心继续把 SensorLock 标为“研究中，无控制开关”。
3. **实验写序风险提示**：对自定义 FPS 写入展示上述“原厂括号存在、当前路径不写 07:40”的静态证据差异；不自动“修复”为写未知位，最多显示提醒和指向研究文档。
4. **可复制/导出的只读诊断**：把已读取寄存器快照、SOF 状态/计数、当前模式、firmware 识别位、时间戳导出为 JSON/CSV，便于同条件 A/B；不新增高频查询、不在后台轮询，也不把主机 GET 耗时当作延迟。
5. **验证状态字段**：对 W4/R4/V3 包继续显示 manifest 的 `hardware_flash_tested=false`、`physical_latency_measured=false`、`native_sensorlock=false`，避免把“离线测试通过”显示成“硬件验证”。这可由面板读取随包清单实现；不凭版本号臆测已刷的是 W4/R4。

不建议加入：无依据的 SensorLock 开关、每读/每帧寄存器写入、多核/IRQ 迁移开关、CPU 频率或欠压调节、把未证实的 07:40 当帧触发按钮。这些会制造虚假功能并可能破坏正常输入。

## 7. 下一步（只有获得新证据才进入固件）

1. **保持现状**：不刷 W4/R4 之外的新版本，不改现有恢复文件。W4/R4/V3 保持已验证的离线边界，现有回退包不动。
2. **先补 G1/G2 的硬件证据**，优先级从高到低：
   - 用不依赖被改固件的外部仪器（高采样逻辑分析仪/示波器、传感器 LED/Rail 或 MOTION + NCS + SOF）测量原厂固件下的真实帧周期和读/帧相位；确认 P0.08 是否随每个曝光/帧产生与 SPI 无关的边沿。只在能恢复的实验机上做，当前未执行。
   - 若外部结果确认 P0.08 是逐帧信号，再核对 GPIOTE130 →（原厂合法路由）→ GRTC/TIMER 的资源所有权、读权限、桥向和可逆清理；先做只读单次捕获，不做常驻每帧 IRQ。
   - 既然 PAW NEXT I 已确认是定制 PAW3955，优先取得 LAMZU/PixArt 的 PAW3955 帧时序/曝光执行器正式资料及 ORCUS 定制差异说明；同时可用公开 3955/3950 资料形成待测假设，但在 ORCUS 上实测之前不把数值、增益、步长和阈值直接写进去。
3. **只有 G1–G4 通过后，才设计默认关闭的帧锁原型**：先固定单一回报率、单一模式、固定工作点；用读回+外部波形/光学确认 plant；先低频、保护区写入，观察是否停帧；再考虑 PI/积分/跳变捕获。参考 Hyperdrako 失败历史，任何每读 `07:42` 写入都必须在具备写保护、恢复和充分回归前禁止。
4. **有线/无线闭环分开验收**：有线先证明 SOF→SPI→帧捕获相位；无线另外要求接收器 SOF 生产者/消费者、ACK 所有权和双端时基一致。不要因为 SOF 读取调相或无线 LOCK 稳定就跳级宣布 SensorLock。
5. **候选发布门槛**：确认 `hardware_flash_tested`、`physical_latency_measured`、`native_sensorlock` 才有资格改标；在此之前只保留研究名称。只有当实测证明一帧/报告的相位锁定和回退可靠后，才另行生成独立固件、控制面板和完整回退包。

## 8. 本轮文件与验证

- 新增只读审计：[phase_sensor_timing_gate_audit.py](phase_sensor_timing_gate_audit.py)（SHA-256 `b1f0c86e067f1072006aef5d42c354f13809f98a3cf3674ed67ca92c6ef3a7a5`）
- 新增测试：[test_sensor_timing_gate_audit.py](test_sensor_timing_gate_audit.py)
- 新增机器可读证据：[sensor-timing-gate-audit-20261225.json](measurements/sensor-timing-gate-audit-20261225.json)（SHA-256 `8e4ca57fa48f4ca3ed40834025163e0abd2cfb62a2b5068e6de7552fe9f60b19`）
- 本轮测试：新增 11 项单元/离线审计测试通过；相同输入重复生成的 JSON SHA-256 一致；W4/R4/V3 发布物哈希复核一致；`phase_multicore_budget.py` 数值模型自检通过（`hardware_measured=false`）。
- 边界：以上均为源码/离线证据。**没有新增实机验证；W4/R4 的 `hardware_flash_tested=false`、`physical_latency_measured=false`、`native_sensorlock=false` 不变。**

## 9. 参考链接

- https://xbabtech.com/blog/sensorlock/
- https://xbabtech.com/blog/firmware/
- https://patents.google.com/patent/US12293031B2/en
- https://gitlab.jaceee.dev/open/hyperdrako/-/raw/dev/CHANGELOG.md
- https://gitlab.jaceee.dev/open/hyperdrako/-/raw/dev/README_latency.md
- https://github.com/Nuitfanee/PAW3950-PAW3955-Frame-Sync
- https://raw.githubusercontent.com/Nuitfanee/PAW3950-PAW3955-Frame-Sync/main/README.md
- https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/app_dev/device_guides/nrf54h/ug_nrf54h20_architecture_cpu.html
- https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/app_dev/device_guides/nrf54h/ug_nrf54h20_architecture_ipc.html
