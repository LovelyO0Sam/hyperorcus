# W24 / R22 相位实验

仅适用 ORCUS H20 8K 鼠标（37B0:0042）和 CRYSTAL 8K 接收器（37B0:0036，0.0.1.9 基线）。未上机。可能停帧、丢配对、无法枚举或无法降级。先备份配置，准备备用输入设备，下载回退包并核对 SHA256SUMS.txt，确认有可用的厂商恢复方式。若之前用 R18C，先用 W20 工具关闭实验并给接收器断电重启。退出其他配置程序，稳定供电，分别手动安装 RECEIVER-ONLY 和有线直连的 MOUSE-ONLY。重新上电，先在默认关闭状态检查枚举、移动、按键和配置。

## 操作顺序

固定 8 kHz，先有线，后拔掉鼠标线用配对接收器。每次仅执行一条命令，待工作线程处理后再查 status。第一次先运行以下对照，启动后分别在静止、连续画圈、急停后查状态。不要高频轮询。

    .\W24-Control.exe usb status
    .\W24-Control.exe usb sense
    .\W24-Control.exe usb status
    .\W24-Control.exe usb off
    .\W24-Control.exe usb status

每次换档前都先 off 并确认恢复。将 sense 依次替换为 wired、probe。只有在 probe 无故障且运动时有有效投票、能接受动态写入风险时，才单独试 track。无线将 usb 替换成 rf，依次试 observe、pll 64 3、probe、track。例如无线对照如下。

    .\W24-Control.exe rf observe
    .\W24-Control.exe rf status
    .\W24-Control.exe rf off
    .\W24-Control.exe rf status

- 启动后 active、compare、timebase 应为 1，cycles 递增，fault 为 0。关闭后 active、request、queued、snapshot、compare、timebase 应全部归零。status=4 是故障锁止，不能当作锁相成功。发生异常、停帧、无响应或 fault 非零时停止，能通信则先 off 并复查，恢复失败则断电重启并按 RECOVERY.md 回退。
- sense 只统计地址前和数据后 P0.08 的 LL、LH、HL、HH 组合，不逐帧写 U。wired 和 observe 为基础门控路径。所有实验档均临时配置传感器。probe 和 track 额外增加一次 SPI 写和两个比较中断，时序开销需要实测。
- probe 在每个门控窗口固定写 07:42=0x19，计算调节建议。track 启用有限反馈。rf probe 观察无线相位，rf track 同时启用 RF PLL，默认目标 64 µs、调度提前量 3 µs。独立 rf pll 支持目标 40–96、提前量 0–5。无线反馈仍使用空 ACK，普通配置优先。source=1 是软件估计，配合 fresh、observations 增量、phase_us、outliers 及 longer/shorter 看是否持续反馈。R22 正常不应出现 source=2。

## 传感器实验假设

计时器名义时点（µs）依次为 46 写 07:40=41，50 写 07:42，56 采样后写 07:40=40，74 和 84 再采样，91 采样并启动 burst 地址，96 启动数据，106 检查并采样。寄存器值按十六进制，控制台 U 按十进制。首次配置和恢复也以门控包围时序组，读回核对后运行。逐帧写入只检查传输，未逐帧读回。

levels 为 56/74/84 三次 GPIO 电平。仅当 91 为低、106 为高且有有效移动增量时投票。100 推测偏早，110 为目标窗，111 推测偏晚。其余不调节。连续 8 个同向合格样本后，track 尝试下一帧写 U=26 或 24 一次，随后回到 25。没有合格的 110 时最多四次，budget_used=4 表示暂停调节，看到合格 110 后恢复。streak 为连续票数，vote_U 为方向记录，next_U 是计划值（初始化 0 代表默认 25），fast/slow 在 probe 统计建议，在 track 统计发出的调节计划。它们不能证明写入生效。

P0.08 可能只表示数据就绪。上述时间窗、U 调节方向、门控生效和曝光的对应关系均未实测，仍有停帧风险。若 fast/slow 始终为零，不能据此认定已同步。建议同时记录光电探头、P0.08、SPI CS/SCLK/MOSI 和 USB SOF/IN，比较固定 U 与单帧调节后的光脉冲相位。没有光学证据时只报告电平与传输时间。W24 新增非零位移条件下持续平坦电平退出：连续 16 帧触发恢复；静止时不误触发。传感器冻结且位移完全为零时仍无法与真正静止区分。

## R22 时间参考

