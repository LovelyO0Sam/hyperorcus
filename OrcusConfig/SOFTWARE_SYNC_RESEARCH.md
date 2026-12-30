# ORCUS ZERO β6 · 软件同步与外部参考只读研究（2026-12-24）

本报告只做只读资料核对、离线固件仿真和公开文件检查；**没有刷写鼠标、接收器或 bootloader，也没有向真实设备写入寄存器。** 结论针对 ORCUS ZERO β6（固件鼠标 HEX SHA-256 `960892f7fa93fdbc6f14a4f60bb6fe40e3a5f5d4261189f6430b6ea4b12453a2`）。

## 2026-12-25 追加：能否从 XA25 v2.02 包反编译？ 

**公开的 `xa25v0202.fw` 不能直接反编译。** 本地复核仍为 20,680 B、SHA-256 `78776743b65ed59d48d98cba93f719195de57e69302ab1294d743a250904eaab`、熵 7.99148 bit/byte；控制页只按 8 B 命令 `0x42` 原样转发给 bootloader，错误码明确说明需要“encrypted firmware packages”“signed firmware packages”并通过设备端 manifest/安全版本检查。没有明文头、可识别指令/复位向量或可在 PC 端使用的密钥，因此不能从该密文包得到 Nuvoton M483 的可读反汇编，更不能由此提取 SensorLock 实现。

**新的更可行线索（后已联系并收到回复）：** SensorLock 共同开发者 tekkusai 在 2026-12 的公开 X 帖子中表示：“we're willing to share the implementation details of SensorLock with anyone who asks. No royalties.”（<https://x.com/tekkusai/status/2135788918519837009>）。这与反编译加密 XA25 固件是两条不同路径：前者若获对方提供实现说明/代码，可直接了解机制；后者仍缺明文镜像。**2026-12-26 追加：用户联系 XBAB 后分享了一封回复。对方表示目前非常忙，会优先与先联系的公司合作；对其余询问者（包括用户）将在“数周后”分享一份含说明的文档，请稍后再看。** 这是用户转述的邮件内容，项目未独立核验发件人或文档是否已发布。当前状态因此是“已收到回复，等待官方说明文档”：没有拿到 SensorLock 实现资料，也不再需要重复联系或继续尝试绕过加密；待文档实际收到后再核对版本、适用硬件与是否能安全借鉴到 ORCUS。本条更新没有改动任何固件、控制面板或现有实机结论。

**2026-12-26 版更：** 已从用户提供的两个 XBAB 测试站取得旧测试包 `xa25v1699.fw`（20,864 B）和新测试包 `xa25v0303.fw`（22,904 B），连同正式 v2.02 共三个包做跨版本字节/XOR/压缩/块重复检查；两者仍是设备端解密+签名的高熵封装，测试站脚本也没有客户端解包密钥或明文路径。进一步查官方产品页、支持页、GitHub 组织及公开搜索，XBAB 没有独立 EXE 升级器，官方只有 WebHID 控制页；Nuvoton 官方 SecureISPTool/SecureBootMaker 只是 M480BSP 示例工具，不含 XBAB 密钥、不是 XA25 升级器。详细结果与下载哈希见 [XA25_PACKAGE_RESEARCH_20261226.md](XA25_PACKAGE_RESEARCH_20261226.md)。

## 结论摘要

