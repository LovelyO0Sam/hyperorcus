# SensorLock：Viper 原厂训练路径已解析，ORCUS 的可证边界
2026-12-25。本轮纯本地静态分析、原厂指令离线执行与公开原始材料核对；没有设备访问、采样、未知寄存器写入、固件刷写、逆向受限/加密固件。此前 W3 是独立正常 USB 报告优化，不包含以下训练机制。

## 新发现：Viper 的 40 轮不是 GPIO 脉冲，而是反复发起 SPI burst
前期 FRAMESYNC_RESEARCH.md 把 0x0401EF41 记为落在 Suit2 Flash 地址范围外的未知目标。本轮找到真实启动复制映射，澄清该边界：
- 原厂 v1.04.01_r1 安装文件内公开 ZIP/.NET 资源含 Suit1 940 个块和 Suit2 920 个块。只读解析 ByteArray 资源，不启动 updater；Suit2 942080 B，SHA256 `069b584a7e4d49fbc27cc44cf2704b933694f71c1b8f01006e53baa1ba7a3472`。
- Reset `0x0801C254..0x0801C25A` 加载源 0x08020B78、RAM 目的 0x04018000、终点 0x040434A0；`0x0801C318` 是实际逐字复制循环。因此 Flash veneer `0x080CE2F8` 的函数指针 0x0401EF41 确实指到原镜像 `0x08027AB8` 的代码副本。
- Viper Mode A `0x08079FE2..0x0807A052` 进入 bank 0x18 后依原厂顺序准备训练模式；`0x0807A000..0x0807A008` 调用 `0x08079DA0`，实际构造 SPI 描述符：地址 0x16 写入 TX buffer 0x04004850，TX=1B，RX buffer 0x04004840，RX=8B（原传参6在函数内加2）。配置由 `0x080CECA0 -> 0x0401EF58 -> 0x0401EFF8` 进入原厂控制器描述符；没有在 MCU 端用 GPIO 模拟帧信号。
- 原训练循环 `0x0807A00C..0x0807A024`：40 轮，每轮等待 `0x08051D80(125)` 为真。这个函数读取原厂定时器 `0x42150200+0x18`，比较与上次时刻的差值，达到阈值后更新基准。125 是指令层可证的 native timer ticks，本轮未证明硬件计时单位恰为微秒。
- 真实执行链 `0x080C577E -> 0x080CE2F8 -> 0x0401EF40 -> 0x040222EC`：从原厂 RAM 描述符加载两条缓冲指针并写入同一原 SPI 外设的 +0/+4，若启动参数为1则写 +0x28=1。三个原厂控制器指针均可由代码表核对。训练前有一次 descriptor 设置；随后才有40次真正 start 写。未观察 MCU GPIO 产生训练脉冲。
- 最后原厂仍按其 Mode A 结束写法退出训练模式。没有任何跨芯片寄存器语义推断或移植。

复现：`D:\SuperLamzu\.venv\Scripts\python.exe -B phase_viper_spi_training_readonly.py`，3个原厂控制器索引×每轮1/2/3次模拟定时器查询共9组，真实原厂指令均得到一个 TX=1/RX=8 描述符、40次 start、原顺序全部一致。用独立的显式离线 RAM/MMIO 模型保留原地址检查执行，SPI 写和定时器观察是桩；既没有硬件权限验证也没有真实的 SPI 波形、曝光或传感器内部PLL测量。

**意义**：支持 XBAB 关于 Razer 硬件依据 SPI 读时机进行帧相位同步的解释，纠正前期“40个GPIO脉冲/未知veneer”的推测。Viper 的 Mode A 学习输入是周期性 SPI 传输；若传感器本身没有该模式，重复读相同地址并不能创造曝光锁相。此为 Viper 50K Gen3 证据，不能当作 ORCUS 0x6E 芯片证据。

