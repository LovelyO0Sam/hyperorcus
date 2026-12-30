# W20 / R18 双向相位实验

仅限已核对的 ORCUS H20 8K 鼠标（37B0:0042）和 CRYSTAL 8K 接收器（37B0:0036，0.0.1.9 基线）。未上机验证。错误固件可能导致无法枚举、丢配对或无法用更新器恢复。先备份设置、准备备用输入设备和回退包，确认原厂恢复途径。核对 SHA256SUMS.txt。仅在型号匹配、电源稳定时手动更新。先用 RECEIVER-ONLY 更新接收器，再直连鼠标用 MOUSE-ONLY 更新鼠标。不要同时运行多个工具。更新完成后重新上电并先检查默认移动、按键、配对和配置。

## 8 kHz 手测

默认关闭。先固定 8 kHz，关闭其他配置程序。在 PowerShell 中逐条操作，以下每一行都是独立操作。每次切档先 off，再查询 status 确认恢复。等工作线程处理后再查状态。每档分别测试静止、持续画圈、急停与重新起动。先有线，再拔掉鼠标线仅用配对接收器。

    .\W20-Control.exe usb status
    .\W20-Control.exe usb sense
    .\W20-Control.exe usb status
    .\W20-Control.exe usb off
    .\W20-Control.exe usb status

重复上述步骤，把 sense 换成 wired 测无诊断开销的逐帧控制。无线先按下列顺序，再分别将 observe 换成 sense 和 pll 64 3。

    .\W20-Control.exe rf status
    .\W20-Control.exe rf observe
    .\W20-Control.exe rf status
    .\W20-Control.exe rf off
    .\W20-Control.exe rf status

- 启动后 active、compare、timebase 应为 1，cycles 增长，fault 为 0。status 的 0/1/2/3/4 分别表示空闲、待处理、恢复、准备、锁定状态。软件状态不能证明曝光锁定。关闭后 active、request、queued、snapshot、compare、timebase 应全部归零。故障码可能保留。停帧、漂移、异常按键、失联或 fault 非零时停止测试，能通信则先 off，恢复未完成时不要切档。必要时重新上电并回退。
- observe 观察无线反馈，pll 开启校正。source 为 0 表示无来源，1 表示软件参考，2 表示 R18C 的 CRCOK 估计。结合 fresh 和 observations 的增量判断反馈是否持续。配置应答优先，频繁查询会干扰结果。记录每档开始、连续运动 5 秒后和停止后的状态。对比 phase_us 与 target_us、slot_error_us、outliers、longer/shorter 的变化。后两项是校正计数，并非 USB 交付时间。
- pll 的两个参数分别是接收器相位目标 40–96 µs 和传感器调度提前量 0–5 µs。默认 64、3 是实验起点。先固定一个参数再改变另一个。无线死区 ±2 µs，按合格样本累计以 1 µs 步进调整，近目标时延长间隔。W20 在运动上行也能请求反馈，只在可用空 ACK 中附加信息。配置占用或丢包仍可导致反馈空窗。
- sense 只在 SPI burst 地址之前与取数之后读取 P0.08。LL/LH/HL/HH 是前后低高组合的饱和计数。额外读取有开销。名义时点为 46/50 µs 门控、91/96 µs 启动 burst 地址与数据、106 µs 检查完成。沿用 07:40 的 41/40 门控及 07:42 的既有 0x19 条件，未据截图盲写新值。MOTION 可能反映数据就绪或被读取清除，不能从 LH 推断曝光时刻。验证需同步采集光电探头、MOTION、SPI 和 USB 总线，比较门控到光脉冲、读数到 IN 的分布及漏报率。
- R18 保留 ABS 路径，普通相对报告在位置合并前分支，减少 IN 提交前指令，保留原端点忙处理。使用 DSTS.SOFFN 的 14 位微帧号，在 SOF 中断更早读取 GRTC，要求相邻帧且间隔 117–133 µs。尚未确认 USB 有可路由至捕获任务的 SOF 发布端点，因此仍有中断延迟。参考 [Nordic 寄存器定义](https://github.com/NordicSemiconductor/nrfx/blob/master/bsp/stable/mdk/nrf54h/nrf54h20/nrf54h20_types.h)。
- offline.json 记录指令仿真与合成输入结果，不代表实测延迟、真实曝光或 SensorLock 等效性。R18C 为单独的可选接收器实验，先读 CRCOK.md。