1. **没有找到可以直接移植到 ORCUS 的“软件帧锁”实现。** XA25 v2.00 的 SensorLock 是 XA25 固件内的传感器帧时序控制，不是 WebHID 页面里的算法；XA25 官方固件包是加密且签名的，网页只把它原样分段送进 bootloader 解密校验。公开网页没有解密密钥或明文载荷。
2. **EL1 的功能不能按寄存器级直接照搬。** EL1 配置工具/OpenMouse 协议资料把 Motion Sync、Smoothing Tuning、CPI Downshift Tuning 放在配置字节里，由 EL1 固件再映射到传感器；没有公开 ORCUS 可写的对应寄存器值。EL1 的 FWFILE 载荷同样是高熵数据，本地没有解包/解密路径。
3. **XBAB 的文章明确把 Motion Sync 和 SPI/读取同步区分开。** Motion Sync 是传感器内部的分数帧缓冲，需要周期性 SPI，且会增加约一个 USB 轮询周期的延迟；它不是 SensorLock，也不适合作为“最低延迟”目标。SensorLock 的具体机制截至文章发布仍未公开。
4. **Hyperdrako 的软件帧锁是完整但高风险的参考设计。** 它依赖传感器 `MOTION` 引脚边沿作相位反馈，每读通过 `07:42`（U）做 PI + sigma-delta 周期调整，并有写入保护带和停帧恢复。现有 ORCUS 固件证据没有找到 MOTION/寄存器逐帧相位观测源，也没有可证明安全的高频 U 调制入口；不能只抄控制律或增益。
5. **当前可用的“软件 sync”是 β6 已有的读取/报告定时器调相**：有线 USB SOF 参考，以及无线 LOCK/8K LOCK。它们只影响 MCU 读取/报告节奏，不等于锁定传感器帧捕获或曝光相位，也没有端到端延迟实测。XBAB 的工程文章支持“延迟/稳定性取决于读取时机与 USB 帧对齐”的方向，但不能证明 ORCUS 已达到某个延迟数字。

## 1. XA25 官方固件与 SensorLock（2026-12-24 获取）

- 固件页面：<https://ctrl.xbabtech.com/>；当前页面属性 `data-latest-firmware-bcd="0x0202"`、`data-latest-firmware-file="xa25v0202.fw"`。
- 公开文件：<https://ctrl.xbabtech.com/xa25v0202.fw>，HTTP 200，**20,680 字节**，SHA-256 `78776743b65ed59d48d98cba93f719195de57e69302ab1294d743a250904eaab`。仅用于本地只读分析，不随项目分发。
- 文件开头 512 字节即均匀高熵，整文件熵约 `7.9915` bit/byte；可打印字符串没有可识别的架构头、版本/复位向量或厂商文本。结合页面代码判断为加密/签名封包，而不是可直接反汇编的原始镜像。
- 页面内联脚本（本地只读副本：`D:\code\xa25\scripts\script1.js`）固件更新流程：
  1. `fetch(new URL(Rt, location.href))` 获取 `.fw` 原始字节；
  2. 要求包长是 8 的倍数、至少 128 字节、不超过 32,880 字节（bootloader 应用槽大小）；
  3. 让正常模式设备重启进入 bootloader，再以每块 8 字节的特征报告命令 `42` 传输整包，最后的命令 `43` 触发编程；
  4. 失败提示包含：`code 3` “the package could not be decrypted… only accepts encrypted firmware packages”，`code 4` “signature check failed… only accepts signed firmware packages”，`code 5` manifest 不匹配/安全版本回退，`code 6` 打包应用镜像无效，`code 7` 设备无法校验镜像。
- 网页没有解密/验签实现，无法据此得到明文；也不应该尝试绕过 bootloader 安全校验。因此“取得官方固件”只得到可验证的封包和升级接口，**不能从该包直接提取 SensorLock 算法，更不能把 Nuvoton M483 的 XA25 应用镜像装到 nRF54H20 的 ORCUS 上**。
- 控制页对 SensorLock 的公开描述：
  - 位置：`Sensor features` → `SensorLock`；
  - 说明：把传感器帧对齐到 USB 帧；启用后由它决定传感器帧率，Advanced 中的 framerate override 不可用；与 Motion Sync 互斥；要求 high-speed USB 与 **v2.00 或更新固件**；
  - 控制页把配置字节 6 的 bits 3–5 置为 `7`（bits 0–2 为 sensor mode），即它通过 XA25 自己的固件配置标志实现，不是向任意设备发出的寄存器序列；
  - 升级记录：v2.00 新增 SensorLock；v2.01 “Adjusted sensor parameters to prevent rare tracking errors with SensorLock”；v2.02 “Tuned timing margins for SensorLock operation”。这些都是 XA25 的固件/硬件适配，不能直接当作 ORCUS 的安全参数。

