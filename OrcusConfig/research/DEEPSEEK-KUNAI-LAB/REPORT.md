# tekkusai Kunai 固件公开面研究与 ORCUS PAW NEXT I 兼容性判断

日期：2026-12-28  
对象：`OrcusConfig/kunai-firmware` 中的 tekkusai Kunai 官方更新文件，以及同页公开的主机端设置/更新 Web 应用。  
对照：LAMZU ORCUS ZERO（nRF54H20 + 用户确认的定制 PAW3955「PAW NEXT I」）的既有项目内证据。  
性质：**纯离线、只读、公开面研究**。未解密、未尝试密钥或签名恢复、未修改原文件、未访问设备/调试口、未刷机、未生成固件。  

## 0. 结论先行

1. **这批 Kunai 更新文件不能提供可读的 SensorLock 固件实现。** 97.49 release 使用 `KUNAIUP3` 签名/保护封装；96.86–97.49 tester 的 `compx` 路由从 `+0x2000`（Nordic）或 49 字节报告帧中重组出的载荷仍是高熵、16 字节对齐、没有可用 ARM 向量表的数据。主机端源码明确说明“stored bytes as they are”发送、由 loader 持有 transport key、由 loader 检查 signature/keys。可证实的是**对主机不透明的受保护载荷**；具体密码、压缩或签名算法未在本次范围内分析，也不应尝试恢复。
2. **公开资料能证实 SensorLock 的对外声明和版本节奏，但不能证实其内部控制环。** 97.47 Web 发布说明写有“Major SensorLock improvements.”；97.49 发布说明声称 8 kHz 无线“sensor to USB”从原始测试的 79.1 µs 降到 72 µs，并称唤醒后更快恢复追踪。XBAB 的公开文章称 8 kHz 时每份 USB 报告恰好包含一帧传感器数据，Kunai 无线从帧捕获到对应 USB 轮询约 80 µs；文章同时明确完整机制尚未公开。以上均为项目方声明，**不是本实验室的实机测量，也不是硬件/寄存器级实现证据**。
3. **“逐帧曝光反馈”与公开证据不匹配。** 网页端确实公开了 `Fast Shutter`（帮助文本明确说缩短每帧曝光）和有线 `Sensor View` 的 16 位 `exposure` 诊断量。但 `Sensor View` 的 `Status` 是“自上一次 Status 以来”的读取聚合；主机注释称无图像抓取时约每 1 ms 读取一次，每次 Status 可能覆盖一次或数次读取。字段中没有帧号、时间戳、相位误差、控制量、SPI 日程或重试事件。**公开面能证实传感器/诊断路径存在曝光数值，不能证明 SensorLock 读取、闭环使用它，或它按帧更新。**
4. **实际相位控制、SPI 读取时序和停帧恢复都未被本批文件证实。** 未恢复任何可执行的传感器初始化/运行时脚本，因而不能给出寄存器、写入时刻、写保护带、相位反馈信号、控制增益、读命令/SCLK/CS 时序、超时阈值、看门狗或恢复状态机。XBAB 文章只描述了早期 SensorLock 在部分表面可能让传感器完全停帧、改变模式时存在不兼容，以及完成可靠实现需要大量工作；没有恢复流程。97.49 的“唤醒后更快恢复追踪”也不是停帧检测/恢复的证据。
5. **`recovery_files.signed.chip.mouse.*` 不是运行时停帧恢复。** 它们是 15 份完整签名更新镜像，主机注释说明用于更新/维修时 chip 处于 recovery loader、且设备接受的 manifest 属于 `supported_newer` 的情况。其 manifest 序列号为主镜像之后的新序列，属于更新事务的恢复，不是 SensorLock 的控制面。
6. **与 ORCUS 的兼容性：只能给“同传感器家族的可行性增强”，不能给“实现可移植”。** 公开 XBAB 文章把 Kunai 的 SensorLock 对应到 PAW3955；ORCUS 的 PAW NEXT I 被项目记录为用户确认的定制 PAW3955。两者在传感器家族上可能重叠，这支持“PAW3955 上做固件帧相位控制并非不可能”。但 Kunai 鼠标包目标为 **nRF54L15_8K**、接收器包为 **nRF54L05_8K**，ORCUS 为 **nRF54H20**；更新封装、射频链路、厂商 SDK 和板级资源均不同。**没有证据支持把 Kunai 的任何寄存器值、SPI 序列、相位算法、反馈来源、保护带或停帧恢复逻辑直接写入 ORCUS。**

