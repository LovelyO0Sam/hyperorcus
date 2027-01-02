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