## 公开原始证据交叉验证
- [Razer 官方发布](https://www.razer.com/newsroom/product-news/viper-v4-pro-gigantus-v2-pro)：Frame Sync 是 Focus Pro 50K Gen-3 的新能力，扫描和报告周期对齐。未公布寄存器文档或其它传感器兼容性。
- [XBAB SensorLock 原始说明](https://xbabtech.com/blog/sensorlock/) 明确其 PAW3950/3955 软件方法不同于 Viper 的额外硬件；具体实现细节仍未公开，早期某些表面/模式切换会完全停跟踪。其所谓37/80µs是其自身的相应时序结果，不是 ORCUS 实测值。
- [XBAB 控制器](https://ctrl.xbabtech.com/) 更新记录 v2.01 修正罕见跟踪异常，v2.02 又调整时序裕量。即使有有效执行器，失锁、睡醒、模式切换和安全 deadline 仍需要单独验证。
- [Endgame Gear 官方 Motion Sync 说明](https://help.endgamegear.com/hc/en-us/articles/19613949164317-Motion-Sync) 将其定义为减少报告波动的数据处理，约多一个报告周期；[OP1 8k v2](https://endgamegear.com/products/op1-8k-v2-wired-gaming-mouse?variant=46495333941468) 是固定约20500 fps的 PAW3950，[EL1](https://endgamegear.com/products/el1-wired-gaming-mouse) 是 PAW3955，公开规格没有宣称这两台产品具备实际曝光相位锁定。两份本地 EGG updater 只做官方 PE 工件格式检查，未运行、未解密或绕过验证。
- PixArt [US11907440B2](https://patents.google.com/patent/US11907440B2/en) 是内部根据 MCU 轮询频率升降传感器 FPS 的方案，允许略高于轮询的帧率，并非确认曝光与报告边界一一相位对齐。专利没有给 ORCUS 型号映射/寄存器，也不能据此给 ORCUS 写未知配置。
- PixArt [US20260329791A1](https://patents.google.com/patent/US20260329791A1/en) 的公开背景和权利要求描述普通 MOTION 用于提示运动位移，某些实现还在 SPI 不活动时复用 MOTION/MISO 传输省电信息。这是2026年公开专利的新线索，不证明 ORCUS 实现了该复用；反而明确仅根据有运动时变化的 P0.08 不能视为稳定的逐曝光帧参考。
- PixArt [US11385069B2](https://patents.google.com/patent/US11385069B2/en) 关于运动量随轮询时间比例分配，与调曝光时钟不是同一机制。专利公开仅指机制可能性，不证明商用芯片功能或可写地址。

## ORCUS 真实支持条件
此前同族原厂 ORCUS/Thorn V2/Maya 0x6E 分支实际启动/运行脚本以相同 SPI 运动 burst 发布位移。三者启动 bank18 47次写一致，但没有 Viper 模式A训练动作；18:40 不写，18:41=02、18:46=82 不同。旧 E1/E2 P0.08 是运动关联输入而非已验证曝光 marker；reg15/B7/BF 是原驱动有效性检查状态，不是帧计数。即便有零移动输出、其值也可能来自任意曝光相位，所以仅凭USB/SPI位移和计时无法观测任意静止/加速/表面切换状态的真实相位。未找到同寄存器语义或同硬件能力证据。

真正可执行的下一缺口是 **精确 PAW NEXT I (ORCUS 0x6E) 型号/修订的公开或厂家授权文档**：
1. 明确其内部是否有由 SPI 周期输入的硬件帧相位学习模式，以及正式初始化/更新/退出规范；或独立给出真实每曝光帧的 marker/计数器、读取延时和 clear-on-read 语义。
2. 明确受支持的曝光起始时刻/周期相位调节执行器、范围、读写时限、surface mode 切换/停帧的安全条件和恢复命令。仅可控制 nominal FPS 不满足此条件。
3. 若两项依赖引脚，需该板的真实连接和资源归属。无线全链则还需接收器 RF/USB 的同参考相位映射或可靠 ACK ownership，不能直接启动原厂未证可运行的 SOF TIMER/0xAA。

有上述明确资料，才可从现有 W2/W3 有线 SPI deadline 路径和 R2 无线路径设计独立默认关闭的实际锁相实现，并证明一帧对应一个报告、边界/失锁恢复等。用户本轮不希望采样，我们没有启动任何实测或要求操作；当前只能交付 W3/R2 低开销输出调度，仍不支持真实 SensorLock。

