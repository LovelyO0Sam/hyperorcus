# R17C 可选硬件捕获实验，仅适用于 CRYSTAL 8K 0.0.1.9

这是标准 R17 的替换版本。只在已经保留恢复包、确认厂商更新模式可用并完成 W19/R17 对照后考虑测试。未确认芯片权限、其它核心占用和实物总线时序。硬件访问可能导致故障、失联或无法进入升级模式。若没有可靠恢复条件，请只用标准 R17。

此固件在接收器启动时即尝试分配硬件通道。鼠标 off 只关闭鼠标实验，不会卸载接收器路由。若要撤销，手动回刷 R17 或恢复包中的 R16，并让接收器彻底断电再连接。

原生 DPPI 通道 2 的 RADIO.ADDRESS 到 TIMER020.CAPTURE0/CLEAR 保留。R17C 复用旧 TIMER131 初始化区域，检查分配位图、CHEN、CRCOK 发布、CC6/7 订阅、比较中断和发布、SHORTS、预分频。检查通过时尝试保留 DPPIC020 通道 3，RADIO.PUBLISH_CRCOK 连接 TIMER020.SUBSCRIBE_CAPTURE[7]，持续到该次上电结束。检查不足以证明跨核心独占或访问许可。冲突时不申请，测量不会自动改成标准版软件反馈。

在 ACK 构建处触发 CC6，并读取 GRTC。以 CC6 减 CC7 估计从 CRCOK 到软件采样的时间，再从 GRTC 相位中扣除。拒绝零捕获或超过 32 个计数的差值，读取后清 CC7。SOF 仍取自 USB 中断，GRTC 与 TIMER 读取并非原子操作。未采样期间的覆盖、跨包错配、延迟、包长变化和计数回绕仍可能影响结果。不能把 source=2 当作物理捕获质量证明。

仅替换接收器，使用标准包 W19-Control。先运行 .\W19-Control.exe rf observe，再移动并读取 rf status。仅在 source=2、fresh=1、observations 持续增长且无掉报时，再 rf off，核对空闲后考虑 rf pll 64 3。无反馈、掉报、连点或重连异常时停止硬件试验。两个版本对应的 phase_us 参考点不同，不能直接作为延迟差。

寄存器核对参考 Nordic nrfx 的 nrf54h20_radiocore.h、nrf54h20_types.h 和 nrf54h20_radiocore_peripherals.h。源码目录 https://github.com/NordicSemiconductor/nrfx/tree/master/bsp/stable/mdk/nrf54h/nrf54h20
