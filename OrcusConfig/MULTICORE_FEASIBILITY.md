# ORCUS MCU 双核分工：可行性与离线理论预算

适用范围：ORCUS H20 8K 鼠标 W4（实际重建并核对 HEX SHA256）、Crystal
接收器 R4。仅离线研究，无实体设备访问、采样、修改或刷写；不是多核固件。

## 已证实的现有硬件/固件路径

- Nordic nRF54H20 是异构 AMP，而非操作系统的通用 SMP。CPURAD 固定
  256 MHz；CPUAPP 最高320 MHz，可有DVFS。CPURAD 上的延迟工作不因
  CPUAPP 提升到320 MHz而自动加速。
- ORCUS 鼠标固件入口 0x0E07EFF2..F6 向原厂 SPI 函数 0x0E06DC34
  传入寄存器命令0x16及长度6。真实指令写入 TX/RX MAXCNT 均为7。
  SPIM130 8 Mbps，56 bit 串行传输至少7 µs（不含片选延迟、
  CS/SPI控制同步或传感器等待）。EasyDMA 异步传输，CPU并非逐位发送。
- 鼠标原厂 SPIM130 0x5F9A5000，IRQ 421 在 0x0E06D926 注册；
  TIMER130 IRQ 418 在0x0E06DD7C注册。DMA busy 由0x0E06DC84先于START
  置位、0x0E06D7A0 END handler 检查事件，0x0E06D7DE先调用解码回调，
  0x0E06D7E6后清busy。原厂解码 0x0E07EEE0 同一CPURAD执行。
- W4 Direct 与 Thread 只是在同一核心采用不同消费路径：前者无线
  直接回调、后者进入消息队列及线程；原来的所有权/回退仍保留。
- Crystal CPURAD 同时承载无线及USB相关路径，原厂 CPUAPP 镜像完整保留。
  ORCUS 项目三镜像仅包含 mouse CPURAD、receiver CPUAPP 与 receiver CPURAD。
  没有可合法重新构建的鼠标 CPUAPP 工程/镜像或经证实的双核输入共享端点。

## 评估分工，而不是强制更改硬件

| 路径 | 关键串行工作 | 额外等待 |
|---|---|---|
| 现有单核热路径 | RAD发起SPI DMA→RAD END→RAD回调→RF/USB | 原有IRQ/调度 |
| APP处理SPI、RAD负责RF/USB | RAD请求→APP发起SPI DMA→APP END→RAD发布 | 至少请求与结果交接、共享缓冲同步 |
| RAD保持SPI中断，APP仅做解码 | RAD END→APP解码→RAD发布 | 至少请求与结果交接 |
| 固定编译期APP SPI和独立相位调度 | APP定时→SPI DMA→APP处理→RAD发布 | 至少结果交接，另需跨域时基和模式生命周期验证 |

最后一条的请求可不按每帧发送，但前提是 APP 独立调度与原 SOF/RF
相位精确同步、实际资源支持、切换所有权有证据。当前没有这些证据。
拆出 SPI 也不会改变传感器曝光相位、串行时钟或 USB/RF 周期。

本地离线真实 Thumb 仿真：四档回报率、三种合法模式，共12组，SPI
START执行93条；END经过原解码到下游服务桩边界，Thread97条，Direct131条。
这是指令计数而非执行周期；外设等待、线程调度、下游回调真实处理、IPC
都未测。**不能凭计数说 Thread 比 Direct 低延迟**。

极乐观地按每指令一周期、APP与RAD代码成本完全相同：
- Direct全部224条移到320MHz，最多在这一理想模型中省0.175µs；
  仅将131条 END/处理移过去省0.10234375µs。
- Thread全部190条移过去理想省0.1484375µs。
- 双核收益的必要条件（用于假设预算，不是实测）：节约的RAD抢占等待
  + 同等工作频差收益 > 请求/结果IPC开销 + APP抢占及同步新增等待。
  无争用时，Direct全部移出的总额外开销应小于0.175µs才有净收益。
- 8K周期125µs；例如设想16µs提前量，假设Direct全路径理想时间
  7.875µs，完全移到APP后基础7.7µs。额外两次IPC各5µs时为17.7µs，
  可能错过整周期；如果RAD另有10µs抢占而APP没有、两次IPC各2µs，
  同一假设下双核才可能避免此类迟到。这些延迟参数都是假设，并非
  Nordic官方的实测IPC延迟，也不是实机性能预测。

复现：在 OrcusConfig 下执行
`D:\SuperLamzu\.venv\Scripts\python.exe -B phase_multicore_budget.py --thumb`
（实际源镜像只读、模拟MMIO、无HID）。省略 --thumb 只执行独立数值模型；
带 --thumb 还复现12组现有固件路径；已通过参数校验和模型自测。
模型包含8K的16/32/54µs提前量及多种假设IPC开销，比较截止时间与整周期漏报。
结果应理解为条件敏感性，不应作为真实延迟。

## 正规工程前提与安全切换生命周期

Nordic公开资料支持编译期的外设/IRQ归属，以及系统设计阶段配置
IPC实例。APP-RAD需双方可读写的共享RAM和明确的信令；原有全局资源
是受系统启动配置管理的，不能当作一个驱动GUI的热切换选项。

如果将来厂方提供正规可构建的双端工程、板级分配与适用资源授权，
仍应首先保持硬件归属固定，仅评估在用户态处理任务中安全切换是否可能。
切换模型必须保证：

1. 一个采样只有一个生产者；DMA和下游报告拥有明确生命周期，
   使用有界而非无限堵塞的共享记录。
2. 模式切换前禁止新任务进入待交接阶段，完成或安全取消在途DMA，
   保留累计位移和按键一致性，避免重复发布或无声丢失。
3. 单独的模式代际和消息序号，延期确认不能作用于新代际，
   双方确认所有权之后再切换。失败、对端未启动、休眠/唤醒或断连，
   保持或完整恢复原有单核路径；默认原配置。
4. 静态资源证明、全功能回归、实时截止期限/抖动和USB/RF同步需有
   真正的证据，才能开发并对用户暴露可用开关。

当前没有满足这些前提的已授权项目源码和板级证据。因此本轮不会新增
IRQ归属、CPUAPP或跨核访问配置，不生成“多核开关”或实验固件。保持
SPI EasyDMA异步和CPURAD热路径，是现阶段可证实最低开销方案。
R4是已经独立验证的正常接收器优化，绝不是双核改造或原生SensorLock。

## 官方资料
- [Nordic nRF54H20 CPU architecture](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/app_dev/device_guides/nrf54h/ug_nrf54h20_architecture_cpu.html)
- [Nordic clock management](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/app_dev/device_guides/nrf54h/ug_nrf54h20_architecture_clockman.html)
- [Nordic assigning peripherals](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/app_dev/device_guides/nrf54h/ug_nrf54h20_assigning_peripherals.html)
- [Nordic IPC](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/app_dev/device_guides/nrf54h/ug_nrf54h20_architecture_ipc.html)
- [Nordic global resources](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/app_dev/device_guides/nrf54h/ug_nrf54h20_ironside_global_resources.html)
- [Zephyr official nRF54H20 devicetree](https://github.com/zephyrproject-rtos/zephyr/blob/main/dts/vendor/nordic/nrf54h20.dtsi#L1085-L1100)