**建议 Dot 的整合口径：** 把本报告作为“Kunai 公开证据边界与产品声明”来源，不据此新增 SensorLock 控制、寄存器写、固件补丁或面板开关；特别避免把 `Fast Shutter`、`Sensor View` 的曝光值、更新用的 `recovery_files` 与 SensorLock 混为一谈。

## 1. 证据分级与边界

| 等级 | 含义 |
|---|---|
| V | 本地文件的直接静态/结构事实，或本次确定性脚本输出 |
| D | 产品方/项目方公开声明（网页、XBAB 文章）；本实验室未独立实测 |
| P | 第三方公开设计/实现资料；不是所给 Kunai 固件 |
| H | 有依据的推测，明确未证实 |
| U | 当前未知；需要新的授权资料或硬件测量 |

本次没有使用 `capstone`/Unicorn 模拟或任何解密、密钥恢复、签名伪造、原文件修改、设备访问、刷写。`analyze_kunai.py` 只解析明文头/公开 manifest 字段、做哈希与表面统计；受保护载荷按不透明字节处理。完整机器证据见 [firmware_inventory.json](evidence/firmware_inventory.json) 与 [host_surface.json](evidence/host_surface.json)。

## 2. 格式、版本与公开可分析范围

### 2.1 来源快照

| 项目 | 值 | 依据 |
|---|---|---|
| 主机页面元数据 | product-version `3.0.0`，build `0bfa2ee55c28` | HTML meta，V |
| 主机 HTML SHA-256 | `491940fc9be423881cc1ef16cb51861fe95eefbe468227bbe6aad74be0f78ec7` | V |
| 发布表 JSON SHA-256 | `ec0ae3c061c104884bc274afa840aa145d2ae10e9f43cc5385df90a4383da3c4` | V |
| 发布表一致性 | 内嵌 `Releases` 与 `releases-manifest.json` 解析后完全一致；5 行 | V |
| 磁盘 .bin | 35 个物理文件，32 个唯一内容哈希 | V |
| 哈希/长度核对 | 35/35 与发布表一致；缺失 0、额外 0 | V |

`3.0.0` 是页面快照元数据，不是鼠标固件号；设备固件号在包头上分别是 `96.86`、`97.47`、`97.48`、`97.49`。

### 2.2 版本/路由矩阵

| 固件行 | channel / route | 鼠标 Nordic | 接收器 Nordic | USB 芯片 | 文件数 | 说明 |
|---|---|---|---|---:|---|
| 96.86 | release / kunai | `NRF54L15_8K` | `NRF54L05_8K` | 49 字节报告 | 4 | 旧 `ComUsbUpgradeFile` 路由 |
| 97.47 | tester / compx | `NRF54L15_8K` | `NRF54L05_8K` | 49 字节报告 | 4 | tester |
| 97.48 | tester / compx | `NRF54L15_8K` | `NRF54L05_8K` | 49 字节报告 | 4 | tester |
| 97.49 | tester / compx | `NRF54L15_8K` | `NRF54L05_8K` | 49 字节报告 | 4 | tester；鼠标文件名仍为 `.nordic.mouse.huano` |
| 97.49 | release / signed3 | `KUNAIUP3` | `KUNAIUP3` | `KUNAIUP3` | 19 | 4 份主镜像 + 15 份 USB 芯片鼠标更新恢复镜像 |

**纠错：** 旧来源说明将 Nordic 概括为 nRF54L15；实际 4 个 `compx` 行的鼠标目标均为 `NRF54L15_8K`，接收器目标均为 `NRF54L05_8K`。接收器不应被当作 nRF54L15。

重复内容只有两组：97.47/97.48 的 USB 芯片接收器包相同；97.47/97.48/97.49 tester 的 USB 芯片鼠标包相同。因此 35 个物理文件对应 32 个唯一哈希，与来源快照说明相符。

### 2.3 三种封装

#### A. `compx` Nordic：`ComUsbUpgradeFile`