## 2. XBAB 四篇文章的关键区分

| 主题 | 公开信息 | 对 ORCUS 的含义 |
|---|---|---|
| Firmware (part 1) | SPI 由 MCU 发起；Motion Sync 需要周期性 SPI。理想情况下 SPI 读取应尽量靠近下一次 USB 轮询，但 SensorLock 还要求控制传感器帧捕获。无帧定时控制的传感器只能采用“对齐 USB 读取”或“按新帧读取并合并”之一；后者要求原子更新 USB bank。 | β6 的 SOF/LOCK 属于读取/报告时空侧调相。不能从这篇文章中直接得到 ORCUS 的精确寄存器或时序；不要照搬 M483 的微秒预算。 |
| SensorLock | 用固件控制传感器帧时序，使 PAW3950/PAW3955 每次 USB 轮询得到一致帧数，无需 Viper 的专用硬件。官方称 XA25 有线帧捕获到 USB 约 37 μs，但机制未公开；早期 SensorLock 在部分表面导致传感器完全停走。Motion Sync 是缓冲/缩放算法，会增加约一个 USB 周期的延迟，不等于 SensorLock。 | 公开文章支持“软件控制帧时序”这个概念存在，但没有给出寄存器/算法、写入时机、保护带或失败恢复；无法据此在 ORCUS 上安全实现，也不能承诺 37 μs。 |
| Smoothing | PAW3950 高 DPI 有 2/8/16 帧平滑；放下鼠标后约 450 ms 内平滑增加，调设置可缩至约 12 ms。有一个未公开的关闭平滑寄存器；`06:6B=0x3F`（默认 `0x20`）在 PAW3950 上启用约 250 ms anti-jitter timeout。 | β6 的 `06:6B` 0–32 名称/语义沿自 Viper 资料，不应当把它当成已经证实的“零静止死区开关”；**写 0 不等于已证明所有静止处理/平滑关闭**。本报告不新增未知寄存器范围。 |
| Downshift | PAW3950 低速度时把 X/Y CPI 降至设定档；将降档 CPI 设为最大可消除，但会产生静止抖动；作者还发现 `05:44=0x45` 可禁用降档（代替 `0x05`，副作用未知），不同传感器/固件仍需验证。 | β6 已有 `05:44` bit 6 实验开关（SuperLamzu 默认 `0x44/0x45`，关闭回 `0x04/0x05`）。文章方向与该位的作用相容，但 ORCUS 实机结果未测；不能据此声称其它传感器/模式行为一致。 |

参考：<https://xbabtech.com/blog/firmware/>、<https://xbabtech.com/blog/sensorlock/>、<https://xbabtech.com/blog/smoothing/>、<https://xbabtech.com/blog/downshift/>。

## 3. EL1 / OP1 本地工具和协议证据

本机文件：

- `D:\code\egg\Endgame Gear EL1 Configuration Tool v1.01.exe`（1,831,936 B）
- `D:\code\egg\Endgame Gear EL1 Firmware Updater 1.03.exe`（2,500,608 B）
- `D:\code\egg\Endgame Gear OP1 8k v2 Configuration Tool v1.07.exe`、`Endgame Gear OP1 8k v2 Firmware Updater 1.13.exe`

### 3.1 配置协议（第三方公开逆向资料）

公开仓库 <https://github.com/OpenMouse-Project/mouse-protocol>（本地只读对照 `D:\code\mouse-protocol`，HEAD `da38edb`；PR #392 合并提交 `5c45fd0`）给出 EL1（`VID 0x3367 / PID 0x1988`）的静态配置协议：