使用 14 位 DSTS.SOFFN 及中断入口 GRTC。相邻帧且与估计基准间隔 117–133 µs 时才有效。更早的样本直接跟随，迟到的样本每十六个微帧最多向后修正 1 µs。持续中断延迟仍可产生偏置。RF 周期修正步长 1 µs，死区 ±1 µs，近端和远端冷却为 48 和 20 个时隙。保留标准 R18 相对报告快速提交及原端点忙处理。

[nRF54H20 寄存器定义](https://github.com/NordicSemiconductor/nrfx/blob/master/bsp/stable/mdk/nrf54h/nrf54h20/nrf54h20_types.h) 有共享 USBHS PUBLISH_CORE 和 GINTSTS.SOF，未确认独立 PUBLISH_SOF。共享中断事件无法保证只捕获 SOF。R22 不新增 DPPI 占用，不使用 R18C 的 CRCOK 捕获，未实现跨核仲裁或纯硬件 SOF 锁存。offline.json 中 hardware_model=true 是独立的 CRCOK 状态合格后读取 GRTC 的 IRQ 时间戳仿真；它并非 DPPI 硬件锁存，也没有打包成可刷接收器。所有离线结果均不代表实机延迟或曝光锁定。

## W24 / R22 新增
无线二段环路只在 RF 当前相位距目标不超过 2 µs、本地 lead 已锁定且 RF 修正冷却结束时下发传感器 U 校正；仍无法证明 P0.08 是光学曝光。R22 仅在原厂 4 Mbps MODE=9 条件下生成测相反馈，对 11 字节包扣除 8 µs 理论空口增量；校正跨轮次时丢弃反馈，不影响运动数据。此为理论包长补偿，不等于实测绝对 RF 时隙或硬件 CRCOK 捕获。CRC IRQ 变体仍仅离线对照。

## 硬件路径研究边界

- Nordic 的 H20 USBHS wrapper `EVENTS_CORE/PUBLISH_CORE` 对核心中断生效，不是独立 SOF 输出。端点与 SOF 事件并发时，共享捕获值与 pending 位不能唯一恢复 SOF 边沿。维持 IRQ/GRTC 估计，不修改 USB 中断掩码或写任意 DPPI。
- H20 原厂 CPURAD 本地 allocator/释放函数离线执行 2,048 种掩码组合，成功分配后恢复、资源不足原子失败。两个独立本地状态可以同时申请同一通道；本地关中断不能替代 CPUAPP/CPURAD 的全局仲裁。另有独立的单服务租约模型：以所有权和 generation 防止交叉占用、过期释放，未集成入任何 MCU 固件。
- Nordic [IronSide SE ABI 变更说明](https://github.com/nrfconnect/sdk-nrf/blob/main/doc/nrf/releases_and_maturity/abi_compatibility.rst) 说明 v23.3.0+26 起有 PERIPHCONF 服务；当前 ORCUS 原厂包不包含可确认的安全固件版本和双方共享仲裁服务。不能用静态空闲位或任意地址来代替实际资源授权。此版不调整 CPUAPP 镜像、SCFW/安全配置或 DPPI 路由。
- W24 仍只验证时窗控制与位移入账；未知的光学曝光至 DATA_READY 处理时间使得 MOTION 边沿不能唯一确定曝光时刻。公开参考也要求特定硬件标定。无独立帧反馈或光学证据时不能称完整 SensorLock。
- R22 使用新 DA 标记，与 R20 的 D8 反馈不混用；W24 和 R22 应配对。DB 为 CRC IRQ 对照模型，不是可刷硬件捕获版本。


## W24/R22 同包接收门控
R22 仅在原厂新包序列确认 r7=1 后生成 DC 实验反馈，重发包和旧 DA 反馈不再用于 W24 PLL。普通 ACK、队列和原厂 CRC/RXMATCH 判定不可更改。原厂 ADDRESS 硬件锚点仍是独立离线研究；本可刷候选未启用新 DPPI、未使用硬件 SOF、未证明光学曝光相位锁定。仅可手工测试，默认关闭。

R22 feedback marker: DC. DA/D8 are legacy and ignored by W24. DB is the separately modeled CRC IRQ variant and is not emitted by the released receiver. 32 new/retry/queue gate tests plus 64 native CRC-to-ACK tests (bad CRC, wrong RXMATCH, deadline, retry) passed. No live-device verification or hardware exposure-lock claim.
