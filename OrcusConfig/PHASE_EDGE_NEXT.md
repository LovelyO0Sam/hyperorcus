# E1 实机 GPIO 复核后的边沿观测路线（2026-12-25）

**当前状态：E1 用户手动安装后，一次有效只读 GET 已证实 GPIO 方向和本地计时器可读。没有确认 SENSOR FrameSync、无线闭环、实际延迟优于原厂，也没有更改设备或发布 E2。** 本轮只做离线资源研究和模型。

## 1. 实机已有的证据

[PHASE_OBS_E1.md](PHASE_OBS_E1.md) 记录身份、唯一 nonce、GPIO/GRTC 的返回值和 parsed-reader-output.json 位置。此前 [PHASE_REPEAT_RESULTS.md](PHASE_REPEAT_RESULTS.md) 的受控 β7 有线试验：静止 0/183 低，垫上移动 43/181 低（19/90、24/91），离垫移动 0/182 低；用户确认离垫光标不动。这支持 P0.08 与有效表面运动相关。E1 的 GPIO_DIR=0xBC 和 PIN_CNF[8]=0xC，确认 P0.08 是输入、输入缓冲连接、上拉、SENSE 关闭及 CLOCKPIN 关闭。一次 GRTC=32393966..32393967，读取包络 1 tick，电平高。**这不能说明它是纯帧时钟**，也未证明 GPIOTE、DPPI 或任一捕获 CC 的运行权限。

此前 GPIO 采样频率约 5Hz 是受控低频观测，不适合 kHz 光学采样；继续同样查询不能消除混叠。绝不能拿主机 31.1 ms GET 耗时当运动延迟。传感器可能在运动数据可读时拉低、保持到 SPI 读取清状态，也可能随表面有效性脉冲。必须区分曝光完成、运动数据就绪、读后清除以及 IRQ/发布。

## 2. 已找到原厂资源管理路径（镜像固定，非实机占用）

脚本 phase_event_resources.py 直接核对已发布 β10 鼠标/接收器 CPURAD 的 SHA256，在现有 Arm/Unicorn 环境执行原厂分配器和域映射函数，不接触 HID 或映射任何真实 MMIO。aligned_pointer_hits 只表示镜像对齐指针字命中，缺少字面量不能说明没有使用；指令动态构造、另一核心、secure 启动及配置表仍可能占用。

### GRTC

- NRFC GRTC 0x5F99C000，原厂只读 SYSCOUNTER 路径鼠标 0x0E07B010、接收器 0x0E0B9E54，SYSCOUNTER[10] 0x5F99C770。E1 已证明鼠标该时基读程序可运行。
- 两份镜像**不是 16 个任意可分配通道**：原厂初始化鼠标 0x0E07B078，接收器 0x0E0B9EBC 均枚举 0xE080 (CC7,13,14,15)，建立 4 项映射及清理相应事件。原厂鼠标启动 0x0E07A328..0x0E07A38C：先 init 0x0E07B078，再在 0x0E07A344 调 0x0E07B06C，读取计数并登记事件回调 0x0E07B040。鼠标原厂可分配位图 RAM 0x23006BEC，启动镜像 0x0E08F504=0xE080；接收器 0x23003B4C。鼠标 0x0E07A4B4 使用 LDAEX/STLEX 原子取最高有效位，接收器也复现相同语义。
- 仿真实测两个角色各成功分配 15→14→13→7，第五次返回 0xBAD0002，不写输出。初始可用位图递减；原厂启动至少已经有一次申请，不能把离线初始掩码当今天设备剩余通道。CC15 也不能独断为捕获空闲；运行中的实际 channel allocation、CC_EN、事件、权限必须独立核对。
- 52bit SYSCOUNTER 与 CC 的实际读取/同步语义、GRTC 任务捕获到达时间与低/高字读一致性，必须进一步建立。不能直接把 E1 SYSCOUNTER 读取无错误的事实推广到写 TASK/订阅或 CC。单 CC 若不断被覆盖，只保留最后边沿时间，不记录所有边沿。

### P0 / GPIOTE130

- 本地 Nordic 头文件 bin/nrf54h20_global.h、bin/nrf54h20_types.h、bin/nrf54h20_radiocore_peripherals.h：GPIO0=0x5F938000；GPIOTE130=0x5F934000，8 channels，CONFIG[n] 从 +0x510，MODE 0/1/3 为禁用/Event/Task，PSEL 起始 bit4、PORT bit9、POLARITY bit16。事件模式与 task 输出动作有本质区别，但 Event 获得 pin 的具体权限/输入复用行为未在 Orcus 实机验证。
- 鼠标原厂有 IRQ 0x0E07B000→0x0E07A744，实例状态 0x2300DB10；通用 GPIO/GPIOTE 状态 0x2300DA60；0x0E07AB96..0x0E07ABDA 修改 CONFIG[n]，0x0E07AC20 调原子分配器，0x0E07A600..0x0E07A668 有 callback/位图清理。运行时代码 0x23002614..0x2300264C（flash copy）按原厂记录指定的 pin/channel 配置 task 及启动输出任务；这些已有功能不能占用。原厂状态既有 pin metadata 又有动态 callback/channel; 不能接受“CONFIG=0 即空闲”。
- P0.08 SENSE=disabled，当前 PORT/SENSE latch 路线不能作为现成逐边沿捕获且 PORT 为聚合事件；不修改 SENSE。GPIOTE 专用 Event 方式在硬件架构上可能适合 P0.08 候选下降沿，但必须由实际原厂确认分配、无冲突和保持现有 PIN_CNF/方向，不能设 Task 模式或输出。全局 LATENCY 会影响共享实例其他功能，不改，也不强制常开时钟。