- EL1 属 `PAW3955/PAW3950U` 传感器族（该仓库的 `paw3955` 分类；这是软件配置协议分类，不等于 ORCUS 传感器已由硬件检测确认）。
- `Motion Sync` 是 EL1 配置字节 `config[28]` 的布尔值；`Smoothing Tuning` 是 `config[27]` 的 bits 0–1（Force Off / Ripple Control Off / On）；`CPI Downshift Tuning` 是同一字节 bits 2–3（Default / Medium Timer Only / Light Timer Only / Force Off）；`Force max FPS` 是 `config[129]`，angle tuning 是 `config[128]`。
- `setMotionSync()` 只是改配置字节后通过 `writeConfigRaw`/`readConfigRaw` 回读；没有公开原始传感器寄存器序列。工具里所谓 Motion Sync 并非 USB 读取同步。
- EL1 的协议字段只能证明“EL1 固件接受这些配置位”，不能直接映射到 ORCUS 的 SLZ1 或传感器 bank/register。把 `config[28]` 或 Smoothing Tuning 直接翻译为 ORCUS 寄存器写入会是无依据的猜测。

### 3.2 固件资源

- EL1 Firmware Updater 1.03 的 `FWFILE` 资源含六个 66,560 字节块（资源名/ID 133、135、137、140、142、143）；每块熵约 `7.94–7.96` bit/byte，开头/common/结尾均无明文代码特征。
- OP1 8K v2 1.13 的前三块与 EL1 相同，后三块不同；说明这些块可能是按设备/安全封装的更新载荷，但**本机无法从工具得到明文或解密密钥**。
- 更新器字符串只显示“send firmware block data”等通知，不包含解密/解包流程证据。没有找到可安全读取的明文镜像，因此不能反汇编 EL1 的 Motion Sync 实现。
- 相关本地提取只用于只读检查，位于 `D:\code\xa25\EL1_fw_140.bin`、`OP1_fw_140.bin` 等，不随项目发布。

### 3.3 EL1 可借鉴但不可直接写入的东西

- **有用的设计原则**：Motion Sync 是传感器内部行为，不应与 MCU 的 SPI 节拍混为一谈；固件侧的 SPI 读取相位独立可调；工具将“高 DPI 平滑调优”和“降档调优”做成独立配置，而不是无条件把所有寄存器写成 0。这些原则与 β6 将“FPS 配方 / 有线 SOF / 无线 LOCK / 手感寄存器”分页、独立开关的方向一致。
- **不能直接用的内容**：EL1 的配置字节编号、字段位、协议命令、HID 报表、固件镜像均属于 EL1/OP1 硬件与固件；ORCUS 是另一套 SLZ1 协议与 nRF54H20 镜像。没有证据表明同一配置位会触发 ORCUS 的相同传感器行为。

## 4. Hyperdrako 软件帧锁参考（与 ORCUS 的差距）

公开参考位于 <https://gitlab.jaceee.dev/open/hyperdrako>。本地只读副本主分支 HEAD `e7f2014`，另取 `dev` 快照 `54d2896` 的 `fw/motion/mouse_motion.c`（仅作研究，不复制其实现）。V6S 独立复核报告见 `D:\code\v6s-research\docs\reports\Hyperdrako帧同步复核与后续工作单-20261220.md`。

- Hyperdrako 的 frame lock 是 **MCU 软件控制环**：以固定读节拍为时间轴，用传感器 `MOTION` 引脚边沿的时间戳作相位反馈，调速传感器 `07:42`（U，周期单位）实现 PI + 一阶 sigma-delta 调制，并带自动基线/漂移补偿、停走飞轮、再捕获和写保护带。它不是写一个“PLL 寄存器”。
- 该文档记录 **PAW3950 在帧末约 10 μs 内改写 P 可能使帧引擎停机约 2.5 秒**；最终实现必须预测写入是否落在保护带内并跳过/等待，还需要恢复状态机。V6S 报告把 MOTION/GPIO 捕获和停止风险列为实机门槛；Hyperdrako `plan/68` 记录的另一种 “PureSync” 定时写寄存器方法在 PAW3950 上**未能重启帧**，相位仍每次不同。
- ORCUS β6 的现有代码只在配方/FPS 写入时使用 `07:42`，没有每读高频 U 调制、MOTION 捕获、相位观测源或停帧保护。XBAB 也没有公开 SensorLock 的寄存器/算法细节，故**不应**把 Hyperdrako 的增益、保护带、绝对地址或 18 μs 目标照搬到 ORCUS；不能用“固定 8k FPS + 8k USB 轮询”冒充相位锁定。
- XA25 的 SensorLock 与 Hyperdrako 目标是同一大类（控制传感器帧捕获时序、使每次轮询得到一致帧数），但 XA25 官方只给结果和版本说明，不给机制；两者不能互相当作实现证据。