- 头固定 `0x2D0` 字节；`+0x04` header size、`+0x08` firmware length、`+0x0C` next header、`+0x10` BCD 版本号；`+0x57` 目标名。
- 头校验：`stored == (0x5555 - sum(header[8:0x2D0])) & 0xFFFF`；8 个头全部通过。
- `+0x2D0..+0x1FFF` 全零；载荷从 `+0x2000` 开始，长度等于 `+0x08`；单组件，`next=0`。
- `+0x1D9` 的 13 字节 B0 模板格式有效；主机 `nordicFrames()` 直接从此头取 B0，再对 `+0x2000` 起的存储载荷按每 32 字节发 B1/B0/C1。**主机不做固件解密。**
- 鼠标/接收器目标名、版本号与行一致；B0 模板中的内容长度不总是等于 `+0x08` 的载荷长度，主机将它按 16 字节向上取整后发送，取整结果等于 `+0x08` 的载荷长度。这是更新分帧/填充细节，不提供可读代码。

#### B. `compx` USB 芯片：49 字节报告序列

- 文件长度恰为 `49 × N`；首帧 `06 B0`，后续为 `06 B1 (C0|C1)`，`offset = big-endian bytes[5:9]`、`count = byte[3]`、载荷在 `[17:17+count]`。
- 本次 8 个文件全部通过帧类型、顺序、偏移和长度检查；重组后的载荷长度均为 16 的倍数。
- 主机 `cxFrames()` 只验证并原样发送这些帧，不在主机端解密。载荷同样没有可用 ARM 向量表。

#### C. 97.49 release：`KUNAIUP3`

- 前 256 字节是 manifest；按主机 `manifestOf()` 可读的公开字段解析，不做密钥/签名验证。
- 正文从偏移 256 开始，长度是 manifest `+0x14` 的 `length`；文件长度符合公开公式 `256 + length + 16 * ceil(length / 256)`。
- 主机把 manifest 和后续全部字节按原样交给 loader；页面注释写明“loaders check the signature, the keys and the floor”。本脚本只检查了“与发布表哈希一致”和 manifest 的公开结构，**没有验证签名真实性**。

| 97.49 主文件 | chip / role | 设备版本 | 正文长度 | sequence / generation / profile | 文件长度 |
|---|---|---:|---:|---|---:|
| `files.signed.nordic.mouse.bin` | `0x15 / 1` | 97.49 | 154272 | 30 / 0 / 1 | 164176 |
| `files.signed.nordic.dongle.bin` | `0x05 / 2` | 97.49 | 101040 | 30 / 0 / 1 | 107616 |
| `files.signed.chip.mouse.bin` | `0x64 / 1` | 05.01 | 42848 | 14 / 0 / 1 | 45792 |
| `files.signed.chip.dongle.bin` | `0x64 / 2` | 05.29 | 44880 | 30 / 0 / 1 | 47952 |

15 个 `recovery_files.signed.chip.mouse.*` 的 chip/role/设备版本/profile 与主 USB 鼠标镜像相同，sequence 为 15、16、17、19–30；主机只允许把 `supported_newer` 中且 tuple 大于默认文件的 manifest 用作 recovery。它们对应更新/维修链路，而非传感器运行时恢复。

### 2.4 可执行逻辑为何不可读

本次对从每个封装中可公开抽出的载荷做了以下表面统计（完整逐文件值见证据 JSON）：

| 封装 | 数量 | 载荷熵范围（bits/byte） | 可读 ASCII 串（保守启发式，≥8 字符） | 合理 ARM 向量表候选 |
|---|---:|---:|---:|---:|
| `compx` Nordic | 8 | 7.9881–7.9970 | 最多 2 个偶然短串/文件 | 0 |
| `compx` 49 字节帧 | 8 | 7.9959–7.9967 | 最多 1 个偶然短串/文件 | 0 |
| `KUNAIUP3` 正文 | 19 | 7.9947–7.9988 | 最多 1 个偶然短串/文件 | 0 |

8 位熵上限为 8；载荷零字节比例极低、没有明文代码/字符串表、没有可见向量表；`compx` Nordic 载荷还有 16 字节块在相同偏移和跨偏移重复，符合“块级变换后的不透明数据”的表面特征，而不是可编辑的普通 ELF/HEX 镜像。**这是对不可读性的证据，不是对具体密码算法的判定。**

结合主机“原样发送、loader 持钥匙/验签”的明文注释，本次把 97.49 和 `compx` 载荷都列为**受保护/不透明，禁止在本研究内解密**。没有 SWD/设备内存、原厂打包工具、密钥或公开明文镜像可用；即便有，也应由授权方提供并遵守其保护边界。

## 3. 公开的 SensorLock 证据

### 3.1 主机页面的原文

整个 HTML 中 `SensorLock` 仅出现在发布说明的第 11831 行附近，且只有英文和中文两处，属于 97.47 条目：