### 实际 GPPI/DPPI 域映射，而非预设同域

原厂鼠标 0x0E07C8DC 查询外设地址到 24B 域记录，直接在已核对镜像执行得到：

|外设|返回的记录地址|控制器|记录所指位图 RAM|复制启动值|
|---|---|---|---|---|
|GPIOTE130|0x0E089DA4|DPPIC130 0x5F922000|0x230074E4|0xFF|
|GRTC|0x0E089DBC|DPPIC132 0x5F991000|0x230074E0|0x0D|
|TIMER132/133|0x0E089DD4|DPPIC134 0x5F9B1000|0x230074DC|0x0D|
|TIMER020|0x0E089DEC|DPPIC020 0x53022000|0x230074D8|0xFFFFFFFF|
|TIMER130/131|0|该查询表无映射|—|—|

前述表名/位图仅是原厂代码中的软件资源。GPIOTE130 和 GRTC **的确处于不同记录域**，不允许向二者写相同编号 DPPI 而期待天然连通。DPPIC132/134 的后续记录字 0x5,0x8,0,0x10000，DPPIC130 为 0xFF,0xFF,0,0x20000；字段仍待完全追踪，不能定义为当前物理可用掩码。0x0E07C36C..0x0E07C412 原厂跨记录释放/关闭逻辑含 BASEPRI 保护、先释放多个分配再处理订阅寄存器；说明有配套跨域资源生命周期，不能临时绕过分配器。不据裸字面量选择 DPPIC channel 或 PPIB。原厂没有 TIMER130/131 通用表项不表示硬件不存在：鼠标报告定时器 **TIMER130** 0x5F9A2000（12个对齐引用，现有 USB 读调度已使用）；接收器 SOF **TIMER131** 0x5F9A3000，RF TIMER020=0x53028000。鼠标 TIMER132 有5个对齐引用，不能抢；TIMER133 无对齐引用也绝对不是可用证明。不能复用在用 timer 或把 GPIO event latch 当计数器。

## 3. 下一步最小观测架构及验证门槛

理论上优先无每边沿 CPU IRQ 的硬件路径：GPIOTE 专用 Event (下降沿候选) → 经原厂可分配、已证明所有权和方向的 DPPI/桥接 → 某安全专属 GRTC capture；若还有已证实专属且有界的计数器资源，额外记录事件次数。GRTC/计数器在不同域时，不可假设 capture 与 count 同步。若只能获得一个时间戳，则只做最后边沿观测，不能进行帧完整性判断。避免 8K 每帧额外 IRQ、USB 每包新查询和常驻忙轮询。既不控制曝光、不修改 RF/SOF/SPIM/回报率，也不更改输入上拉。无完整证据时保持关闭。

已新增独立纯软件 phase_edge_capture.py：默认所有资源门禁否。只有假设8项独立证据全部成立（已有输入/上拉保持、资源归属、exclusive native allocation、route/permission、计数/捕获一致性、事件速率边界及生命周期，和显式开启）才处理虚拟快照。在仿真中检查一致快照、52位时基和32位计数回绕、安全区间、跨epoch重建、漂移以外的计数异常、读宽超限、禁用/错误失锁重建，遇到不确定立即失效。若增加N次只保留最后1个时间戳，明确报告 N-1 个不可恢复的时间戳，frame_clock_verified 始终 false。重复读 count/CC 的一致性并不能单独证明异步域的原子性；必须事先由硬件语义和验证确立无交叉/在途事件的契约。示例 8 tick 护栏、1s 间隔、1 event/tick 是可替换的离线边界，并不是测得的硬件上限。

不再重复上一轮 5Hz 静止/移动测试；如果之后另获授权，先准备**独立**只读 E2 资源审计候选，优先读取经实际原厂确认的本核心 driver metadata，而非读取未知 SPU/权限寄存器。必须核对同一版本/生命周期 owner 的 RAM 位图及保留资源、GPIOTE config/publish/INTEN 与路由（只在已证明读权限的**具体**实例和通道）、GRTC 占用及事件配置；不要扫描未授权 MMIO，不触发 capture、不申请/占用资源。确实确认安全资源及最小可逆方案后，另行许可实验：先短暂的静止、垫上低速移动/停止，收集下降沿计数和最后时间，再与已知 SPI 读完成时间及各回报率对照。若刻意改变 sensor/USB 频率或相位、访问未知 sensor register、启用 GPIO 捕获或切换接收器，需要独立许可和可靠恢复方案。只有发现每帧独立且可控的边沿、完整覆盖、相位因果关系后，才可以讨论真实曝光对齐；无线必须再校准两独立 GRTC 的 offset/drift、RF 包关联与 SOF 目标。若无法证明权限、占用、信号物理含义或有界捕获，下一步需物理逻辑分析仪/厂商文档等证据，不能将运动数据就绪误认为曝光反馈。

E1 已验证空间只剩32B，最大10B；无需硬件捕获的 stateless E1 GET 已耗用可证明空间。E2 不得为审计盲目删原功能/侵占未证实空间。当前不生成固件。

## 4. 复现、来源、界限