### ORCUS 0.0.1.9 本地静态复核（仅只读，未证明“没有”）

- 本地 nRF54H20 头文件证实 TIMER130、SPIM130、GPIOTE130、GRTC、DPPIC130/133/134、TIMER132 等外设都存在；存在驱动或设备节点不等于存在传感器帧捕获连接。
- 静态扫描到 GPIOTE130 使用痕迹：`0x0E07B000` 载入 `0x5F934000`/`0x2300DB10` 并跳到 `0x0E07A744`，但这只是通用 GPIOTE 使用者；未找到 `GPIOTE130 → DPPIC → TIMER132 SUBSCRIBE_CAPTURE` 的帧边沿捕获配置或 `MOTION` 消费者。`0x5F9A2000` 是现有报告定时器；`0x5F99C770` 被读作 GRTC 时间值。GPIO0 bit7 在 `0x0E0729B2–0x0E0729D2` 被用作输出，随后带 1500 次延时读取传感器 ID，更像复位/识别，不是帧就绪输入。
- 逐帧读回（后续复核）：单寄存器 SPI 读入口 `0x0E06DB2C` / 真正 veneer `0x0E08F210` 共找到 27 个直接调用点，静态寄存器号无 `0x53`；原称动态索引的两处实际经 `0x0E08F2D8` 跳到 RAM getter `0x0E06C15C`，不是 SPI 读取。静态扫描仍不能排除其他间接读点。见 [PHASE_SOFTWARE.md](PHASE_SOFTWARE.md)。
- β6 的 24 地址快照不包含 `01:53` 或任何 page-1 地址；不能声称 β6 已读到或可读该帧边界候选。Hyperdrako 的 `01:53` 在其自身平台上也只作诊断且曾因探针诱发慢时钟被移出控制环（V6S 报告）。
- 因此结论是**“未找到 ORCUS 可用的相位观测源”**，不是“穷尽证明硬件没有”。原动态读点已排除；还需验证 GPIOTE130 实际通道或原厂只读 GPIO 诊断的候选信号、帧相位观测与执行器，才可决定后续；在此之前软件同步只能是开环标称帧率或读取/报告定时器调相，不能称为传感器帧锁。

## 5. 在 ORCUS 上现在能做什么

### 已有且可以立即进行的软件读取同步（无需新固件）

- **有线 SOF 调相**：β5/β6 在 USB DSTS 帧号写入点记录参考时间，在运动 SPI DMA 启动后记录软件时间戳，再由共享报告定时器修正采样提前量（16–110 μs 可调）。离线仿真覆盖 4 种频率 × 4 种提前量 × 3 个起始相位；模拟误差峰值约 3–4 μs（该数字来自桩模型，不是实机测量）。
- **无线 LOCK / 8K LOCK**：原生 1 MHz split compare；8K 仅在无线 8K、显式开启和时钟/档位条件满足时采用 125 μs 周期；32 μs 只是试验起点。
- 这两项改变的是 MCU 读取和报告定时器的相位，不是传感器内部捕获相位；它们对传感器 RC 时钟漂移、真实帧衰老、端到端延迟的影响仍需测量。XBAB 的 SensorLock /文章说明，若目标是“每次报告一致帧数/消除内部 aliasing”，还需传感器帧时序观测与控制，而 ORCUS 尚无该功能的证据。

### 不应在未确认时做