- `Major SensorLock improvements.` / `SensorLock 大幅改进。`
- 同条还写有布垫追踪更一致、1/2/4 kHz 移动更顺滑。
- 97.49 条目写有 8 kHz 无线“we measured just 72 µs from sensor to USB, down from 79.1 µs in our original test”，并写有“Tracking resumes sooner when the mouse wakes up.”；另有 Unified Tracking 与高 DPI 追踪说明。
- 页面没有以 SensorLock 命名的开关、参数、反馈管理、调试计数或 API；`PAW3955/PAW3950` 字样也不在该 HTML 中。页面可能存在没有 SensorLock 名称的常开功能；名称的缺失不能证明固件内部没有相关逻辑。

这些是 **D 级厂商声明**，没有公开测量方法、夹具、示波器截图、置信区间或可重复脚本。72 µs 的“sensor to USB”不能直接改写成“曝光完成到 USB IN 完成”，也不能当作本实验室实测；XBAB 的 80 µs 原文同样是声明值。

### 3.2 XBAB 文章能支撑与不能支撑的内容

[XBAB SensorLock 文章](https://xbabtech.com/blog/sensorlock/)（2026-11-06，2026-12-28 读取）写的是：

- SensorLock 的目标是同步 USB 轮询、MCU-MCU 无线通信、MCU-传感器 SPI 以及传感器帧捕获，并调节它们之间的相对相位。
- 在 8 kHz 时，每份 USB 报告携带恰好一帧传感器数据；Kunai 无线从帧捕获到对应 USB 轮询约 **80 µs**，且独立的 SPI 读取和射频包位于这段时间内。
- 它至少适用于 PAW3950 和 PAW3955；文中把 Kunai 的 SensorLock 对应到 PAW3955，把 XA25 对应到 PAW3950。
- 早期 SensorLock 在部分表面上会让追踪完全停住；开发可靠系统需要大量工作，且该方法与传感器换模式时的行为不兼容；具体机制“will share more details in the future”。

文章没有给出：逐帧曝光反馈信号、相位误差测量方法、寄存器或写入序列、控制律/增益、SPI 时钟/片选/字节/延迟、传感器状态检查、停帧检测阈值、看门狗、重试/回退流程。它也没有说 SensorLock 是把“曝光值”作为反馈；**“每报告恰好一帧”是行为目标/测量陈述，不等于其反馈来源已被公开**。因此“SensorLock 的逐帧曝光反馈”在本次证据下应标为 **U**；“公开资料宣称帧相位同步”标为 **D**。

## 4. 公开主机端的两类传感器功能：不能混同

### 4.1 `Sensor View`：16 位曝光诊断，不是控制环反馈

主机 HTML 明确把 `Sensor View` 描述为“鼠标接数据线、command 0x12、tag 0xEE”的功能，且需要拔掉接收器。公开的状态解析：

- 旧协议：`exposure = reply[9] | reply[10] << 8`；KSC3 协议：`exposure = payload[5] | payload[6] << 8`。
- 同一状态还给出 `detailLow/detail/detailHigh/lifted/moved`；没有帧号或逐帧时间戳。
- 注释说明：一个 Status 的数值覆盖“自上一次 Status 以来”的读数；运行该视图且不抓图时，鼠标约每 **1 ms** 读取一次，每次 Status 含一次或几次读取；页面对低/高值和按时间加权均值做诊断显示。UI 的 90–1800 只是亮度条的显示范围，不是硬件限制或时间单位。
- 页面结束码中有“sensor did not give an image”等诊断失败原因，但没有把任何曝光值与 SensorLock 相位控制、修正动作或 SPI 事务绑定。

**可证实的结论：** 这个公开接口能看到一个 16 位 `exposure` 数值，适合在授权实机上观察表面/模式对曝光诊断量的影响。  
**不能证实：** 该值以帧为单位、它是 SensorLock 的反馈源、SensorLock 用它计算相位误差、或它包含可恢复锁定状态。 

### 4.2 `Fast Shutter`：每帧缩短曝光的产品功能，不是 SensorLock

HTML 的开关字段为 `FastShutterField = 32`，帮助文本是：

> “Shorter exposure on each frame reduces motion blur, helping the sensor track fast swipes. Lift-off may feel slightly higher.”

中文同义文本明确为“缩短每帧的曝光时间，减少运动模糊”。97.49 还加入高 DPI 范围判断（`fastShutterFullRange`）。这证明公开页面把“每帧曝光长度”作为一个可配置传感器效果来描述，但它不是逐帧相位反馈，也不是 SensorLock 的开关；页面没有公开它对应的寄存器写或闭环算法。

### 4.3 更新 `recovery_files`：更新/维修恢复

HTML 注释说明 `recovery_files` 只在某个部件处于 recovery loader、且接受的 manifest 属于 `supported_newer` 时使用；这解释为混合序列更新中旧设备跳过未变部件、新设备可修复。它不涉及运行时传感器帧、SPI 停帧、看门狗或相位失锁。把文件名中的 “recovery” 当作 SensorLock 的停帧恢复会得出错误结论。

## 5. 对四个重点问题的逐项回答

| 问题 | 本次证实的内容（等级） | 不能证实/仍未知（U） |
|---|---|---|
| **逐帧曝光反馈** | `Sensor View` 公开 16 位 `exposure` 诊断量（V）；`Fast Shutter` 明确缩短每帧曝光（V）；XBAB 称 8 kHz 每报告一帧（D） | 曝光值是否按帧更新、是否被 SensorLock 读取、是否参与误差/控制、反馈信号是什么；没有帧号/时间戳/控制记录 |
| **相位控制** | XBAB 宣称通过固件控制传感器帧时序并相位锁定到 USB 轮询（D）；97.47 声称 SensorLock 大幅改进（D） | 实际相位检测器/执行器、寄存器、写入时刻/保护带、增益、步长、锁定/失锁条件；没有可执行载荷或实测波形 |
| **SPI 读取时序** | 主机更新流程不处理传感器 SPI（V：是 USB/更新控制，不是固件内部 SPI）；XBAB 仅称读取在 80 µs 区间内（D） | Kunai 的实际 SPI 时钟、模式、片选、地址/突发长度、读间延迟、何时写/读、是否有硬件定时触发；没有代码/总线测量 |
| **停帧恢复** | XBAB 披露早期版本可能停帧、换模式存在不兼容、可靠性花了大量工作（D）；97.49 声称唤醒后更快恢复追踪（D） | 是否检测停帧、阈值/超时、看门狗、重试、模式切换保护、读到无效数据/清零动作、如何恢复相位；没有实现或示波器证据 |

**方法学备注：** 不能用“页面没写”证明固件没有某种机制；上表的 U 是“本批受保护固件和公开资料不足以证实”，不是“固件肯定没有”。也不能用“产品确实有 SensorLock、而且 Fast Shutter 会缩短曝光”推导出两者共享反馈。

## 6. 与 ORCUS / PAW NEXT I 的兼容性

### 6.1 已确认的对照基线

| 维度 | Kunai（本次 V/D） | ORCUS ZERO（既有 V 基线） |
|---|---|---|
| 鼠标主控 | nRF54L15_8K（4 个 `compx` 目标名） | nRF54H20（CPURAD/CPUAPP；既有 HEX/项目证据） |
| 接收器/无线端 | nRF54L05_8K（4 个目标名） | Crystal 8K 接收器，独立 nRF 平台 |
| 传感器 | XBAB 文章称 Kunai 的 SensorLock 对应 PAW3955（D）；包内无公开传感器型号字段 | 用户确认的定制 PAW3955「PAW NEXT I」；既有项目记录 |
| SensorLock | 产品声明有；具体实现不可读 | 既有审计：未证实完整可执行 SensorLock；MOTION/07:40/07:42 的关键缺口仍在 |
| Motion Sync | 主机帮助文本未提供完整寄存器表；本次未恢复传感器脚本 | 原厂 0D:48=FC/FD 路径有既有运行期证据；不是 SensorLock |
| 更新封装 | ComUsbUpgradeFile / 49 字节报告 / KUNAIUP3 | ORCUS 自己的镜像/更新路径；不共用本批 Kunai 包 |

### 6.2 判断

**可以说的（D + 用户确认）：**

- Kunai 是 PAW3955 上已出货的 SensorLock 产品；XBAB 也公开把 PAW3950/PAW3955 列为 SensorLock 适用传感器。因此“定制 PAW3955 上通过固件控制帧时序”在**家族层面**不是与公开事实矛盾的想法；这属于可行性增强，不是 ORCUS 实现证据。

**不能说的：**

- 不能说“Kunai 与 ORCUS 的 SensorLock 兼容”：主控/板级/射频/固件平台不同，没有共享代码或协议的公开证据。
- 不能从 Kunai 的 97.47/97.49 发布说明得出 ORCUS 的任何寄存器值、反馈来源、控制增益、SPI 写入顺序、保护带或停帧恢复状态机。
- 不能把 `Fast Shutter` 的曝光调节、`Sensor View` 的曝光诊断或 97.49 `recovery_files` 转述成 ORCUS 可用的 SensorLock 接口。
- 不能把 XA25 的 Nuvoton M483 示例 SPI 参数或 Hyperdrako 的 PAW3950/nRF54H20 实验，或 Nuitfanee 的设计稿，当作 Kunai 实际实现；也不能据此改写 ORCUS 现有的 `07:40/07:42` 研究结论。

### 6.3 对 ORCUS 研究的下一个有价值的门槛

1. **先取得授权实现资料**：公开文章明确说后续会分享机制；既有项目记录还记录了 tekkusai 主动表示愿意分享实现细节。拿到官方文档/代码前，本批文件不能替代它。
2. **获得明文固件只能走授权渠道**：例如厂商提供已解密的调试镜像、说明文档或签署研究协议；不应尝试绕过本批文件的保护。
3. **ORCUS 上自证 G1–G4**：仍需独立的实际帧/曝光观测、可证明的相位执行器、合法写入窗口及停帧恢复。既有 [SENSORLOCK_CONTINUATION_20261225.md](../../SENSORLOCK_CONTINUATION_20261225.md) 和 [DEEPSEEK-FRAME-LAB 报告](../DEEPSEEK-FRAME-LAB/SENSOR-FRAME-SYNC-REPORT.md) 列出的证据门槛，不会因 Kunai 文件而自动满足。
4. **若获得明文 Kunai 镜像，才进入代码级问题**：查找传感器初始化/运行时命令表、源/反馈通路、中断/定时器触发、状态检查和模式切换处理；在获得前不预设 `07:40` 两写一读、`07:42` 或其他地址的含义。

## 7. 复现

```powershell
cd D:\code\ViperV4Pro-OpenConfig\OrcusConfig\research\DEEPSEEK-KUNAI-LAB
python -B verify_all.py
```

脚本只依赖 Python 3 标准库，不联网、不打开设备。`verify_all.py` 会：

- 记录固件输入快照，运行两次两个生成器，要求两次 JSON 字节完全一致；
- 断言 35 个文件/32 个唯一内容、哈希与长度无失配、输入文件在运行前后未变；
- 跑 10 项 `unittest` 断言（含发布说明、Sensor View 聚合、Fast Shutter、更新恢复文件语义）。

生成物：

| 文件 | 用途 |
|---|---|
| [evidence/firmware_inventory.json](evidence/firmware_inventory.json) | 逐文件版本/封装/哈希/载荷表面统计；全部 35 个文件 |
| [evidence/host_surface.json](evidence/host_surface.json) | HTML 行号定位、更新路径原文、发布说明、Sensor View 字段、关键词扫描 |
| [evidence/references.json](evidence/references.json) | 本地与外部来源、等级、时间、限制 |
| [HANDOFF-DOT.md](HANDOFF-DOT.md) | 给 Dot 的简明整合边界与不采纳项 |

最终测试与生成物哈希以 `verify_all.py` 的当次输出为准；本次核验全部通过。

## 8. 参考

- [XBAB: SensorLock - minimizing timing jitter and latency simultaneously](https://xbabtech.com/blog/sensorlock/)，2026-11-06；2026-12-28 读取。
- [XBAB: Firmware (part 1)](https://xbabtech.com/blog/firmware/)，2026-06-13；2026-12-28 读取（仅作一般 SPI/时序背景，是 XA25 文章）。
- [Nuitfanee PAW3950/PAW3955 Frame Sync 设计稿](https://github.com/Nuitfanee/PAW3950-PAW3955-Frame-Sync)，2026-12-28 读取；设计/仿真，不是 Kunai 实现。
- 本地 `OrcusConfig/SENSORLOCK_CONTINUATION_20261225.md`、`MOTION_SYNC_NATIVE_EVIDENCE.md`、`research/DEEPSEEK-FRAME-LAB/`：ORCUS 既有基线，不修改。
- 本地 `AtkConfig/ANALYSIS.md` 的 ComUsb/高熵 ComX 载荷背景仅供格式对照；本报告没有用 ATK 数据替代 Kunai 数据。