- D:\SuperLamzu\.venv\Scripts\python.exe -B phase_event_resources.py：鼠标/接收器各4次成功+1次资源耗尽仿真、原厂域查询7个对象，零外设 MMIO 访问，不产出HEX。
- D:\SuperLamzu\.venv\Scripts\python.exe -B -m unittest discover -p "test_phase*.py"：56项全部通过（较 E1 既有47项新增9项）。不代表硬件时序验证。
- 头文件 bin/nrf54h20_global.h、bin/nrf54h20_types.h、bin/nrf54h20_radiocore_peripherals.h 对应已知平台定义。
- Nordic 官方 [nRF54H20 resource allocation](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/app_dev/device_guides/nrf54h/ug_nrf54h20_ironside_global_resources.html) 说明 SPU、GPIOTE/GRTC/DPPIC 的资源归属；[pin mapping](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/app_dev/device_guides/nrf54h/ug_nrf54h20_architecture_pinmap.html) 说明 pin domain/mux；[Connection time synchronization](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/samples/bluetooth/conn_time_sync/README.html) 提供跨域 DPPI/桥接参考。不能把参考板的 secure startup 配置套用到 Orcus。
- Zephyr 官方 [nrf54h20 SoC device tree](https://raw.githubusercontent.com/zephyrproject-rtos/zephyr/main/dts/vendor/nordic/nrf54h20.dtsi)、[CPURAD reference device tree](https://raw.githubusercontent.com/zephyrproject-rtos/zephyr/main/dts/arm/nordic/nrf54h20_cpurad.dtsi) 给出外设地址和参考 owner/channel 配置；设备实际资源仍以来自 Orcus 镜像和实机安全读取为准。
## 5. 原厂跨域分配器的进一步实证和 E2 独立只读候选（未打包、未刷写）

现有 E1 和早期受验证的原厂只读 GET 不提供运行时资源数据。0x81 是身份，0x96 op0/op50 是能力和版本，0x9D selector1 是 47B GPIO（IN/retention），E1 op51 魔数 0xD7 是 30B GPIO/GRTC 时间包络；无“读取任意地址”的许可或路径。没有向当前 E1 设备发送新请求。

原厂域查询不仅识别记录，0x0E07C22C 的实际资源分配函数，以及内部 0x0E07C070 筛选方向掩码并原子取最高可用位，已再次在原厂镜像运行。0x0E07C22C 先依据 source record+8、sink record+0xC 以及两个 record+4 所指的软件位图筛选，再进行原子分配。下表从相同的初始软件状态 DPPIC130=0xFF、132=0x0D、134=0x0D 各自独立仿真：

|原厂软件申请方向|结果|选择|申请后130 / 132 / 134|
|---|---|---|---|
|GPIOTE130 → GRTC|0xBAD0000|3|0xF7 / 0x05 / 0x0D|
|GRTC → GPIOTE130|0xBAD0000|2|0xFB / 0x09 / 0x0D|
|GPIOTE130 → TIMER132/133 所属域|0xBAD0000|3|0xF7 / 0x0D / 0x05|
|GRTC → TIMER132/133 所属域|0xBAD0002|拒绝|不变|

同一仿真内先申请 GPIO→GRTC，再独立申请 GPIO→TIMER132/133 或再次申请 GPIO→GRTC，两次操作均拒绝且不动状态/输出。这证实方向不对称，并且两个独立跨域申请会竞争原厂 source channel3；若以后需要同时计数和时间，必须证明原厂允许向独占事件扇出至两个目标的机制，而不是绕过分配器。仿真无任何外设 MMIO 访问，不能当今日设备已预留通道。GPIOTE 原厂 pin 映射函数 0x0E07A5EC 输入 P0.08=8 返回索引8；GPIOTE130 IRQ 实例0x2300DB10，原厂 pin metadata 依据 0x0E07A600 所用公式位于0x2300DB30（半字），只读 raw 记录，不将回调 bit8 或索引字段直接解释为硬件空闲。

phase_resource_audit_candidate.py 建立三种相互独立的内存构建：
- dual：保留 E1 魔数/长度/原观察 data 同时增加 E2 魔数 0x00D8、schema2、50B 扩展资源回复；实测**不能链接**，已证明空间总204B、最大150B（E1 sample148B + gate24B后剩32B），新代码不够放。未扩大资源池。
- resource_only：用独立实验 magic D8/schema2/38B 回复，替换实验 E1 GET（旧 E1 GET 会明确拒绝，不影响正式 β10 功能）。固定读取 0x230074DC/E0/E4 原厂 DPPIC134/132/130 软件位图、0x23006BEC GRTC软件free mask、0x2300DB30 pin metadata 半字，以及已实机验证的 GPIO0 DIR、PIN_CNF[8]。不读 GPIOTE/SPU/未知MMIO，不执行原厂分配器，不改变资源、不写 GPIO。已成功链接，内存验证21项，剩56B、最大26B。
- resource_timed：resource_only 数据增加仅已验证的 GRTC SYSCOUNTER 一次52bit raw时间读（busy/overflow立即拒绝，不等待）；魔数D8/schema2/46B。无法替代 E1 的“两个时戳夹住 GPIO 电平”旧功能，这个时间只是资源快照结束附近的本地时间，不是绑定边沿、精确快照时刻或曝光。24项真实Thumb回归，剩36B、最大10B。

两个成功候选保持原厂与正式β10功能，原组1 fallback GPIO GET4项保持、recipe 96种及ABI42项、1/2/4/8k有线调度仿真完全一致、原RF指令数无增、接收器两个HEX内存字节与已知正式版本完全一致。新增 read-only magic 分支在请求前和采样后做 E1 同一有线/报告timer/sensor ready 检查，访问的地址和回复长度严格固定。3种状态中途改变拒绝且恢复后成功。额外 MMIO 写0，RAM写仅原packet及栈，15B尾未侵占；直接路径栈最大48B，比E1多16B，**实机64B余量和水位未知**。不满足实机准入以前不交付实验固件、不发 E2 查询。

这份只读 raw 审计旨在排除不可用路径而非证明可用：
1. 若实际 DPPIC130 和132 在原厂初始化后任一方 bit3 已清，则当前原厂软件申请无法进 GPIO→GRTC；无需尝试盲目新配置。DPPIC134 bit3 不存在也排除独立对应资源；即使三个都有 bit3，两个独立申请仍会竞争，需先证明扇出和安全对称释放。GRTC free 掩码必须有初始化集合的有效位且与原厂状态不矛盾，无可分配位则停止。P0.08 metadata 若显示已有 callback/config，则必须先理解占用，不可覆盖。
2. 若软件位图有空余、P0.08 原厂 metadata 无冲突，仍**不能**证明 secure owner、CC capture、GPIOTE Event 权限、PPIB 路由电气语义、占用跨核一致性或计数器专属。只读软件掩码仅支持本核心原厂分配器当前认可的候选。多个 raw word 跨结构读非原子，不能当持有 reservation；后续真资源锁定必须经原厂可逆配置路径及运行权限证明。
3. 软件 snapshot 的最小实机增量仅为一次经用户另行许可的上述独立实验只读请求，若著名的候选 bit3 已占用则直接结束。没有必要重新做5Hz移动复测、随意读MMIO、申请 GPIOTE channels 或尝试频繁固件升级。在能确认实际 owner/受保护的代码空间/资源生命周期前，不建立部署版边沿捕获或 SensorLock。即使跨域捕获可以运行，也要测得 P0.08 每个光学曝光帧的反馈语义；运动关联本身不能证明。

新增离线验证：python -B phase_event_resources.py（含原厂方向分配/耗尽回归）；python -B phase_resource_audit_candidate.py dual/resource_only/resource_timed 各自仅生成内存并丢弃；python -B -m unittest discover -p "test_phase*.py"（61项通过；新增5项固定长度、nonce/schema、metadata宽度、GRTC flags/时间边界、旧响应解析测试）。本次当前E1、β10正式发布物及恢复包保持不变，无自动刷写或额外实机HID。
## 6. E2 独立实验鼠标包已生成（未刷写、未访问鼠标）

依据后续授权，仅将 resource_timed 的已验证内存变体独立打包为手动安装器（未启动Updater）。输出：

- release/RESOURCE-AUDIT-E2/ORCUS-H20-8K-RESOURCE-AUDIT-E2-MOUSE-ONLY.exe，1,570,742 B，SHA256 ea9c2d359520bdeed9dd3089cb45b8ea29cce9f403ca0730a59c3a7366e77a00。
- release/ORCUS-H20-8K-RESOURCE-AUDIT-E2-MOUSE-ONLY.zip，4,415,275 B，SHA256 f78d787f2620081c60a143de98a375adf2c75a3416bdb77771f0cbd42bf046ce。
- 唯一嵌入鼠标HEX E2_MOUSE.hex，SHA256 460ac574dda86aba2da5c6f88b70c486b8de853ad99c6c535654829f3b9c753d。正式β10三个文件及 E1 原先 ZIP/EXE 全部校验字节不动。
- 恢复 E1 EXE SHA256 6dc8555387da150fe73eba14de7edde1052def209a00954030a1e7bbd4c9e013；β7 EXE SHA256 2cedb91912d54a46837ef5b8a3922e4151b4b081d23c12cdbf7b5cff59638067。两份实际嵌入鼠标镜像、手动Update模式、原厂未修改updater、原SFX前缀与归档完整性均验证通过。E1 上一轮实机有效，不代表从 E2 的实际恢复成功已测。
- 新增 obs_e2_reader.py：仅允许 D8/schema2/46B 的 E2 一次性查询和已知只读身份确认，严格核对目标、版本、nonce、长度、schema、P0.08 metadata 半字范围以及 SYSCOUNTER flags；保留实际46B raw payload hex，无序列号/设备路径。host_request_ms 非运动延迟。由 reader 软件提示否定条件，仍不认定权限、资源独占或曝光。
- E2-manifest.json / SHA256SUMS.txt / README-READ-FIRST.md 及原样 E1/β7恢复目录已随独立zip。嵌入HEX、原厂loader、归档成员及所有zip文件SHA256 round-trip校验通过；无裸HEX、无receiver镜像、无bootloader替换。资源候选比较、正式功能回归、66项Python、24项新Thumb直接请求测试全部通过（新增5项host reader wire），所有真实设备测试未执行。详细安装及退出条件见独立中文README。

等待用户自行决定手动升级，PASS 后先确认正常基本输入，并另行协调一次用户许可的 E2只读审计。若任一测试异常停止；不盲目继续刷写、查询或配置。该包仍仅资源审计，不是 SensorLock。
## 7. 2026-12-25 E2 实机只读审计成功（仅一次，未配置资源）

用户自行完成 E2 Update 并明确确认基本功能正常、“继续”，已授权此次读取。执行已交付 package 中 SHA256 完全核对的 obs_e2_reader.py --once；必要身份 GET + 仅1次 E2 D8 请求，exit0、未重新发送。实际读取器输出及精确46B payload（不含设备序列号）见 backups/e2-live-observation-20261225T0503072000479Z/reader-output.json。仍是 LAMZU ORCUS VID/PID 37B0:0042、USB bcd0401、IF2、65B Feature、有线、0.0.1.9、beta10兼容；D8/schema2/op51、nonce 99632621 正确。用户基本功能确认及 E2一次有效回复并不等同全镜像或完整功能/延迟验证。

|实机返回|raw|与离线证据相符的含义|
|---|---|---|
|DPPIC130|0xFB|bit2 软件不可分配，bit3 仍在软件分配位图|
|DPPIC132|0x0D|bit3 在软件分配位图|
|DPPIC134|0x09|bit2 软件不可分配、bit3仍在软件分配位图|
|GRTC free|0x6080|仅CC7/13/14仍在本核心原厂软件可分配集合，原始0xE080中的15已分配|
|P0.08 pin metadata|0x0000|对应原厂 pin descriptor raw，callback flag 未置；非硬件 GPIOTE 所有权/占用|
|GPIO_DIR / PIN_CNF|0xBC / 0xC|bit8=0，输入缓冲连接、上拉、SENSE 与 CLOCKPIN 禁用，和 E1 一致|
|本地GRTC|63748727|单次局部上下文读数；主机请求31.5ms，与输入/帧延迟无关|

本次原厂软件方向分配 GPIO→GRTC 的必要 bit3 门槛通过，GRTC free 集合及 P0.08 描述符未出现否定信号。DPPIC130/134同时缺少bit2，支持既有资源已被使用的推断，不能抢占该路径。当前不自动分配3、不启用 GPIOTE、不写 PPIB/SPU/DPPI 或未知寄存器，不改变已用SPI/SOF/RF。快照非原子、真实硬件资源占用与跨核权限仍待证明，独立双路竞争问题未解决；frame_clock_verified 仍 false。此后仅开展原厂被动资源管理、跨域扇出及离线验证。
## 8. E2 后原厂 GPIOTE 单路捕获生命周期的离线再验证（没有启用真实资源）

### GPIOTE 原厂 pin 与 channel 分配路径

原厂 pin flag 结构与 Nordic [nrfx v3.13/v3.14 GPIOTE](https://raw.githubusercontent.com/NordicSemiconductor/nrfx/v3.14.0/drivers/src/nrfx_gpiote.c) 高度吻合。官方定义 bit0=in use、bit1=direction、bits2–4=trigger、bit5=TE used、bit8=handler present、bits9–12=handler index、bits13–15=TE channel；原厂反汇编分别进行相同操作，如0x0E07A720读取bit5，0x0E07A6FC读取bit1，0x0E07A6DC读取高3bit，0x0E07AC56..0x0E07AC5E设置handler字段。**E2 P0.08 raw0** 支持本核心 nrfx 驱动当前未登记此pin用途/TE/handler，但不证明其他核心、直接MMIO、传感器状态或电气信号未用。

精确发现原厂 GPIOTE130动态分配0x0E07AED8（实例索引×4+0x230074CC，P0/GPIOTE130实例1，所以实际软件available mask地址0x230074D0），释放0x0E07AEB0，initialized检查0x0E07AE94（控制块0x2300DB10+0xAC=0x2300DBBC 字节）。原厂P0描述符0x0E089B88/已初始化数据0x23006CFC均指0x5F934000、index1，原厂调配表0x0E089D70的动态申请支持标志为1。仿真从复制初始0xFF分配7→0，第9次0xBAD0002拒绝；不代表当前实机0xFF。实际原厂0x0E06ADD6..0x0E06AEB2对11个7B记录中的3个需要使用channel的记录调用该分配器（0x23007714 初始化表P2.02、P2.08、P2.07，其他条目channel byte=0xFF），还有另一动态驱动调用0x0E079AC6。不能用“8减3”代替实机剩余mask。

原厂 TIMER132 比较事件绑定至 GPIOTE 输出任务的路径已找到：0x0E06A7C0申请GPPI handle，0x0E06A7DC连接 TIMER132 0x5F9B2148 event→原厂 P2.07 Task 动态端点，0x0E06A7E6启用；RAM复制代码0x23002614..0x2300264C切换该任务输出。这与 E2 DPPIC134/130 同时缺bit2以及方向分配仿真强相符，进一步支持已有定时输出路线在使用，不动。

### 单路原厂事件配置，不重写GPIO配置

实际镜像中的下列原厂函数用假MMIO执行完成，不属于实机操作：

- 0x0E07AA98 输入配置：参数 p_pull_config=NULL、p_handler=NULL、trigger=HITOLO、指向已分配channel的指针。在完整 v3.14 ABI 中 p_pull=NULL 走跳过 GPIO 重配置的实际分支。仿真在 P0.08 metadata初始0、GPIO PIN_CNF=0xC、假定专属channel5时，仅写选择的GPIOTE CONFIG[5]，初始配置0x20080（MODE禁用、下降沿、PSEL8）；pin_flags=0xA028，ch_pin[5]=8，无 GPIO 或系统配置写。
- 0x0E07AF00(pin, int_enable=0)：清唯一 IN event，再设 CONFIG[5] mode Event，配置0x20081，没有写任何INTENSET，没有每边沿CPU IRQ；若用错E1当前无TE元数据直接调用，会落到PORT/SENSE路径，绝不能这样调用。
- 0x0E07A964：原厂禁用只写选定的INTENCLR组掩码和CONFIG mode，未改GPIO PIN_CNF。用原厂input configure trigger NONE、p_pull=NULL 清除pin_flags和CONFIG，保留GPIO输入/上拉，不调用通用pin_uninit；官方和原厂0x0E07A9F4..0x0E07AA78证明通用uninit会改PIN_CNF为默认配置，不适用于本实验。原厂ch_pin缓存可能仍留此前pin，未来必须在独占生命周期中完成已持有资源的安全清理/恢复（本次仿真辅助恢复原始值）。

### 原厂 GPPI 生命周期和扇出明确限制

原厂handle分配0x0E07C418、释放0x0E07C84C，软件handle bitmap 0x230074D4，handle记录0x2300DC64每项12B。原厂0x0E07C4F8使用已给定handle及事件/任务端点进行实际跨域申请及写publish/subscribe。**返回值不是可靠错误号**，必须核对handle记录、预期软件mask变化、PUBLISH/SUBSCRIBE读回。0x0E07C148(handle,1/0)按记录启用/禁用每个域的对应位。0x0E07C740释放route时先返还软件mask再清端点，调用现场必须确保串行化及无在途事件，不能在线无保护使用。

原厂0x0E073F5A实际有同一已配置域的附加任务端点例，属于已知原厂支持的同域扇出。公开 Nordic [GPPI API](https://raw.githubusercontent.com/NordicSemiconductor/nrfx/master/helpers/nrfx_gppi.h) 亦要求新endpoint在已连接的route内，nRF54H secure core决定桥方向及资源所有权。旧 [nrfx v3.11 GPPI](https://raw.githubusercontent.com/NordicSemiconductor/nrfx/v3.11.0/helpers/nrfx_gppi.h) 说明单一事件的第二次跨channel publish会覆盖第一次而非自动转发。原厂实际attach函数0x0E07C44C在 fake MMIO 上用于第三域TIMER132 COUNT，写了SUBSCRIBE=0x80000003却**未**扣减DPPIC134软件mask，也未建立该域/桥独占。所以这个API在此不能安全完成第三域的计数扇出。原有两次独立GPIO→GRTC及GPIO→TIMER申请亦相互竞争bit3。若未来验证一个source安全占有两sink的硬件拓扑/权限及原子多资源分配，方可研究计数；当前只保留单GRTC最后一次捕获时刻方案，明确无完整计数。

### 可逆原厂生命周期纯仿真

新增 phase_capture_native_lifecycle.py，以真实 E2 raw payload 哈希和解析字段作为已测的软件mask，构造其它GPIOTE/GPPI资源完全假设的运行态。35个case真实原厂Thumb函数在Unicorn内仿真：8种可能的专属GPIOTE × E2软件CC三个候选7/13/14，默认OFF、证据不足、资源耗尽、占用端点拒绝、假想另一线程抢占、绑定/启用后故障、部分端点绑定及撤销失败。全部预期通过。不是实机资源选择，不把任意假设channel应用到设备。实际原厂分配、PUBLISH/SUBSCRIBE与CHENSET/CLR仅发生在假MMIO页，不写GPIO DIR/PIN_CNF、不触碰SPI/RF/SOF、无硬件Task capture触发。停止时先禁事件再禁route，使用0x0E07C4AC在独占状态清端点并读回后才允许原厂释放（避免先把mask返还造成竞态），挂钩错误由模型拒绝并回滚；若某端点清除无法确认则隔离且不把资源还给其它所有者，明确reset/recovery required（不是实际可安全停机证明）。假MMIO没有真实CHEN副作用、捕获硬件、异步桥传播或权限fault模型，实际隔离/回滚仍须验证。

在实际启用之前还缺：真实GPIOTE/GPPI handle软件mask及GPIOTE初始化状态；该次实际分配的GPIOTE channel、GRTC CC、桥路的许可及当前CONFIG/PUBLISH/SUBSCRIBE/CCEN/INTEN/CHEN状态；native原厂生命周期互斥、睡眠/断连自动停止、在途事件有界drain、读回失败安全退路。E2目标软件mask通过并不证明这些。NRFC公开GRTC HAL [nrfx v3.14 GRTC](https://raw.githubusercontent.com/NordicSemiconductor/nrfx/v3.14.0/drivers/src/nrfx_grtc.c) 有捕获任务及CC读取API，[GRTC HAL](https://raw.githubusercontent.com/NordicSemiconductor/nrfx/v3.14.0/hal/nrf_grtc.h) CC读先高后低，不承诺连续异步更新时完全一致；GRTC捕获次数无法由单CC推断。新增 phase_latest_capture.py 只观察最后的有效捕获值和相对时间上下界，默认OFF、显式硬件coherence/epoch/权限契约、回绕/时间窗口/迟到等保护，event_count_known/frame_clock_verified 永远false；6个新增模型测试，全67 phase+5 reader=72项通过。即使后续验证事件时戳也不宣称光学逐帧或无线闭环已成立。
### E3 资源扩展的实际内存链接与风险取舍（未打包）

phase_resource_audit_e3_candidate.py 已完成独立、无真机的实验构造。E3 新魔数D9/schema3/46B，替换 E2 实验 GET；保留 E2 的原始DPPIC130/132/134、GRTC free、GPIO dir/pin_cnf、P0.08 metadata（原 metadata 的高16位空余放置 driver state byte），去掉 E2 非边沿的单次GRTC上下文时间，加入已由原厂函数/SDK/反汇编交叉证实的 GPIOTE130 原生 channel available mask 0x230074D0、GPPI handle mask 0x230074D4 与 GPIOTE initialized状态字节0x2300DBBC。只从固定 RAM 读取这些字段并重用 E1 已证实的 GPIO DIR/PIN_CNF，只将原厂 mask 原样返回，没有读取任何新MMIO、没有资源分配或Event配置。21项新Thumb测试通过（含旧D7/D8拒绝、坏包、初次/中途状态改变、效果恢复），原厂 cap/GPIO、配方回归、1/2/4/8K timing模型、接收器两个镜像等保持。候选实际链接后剩32B最大连续10B；命令直接栈56B，实机水位未知。没有写HEX、没有准备安装器，也没有新增实机请求。

E3 软件审计回报的必要证据：GPIOTE130 driver state 未初始化、available_mask为零或含未验证位、GPPI handle mask为零、任何前述E2 bit3/CC候选消失，都足以否定当前路线或停止复核。若软件字段通过，只是能继续研究原厂分配管理；并不证明这些通道/桥在安全核心配置中实际上可用。当前 E2 已两次顺序实验读取，**不急于为单纯新增软件字段而再次刷写**；仍缺具体端点权限/硬件占用、真实捕获值和有界清理、安全持久状态及足够可信代码空间。真正可安装的观察固件必须解决这些问题而不是仅增加另一个工具接口。 
## 9. 最小低时长单GRTC捕获候选的终止边界（纯离线，未发布）

phase_single_capture_window.py 建立两个真实 Thumb 内存组件：默认门禁关闭，仅内部已确认专属通道及权限才允许读取选定 GPIOTE 的 IN 事件与原已验证 SYSCOUNTER、本实验实际最多 **32** 次有限轮询、64 GRTC tick 软件时限；运行状态变化、BUSY/OVERFLOW、越限或不合法编号立即拒绝。读指定已停用且有完全确认drain的 CC7/13/14 两次高低字并比对，非一致、非法高位或未获许可拒绝。19个组件仿真case通过（无效时输出不写、默认OFF无外设读取、0硬件写入）；新增6个校验模型测试，完整73 phase+5 reader = **78项**。时间夹取接受的只有有效窗口内最后一次捕获，不保证事件次数或曝光源。没捕到短窗口事件既不证明P0.08没脉冲，也不应当场修改配置/自动重试。

实际执行顺序设计仅在前置条件完全成立时可行：一次明确授权且固件内部可信profile gate → 已验证软件状态 → 原厂资源申请（GPIOTE/CC/GPPI handle） → 仅在**已知读权限**下确认所分配的具体端点寄存器、原始GPIO配置、IRQ和CHEN/CCEN均不冲突 → 禁用状态下设置原厂输入下降沿（无pull/config写/IRQ），绑定单路，按原厂启用route后才开Event → 有界短观察 → 先关Event、关route、等待已证实有界在途脉冲drain → 检查capture有效与时戳落在窗内 → 确认端点清除并恢复原有归属，最后返还原厂软件mask。命令线程结束不保留实验状态。若无法确认清除/恢复，隔离所持资源并要求恢复，不能把污染channel交回正常allocator。在真实捕获后必须能按明确硬件语义恢复CC数据或证明释放disabled专属CC允许残留值。原厂可核的释放路径主要是软件位图与compare路径，不证明这种真实捕获清理已被验证。上面所有步骤只有组件/假MMIO验证，不是可刷运行的实现。

已确认三项不可由本组件解决的阻碍：

1. Nordic [UICR/PERIPHCONF 原厂安全配置](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/app_dev/device_guides/nrf54h/ug_nrf54h20_ironside_global_resources.html) 明确 GPIOTE channel、DPPIC channel、GRTC CC 和 GPIO pin 均各自有SPU安全归属，PPIB方向由secure配置。原厂初始化0x0E07B078确实会清理四个已允许GRTC事件寄存器，匹配E2软件mask，只证明原厂期望资源范围，不证明所有未用CC的真实capture读写权限。公开新版本 [IronSide ABI](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/releases_and_maturity/abi_compatibility.html) 有PERIPHCONF服务读取能力，但当前Orcus secure binary版本、API/访问许可未识别，不调用未知安全服务。实际本地0.0.1.9/β10鼠标镜像地址只在0x0E067000..0x0E091EA4，接收器CPUAPP/CPURAD都是各自App image；查本地已授权工程没有发现可信的该板UICR/PERIPHCONF/设备树配置文件，不能拿Nordic DK配置冒充本机。不要扫描/改写SPU、UICR、PPIB或bootloader。
2. 64 tick/32轮是软件限额，**绝非硬件自动退出时限**。线程可能被高优先级IRQ抢占或发生fault，恢复后拒绝超时也不能回溯保证已停止，不能为了保证限时关闭整段中断；真实route可能仍开。另需有明确、独占、可审计的安全硬件截止/断连清理/复位恢复或严格可验证的执行条件。不能拿原报告TIMER130、RF TIMER020、原已用TIMER132或未知TIMER131/133强做定时回退。
3. 只计算真实汇编观察组件192B、静稳CC读64B，合计256B，另需至少E1式请求门禁24B及原厂资源管理/预检/故障readback/rollback的调用与栈。经已证recipe压缩及literal重用后实验前完整可用空间204B、最大连续150B，当前实现连两个组件都放不下，更不用说事务。不能拿空白FF/00当可注入空间。代码大小指该验证版本，非对所有可能实现的数学下界，但当前没有合法完整布局；暂不生成任何边沿捕获固件或另刷E3。

因此真正的 native SensorLock 仍缺：该板实际资源归属/桥向证明、足够已审计固件布局与可恢复生命周期、GRTC CC的当次capture有效/一致性、P0.08或另一个传感器信号每曝光帧反馈（运动关联不够）、明确的曝光相位控制接口。即使取得最新一次GRTC捕获，不能据此实现每帧的闭环。

## 10. 可继续的无新硬件资源软件同步路线

### 运动数据链路只支持样本观测，不支持曝光反馈

重新比对真实镜像：0x0E06D7D4 SPIM结束跳过RX首字节并通过原厂回调；0x0E07EEE0 六字节解码，仅保存第2字节0x2300F377、status bit5反相至0x2300F378、status bit7/bit3和dx/dy到0x2300E04E，调用原消息队列；0x0E072D64消费者将0x2300E030每次回调增量，0x2300E032仅在status bit7对应的首标志非零时增量。两者是**读处理次数/运动阳性**，不是 sensor frame counter。测量可读取既有值但不能从中恢复每帧时刻。SPI DMA开始0x0E06DCB8到完成/队列/报告存在时间，各阶段时间不同。已有 SOF/LOCK 定位的是**SPI启动**相对参考相位，不能当 SPI完成、USB IN 或光学曝光；没有可信数据时不加每帧GRTC访问/新共享RAM记录。既有报告timer captures和状态字段不可挪作新计数器。此前已验证 bounded GRTC读候选32B而正式β10最大单池仅14B，需要额外安全布局、样本关联与RAM生命周期；不因软件可读GPIO就假称逐帧同步。

本地 D:\SuperLamzu\vendor\hyperdrako\ko1_cfg.py 的已知 (07:42)/(06:53)/(06:62)/(06:6D)/(06:6E) 名义 FPS/档位配方，并未提供 Orcus 曝光帧计数或安全逐帧执行器。SuperLamzu frame_timing.py 的 PAW3955 标注是参考模型，不能确认 Orcus的精确sensor型号；工程FRAMESYNC_RESEARCH.md、REGISTER_LATENCY_RESEARCH.md 的对照已经排除盲复制其他型号。ORCUS启动18:41/43/46为单次原厂常量，不存在Viper训练循环，18:40没有原厂写轨迹；15组配方均无相关访问。其他鼠标研究01:53探针出现慢时钟风险，当前原厂27个静态直接/远跳SPI读取点无53且不可排除其它路径，故不能测试未知读写。查所授权本地SuperLamzu docs/vendor、工程和EL1/OP1配置/封装包，未发现该板精确PAW官方寄存器资料；公开PixArt官方搜索未找到能确认这一型号逐帧计数/曝光控制的文档。不要用同地址、同值或其它芯片行为猜测。原厂SPI时钟约束不变，无强开16MHz。

### 最有价值的独立软件修复：有线SOF最新配对守卫

现有 wired.py 的原版控制器用 16bit SOF/SPI counters 只做 XOR 非零判断，把每边各发生一次与多次/丢失导致的最后一对混为一谈；没有每事件独立采样记录。phase_guard.py 在现有 opt-in trim 路径改为独立模65536计数差都等于1才允许计算相位，其他路径按原厂回退/缺样处理。已重新运行完整原始镜像/候选 288 组，128组原路径字节级行为一致，160歧义拒绝，原版有128组歧义误接受，实际编译通过既有全部配方/ABI/按键/模式测试；接收器不动，剩可信30B、最大14B。

新增 phase_wired_guard_cost.py 比较各回报率8种情景共32组真实 POST Thumb 程序指令数/栈/定时器写入：
- 默认OFF 11→11 指令、无线分支23→23，栈32B均不变，MMIO写不增。
- 正常每路1个新样本（含16bit回绕）在1/2/4k 100→106，8k 105→111，栈32→36 B，CC0写次数不增。
- 缺SOF依旧原厂回退；多SOF样本减少14条、多SPI样本减少22条，避免错误相位校正。不声称CPU指令数等于实际微秒延迟。
- 没有新增每帧中断、传感器操作或硬件资源。严格说只证明不从模糊的一对计数/时间戳继续调相；不保证不再有任何异步关联冲突。可作为独立β10后续修复候选，当前不发布。现有SOF修正保护−8..+7µs及晚到/切换回退保持，不放宽。

用户现有OrcusConfig GUI 的「有线 USB 同步 → 仅本次应用/刷新读数」及经确认的0x96 op50 GET已经能看 lead、status、SOF/SPI启动时间戳、16bit计数及fresh、最后周期/每ms节拍/SPIM130标称分频，不需要新GPIOTE/DPPI/CC或刷机。当前默认关闭；若以后用户另授权，先保持DPI、回报率等不变，在有线实际使用中短测现有SOF状态/计数、同条件确认有无缺读/晚到，再决定是否试用上述守卫。GUI当前两次读取仅说明计数变化，不能当逐时隙配对或端到端延迟。48µs是现有GUI起始值，不是测得的最佳值；越大的提前量通常使取样更早但提高守住报表截止点的余量。模型（假设20k free-run + 8k报告、3000ppm漂移，以参考设备的固定28/5/4µs处理/传输参数）lead16/32/48µs的平均捕获年龄69.06/85.04/101.07µs，但均仍每报告2或3个传感器帧，不能根据仿真把16设置为Orcus最低稳定提前量，更不能称为实际延迟。需要真实SPI完成→USB提交与USB IN截止下界再校准。

### 无线相位链路

实际原厂0xAA执行器可做正向一次 stretch，复现原厂sticky pending让另一序号再次应用并误消耗未发送普通数据，未发现安全SOF生产者。phase_rf_closedloop.py 本次重新验证：在Python模拟已绑定owner/确认/时基下，三组各4000时隙、−200ppm、噪声/缺测/ACK丢失，真实Thumb重放各101次预计变形，合成P99 1.650、1.675、1.650µs；不是实际空口、接收器USB或鼠标延迟。未确认原厂接收器SOF TIMER131启动、RF帧与USB报告身份/共同参考、已验证真正pending所有权插入空间；禁止强启TIMER或直接写pending。未来如能建立接收器本地同一时基已识别RF/USB事件与确认，才可评估安全伸长owner与限幅。正常无线热路径、接收器程序、8K LOCK维持当前，不擅自新增持续辅助IRQ。

综上：可靠软件同步守卫是可量化的**下一项独立性能/稳定性工程候选**；SensorLock原生曝光闭环与8K无线硬件相位闭环目前无法安全交付，更不能承诺媲美XBAB实测延迟。最少缺失输入为该真实板级 sensor/frame/曝光安全时序资料（或能证明电气/光学帧反馈的测量）及真实secure资源归属/合法代码布局；不需要再作低频P0.08移动复测，也不建议只为更多RAM位图重复刷机。所有实验输入输出和脚本留在项目内，E1/E2发布ZIP原SHA核对不变；工作停止在清晰可复现、未发布的离线证据。