# ORCUS β10 后续：纯软件无线相位回路及 GPIO 观测研究（未发布）

本记录补充 [PHASE_NEXT.md](PHASE_NEXT.md)，并纠正 [SOFTWARE_SYNC_RESEARCH.md](SOFTWARE_SYNC_RESEARCH.md) 的一个 SPI veneer 识别错误。对象是哈希核对后的本地原厂 0.0.1.9 与现有 β10 CPURAD 镜像。原厂固件、现有 β10、安装程序、GUI、默认设置、设备配置均未改变；没有 HID I/O、实机刷写或实际延迟测量。

## 1. 是否找到了传感器帧反馈？

- 原厂单寄存器 SPI 读取：0x0E06DB2C；真正的远跳 veneer 为 0x0E08F210（literal 0x0E06DB2D），调用位置 0x0E08DC0A（寄存器 0x40）。共 26 个直接调用加 1 个 veneer 调用，27 个静态寄存器号，无 0x53。原误归类的 0x0E08F2D8 实为跳到 0x0E06C15C（literal 0x0E06C15D），其行为是读 MCU RAM 0x2300E1BA+3 的一个字节。0x0E08A7FC / 0x0E08A97A 两处因此不是动态索引 SPI 读点。静态扫描不排除间接调用或其他寄存器接口。
- 六字节解码/运动状态只说明 SPI 读完、数据被处理；即使每次有新位移也不能证明它来自恰好一幅曝光。原厂输入配置表 0x23007714 可解码 11 项（P2.02/P2.08/P2.03/P2.01/P2.07/P2.05/P1.09/P1.06/P1.11/P1.05/P1.01）；这是已配置输入列表，不是完整板级管脚表。
- 本地 Hyperdrako KO-ONE 的证据是 P0.09 的 MOTION 和 TIMER021/DPPI020 capture（[源码](https://gitlab.jaceee.dev/open/hyperdrako)，本地 e7f2014）。其管脚未在上述 ORCUS 表中出现；不能照搬 KO-ONE 脚位、通道 10 或 page 1 register 0x53。ORCUS 两端镜像没有 TIMER021 基址直接常量，鼠标 IRQ41 为默认处理入口；这不证明资源已分配、可访问或不会与其他核冲突。
- Viper 的本地 FRAMESYNC_RESEARCH.md 有 8K Mode A 调用与 18:40/41/43 的 40 轮训练证据，但不是 ORCUS 的传感器、寄存器语义或安全窗口证据。EL1/XBAB 的本地固件升级包为加密封装，公开配置接口不能替代真实帧相位执行与反馈证据。

结论：此前两个动态 SPI 读取线索已经排除；ORCUS 的逐曝光帧状态/时间输入和曝光相位执行器仍未证实。仅能重新研究原厂已有、无需未知传感器寄存器写入的无线时隙执行器与可读 GPIO 状态。

## 2. 新找到真正的原厂 RF 相位执行通道

| 路径 | 静态地址与仿真行为 |
|---|---|
| 接收器 ACK 构造 | RAM 0x23002870 / flash 0x0E0C4B8C；pending 0x2300456B 非零时构造 length=3 的常规帧头 + 0xAA + 0x2300456A 的无符号字节；否则走常规 0xA8 或队列载荷 |
| 鼠标 0xAA | RAM 0x23003840 / flash 0x0E08C158；校验预期 1-bit 序号 0x23007BF2，修改 TIMER020（0x53028000）CC3 为 P+byte，同步重算其它比较值（如 CC2=P+byte−17、CC1=P+byte−16）。现有 8K 模式 P=125 |
| 恢复 | RAM 0x230040E2 / flash 0x0E08C9FA，通过 0x0E08D354 ISR 的 EVENTS_COMPARE3 路径执行；mode1 恢复 CC3=125 |
| 接收器序号翻转 | RAM 0x23003144 / flash 0x0E0C5460；检查 peer bit、更新 0x23004446，调用普通环形队列出队 0x0E0C5BBC 后构造 ACK |

phase_stock_probe.py 对每个镜像执行真实 Thumb：全部 256 个无符号值 × 两种序号（512 组）通过 apply/恢复，另 512 组同序号重复被忽略。这个测试证明指令含义，不证明所有 byte 都安全；鼠端并没有可信限幅，禁止把 255 当实机安全值。

**关键风险：** ACK 构造不会清 pending；普通队列出队也不清它。两种镜像都实际复现了：先发送 AA05，普通数据项未发送；peer 序号翻转时发出第二个 AA05，却删除了那条普通数据项。鼠端同序号重传能去重，但不同序号会再次执行。即原厂执行器存在，但目前没有证实从 USB SOF 到其生产者/START/所有权闭环，不能直接 set pending、强启 TIMER131 或强发 0xAA。

候选所有权协议：队列已有数据不启动新校正；绑定 RX link epoch 与 outstanding 序号；重传保留同序号；只有已确认的 peer 序号翻转才能清 pending，且该次不得出队未发送的普通载荷；若确认超时、模式变化、断链或关联失效立即撤销控制资格，不产生新的伸长，必须在新 epoch 重新获得有效观测。不要把 ACK 构造成功当作鼠标已应用。候选还需要运行态容量/独占队列及丢包确认；目前没有插入固件。

## 3. 已完成的离线闭环与边界

phase_servo.py 是默认不使能的离线控制模型。输入必须是具备同参考时钟和已知关联的 8K 时隙观测，并提供外部证实目标相位。中值漂移估计拒绝异常、缺测、重复、未经证实/关联的观测；正向 1–4 µs 合成伸长（安全上限候选，不是实机批准值），修正最小间隔 32 个时隙，确认最长 12 个时隙，确认不明或执行器失效冻结当前 epoch，重连需重新验证。不能用近一整周期补偿负向需求；在持续迟到时明确输出 uncontrollable，不隐藏漏报。最小余量规划基于足量关联样本的处理 P99.9 和轮询下界加 margin；没有样本时不生成推荐提前量，更不引用 XBAB 的数字作为 ORCUS 设置。

phase_rf_closedloop.py 在内存中执行当前哈希核对的 β10 接收器与鼠端真实 Thumb 路径，**在 Python 层模拟未安装的 owner 修正、时钟、连线、确认和相位测量**。重传/序号/实际比较寄存器变化由原指令执行，正常排队与校正 ACK 不再互删，合成 ACK 丢失后的同序号重传实际只应用一次。

合成情形：每组 4000 个 8K 时隙，−200 ppm 相对漂移、±0.4 µs 噪声、异常值、每 19 时隙无有效观测、每 37 时隙 ACK 传输丢失。三组随机种子：

| 指标 | 组 1 | 组 2 | 组 3 |
|---|---:|---:|---:|
| 相位绝对误差 P99 (µs) | 1.650 | 1.675 | 1.650 |
| 平均绝对误差 (µs) | 1.049 | 1.032 | 1.034 |
| 实际仿真执行 / 合成确认次数 | 101/101 | 101/101 | 101/101 |

这证明可复用原厂正向 RF 相位执行器与相应的安全候选逻辑，**不是实机 RF/USB 时隙误差、不是实际运动延迟、不是曝光锁相**。负向/滞后情况没有被包装成成功；未验证 SOF 实际捕获、RF 包与 USB report 的对应关系、共同参考时钟、真正的 ACK owner 插入空间或时间上限。仍需在接收器本地取得同一时基的 SOF/RF 事件身份（既往确认 GRTC 可读），区分 ARM 读时钟时间与真实硬件事件时间；不得重用跨设备 GRTC 值为同一时钟。

## 4. 原厂无须刷写的 GPIO 只读观测入口

stock 与 β10 都存在 group 1 GET 0x9D、payload selector=1：0x0E070C70 dispatch → 0x0E070CBE TBH → 0x0E0718CC → 0x0E06ED88 → 0x0E06EB4C。真实指令仿真分别通过 4 组输入/输出核对。观察到 P0/P1/P2/P9 的 8 次 GPIO MMIO 读取，无 MMIO 写入；原厂时间/两个不相关的状态 getter 在缺少启动环境的仿真中以固定值替代。此证据说明正常入口读取 GPIO，不是板级安全性、实际 HID 兼容性或对低延迟无影响的承诺。

返回 payload 47 bytes：
- byte 0=1 版本，byte 1=0 live 模式；
- 2..5 BE32 opaque time tag，不假定其时钟单位；
- 6..21：P0/P1/P2/P9 RETAIN BE32；22..37：同四端口 GPIO IN BE32（本地受控 Nordic 头文件中 GPIO RETAIN offset 0x40；IN offset 0x0C）；
- 38..45 为未解释的其他诊断，46 为 snapshot generation。

phase_gpio.py 只处理既有 CSV（run_id,condition,payload_hex；condition=idle/moving），不打开设备。对每个 run 的 time tag 去重并检查 32-bit 回卷；每种运动状态至少两个独立 run、每个至少 8 个不同 snapshot。只输出闲置高电平比例≥.95 且运动中下降≥.20 的 active-low 相关候选，不认定 MOTION，更不证明逐帧/曝光时钟。主机特征报告的串行、低速采样无法在这里测出 8–20 kfps。任何实际设备读取另需用户允许；最小初筛可用当前有线模式、同一 DPI 和回报率，分别固定闲置、移动而不按键的片段，存原始 payload 后离线分析。没有发送这样的请求。

## 5. 可重复离线验证、现存障碍

在 OrcusConfig 项目目录运行：
- python -B -m unittest discover -v -p "test_phase*.py"：27 项通过；
- D:\SuperLamzu\.venv\Scripts\python.exe -B phase_stock_probe.py：核对原厂/β10 镜像哈希并执行真实指令探针；
- D:\SuperLamzu\.venv\Scripts\python.exe -B phase_rf_closedloop.py：只读镜像与内存试验，无 HEX 或 HID 输出；
- 前轮 phase_guard.py、phase_grtc_probe.py 保留，未成为默认补丁。

下一步不是增加盲目寄存器写入或伪造 SensorLock。纯软件的静态 SPI 线索已收敛；首先应验证原厂 GPIO 诊断是否能给出可重复 MOTION 候选（不需拆机、不刷写，只在用户允许后短时读取），但无逻辑分析仪也无新的固件观测时依然无法证实候选每曝光帧触发。无线端需先验证本地 SOF/RF 事件捕获和 ACK 所有权，足够且独占的安全代码空间、模式生命周期、回退、现有传输行为；才可能考虑默认关闭的运行时闭环。真正的传感器锁相必须额外确认帧观测和曝光执行器。任何比较 XBAb 手感、最小延迟、功耗、掉包、睡眠恢复或实机稳定性结论仍未验证。