- 写 `0D:48`（其它 PAW 平台的 Motion Sync 候选）、`18:40/41/43/46`、`06:6B=0x3F` 或任何未在 ORCUS 0.0.1.9 启动/配方中确认的寄存器；ORCUS 的旧固件配方未确认这些地址语义。
- 移植 XA25 的 `.fw` 或 EL1 的加密载荷到 ORCUS；硬件/MCU、HID 协议、签名校验均不同。
- 通过试探未知 GPIO、关闭中断、在热路径每读写 U 来实现“先跑起来再说”的帧锁；需先有原理图/只读相位观测、写入保护、可恢复实验机和用户明确授权。

### 后续最小验证门槛（需要用户另行确认后再执行）

1. 在可恢复设备上验证 β6 现有有线 SOF/无线 LOCK 的真实 SPI/USB 波形和延迟差；先不写未知寄存器。确认传感器的标称帧率、读取周期和 USB 帧的实际相位关系。
2. 只读确认 ORCUS 是否有传感器 `MOTION`/帧边界信号到 MCU（查原理图、引脚复用/外部逻辑分析仪），或是否存在可读逐帧寄存器；目前公开资料和本地源码未给出 ORCUS 的对应观测源。
3. 只有在观测源、写入保护和恢复路径实证后，才设计默认关闭的软件帧锁原型；失败回滚必须保留原厂固件恢复文件。

## 6. 本轮变更边界

- 没有修改 β6 固件字节、升级器载荷或设备配置；没有新增未知寄存器写入。
- 更新研究文档、变更记录与发布包内说明；现有 β6 固件/GUI 的功能保持不变。
- 所有下载、解包、哈希与字符串检查均在离线工作目录完成；未执行任何 updater 可执行文件或 HID 写入。

## 7. β7 接收器实施进展（2026-12-24）

按接收器源码与 Thumb 仿真的继续复核，β6 接收器 `sof_callback` 在稳态把时间戳“本次/上一次”写反：stock 契约是 `STATE+13=本次、STATE+14=上一次`，β6 却把 CC2（旧）写入 `+13`、CC1（新）写入 `+14`。现有 1080 项 callback 测试在 `state=3` 时硬编码 `78 34` 并改写 stock 结果，掩盖了这个回归。β7 已作如下最小修复：

- 仅交换两条 `strb` 的目标偏移，使 `+13` 写入 CC1（新）、`+14` 写入 CC2（旧）；不增加代码尺寸、RAM 或寄存器写入，不依赖 CC0。
- 删除掩盖式归一化；新增 `beta7_checks.py` 的 7 步“USB IRQ 助手（写 CC1/CC2）→ SOF 回调（写 STATE）”端到端序列，并与 stock 的 CC0 路径逐项对照。原有 1080 项状态机用例与 7 项 IRQ 用例继续通过。
- 核对接收器 CPUAPP/CPURAD 分工：USBHS、HID、RF 与 TIMER131/SOF 状态都在 CPURAD；CPUAPP 是 IPC/系统控制/DVFS 侧，没有这些路径的引用。因此 β7 接收器只修改 CPURAD，CPUAPP 保持原厂字节；没有可依据的 CPUAPP 同步修改点。
- 接收器的 SOF 原始字段仍未找到下游消费者，因此 β7 **没有**把它接入无线时隙或报告提交闭环，也不宣称有新的延迟/稳定性收益。TIMER131 在 8K 高速模式按 250 µs 清零并回绕（相邻 SOF 低字节可能回绕）；未来如果接消费者，必须验证漏 SOF、抢占撕裂和按模 250 的差值，而不是直接把当前两字节当可靠相位。
- 鼠标 β7 沿用 β6 全部功能，只新增 `Usb[27]` 的仅应答 bit 4 版本标记、更新 GUI/安装器标签；核心鼠标固件无新增调参或写权限。真实鼠标/接收器的无线速率、休眠唤醒、断开重连、按键/滚轮、功耗与延迟仍待实机验证。
