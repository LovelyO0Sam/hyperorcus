# W157 · 旧软件 SPI/SOF 相位闭环与 W134 普通输入归属兼容性

承接 W156：目标优先是用户可用的**低延迟软件采样对齐和新鲜正确报告**，不必等光学/硬件 SensorLock，但不能误把已知不等价的输入和采样标记当成低延迟证据。本次只读本地明文 ORCUS 已知正常源代码、现有测试和 W134 虚拟 ordinary input software chain；未执行旧 W74 firmware build、未接触 EGG firmware、设备、物理 MMIO、未知资源、注册权限、修改原文件、可刷固件、release 或刷机。

## 1. 旧 W74 限定成功证据仍成立；不能自动继承到 W134

W156 已独立复核旧 W74 30s 有限软件 phase lease、240000 valid timer phases / 3749 sparse callback observations / 0 device diagnostic reject / 正常退出恢复115 的真实历史记录；本次不重复统计。旧 W74 曾有正常的相位控制路径，不是光学或物理端到端保证。旧已有 offline coverage 包含 90 timer case / 9 hardware gate fixture、432 joint phase age/flag/tearing cases、12 target/lease/stop cases。原非零 rate request 的特定入口先清 lease/owner，再交还原厂速率逻辑；该已有验证值得保留，不假称所有生命周期都未考虑。

但有以下**新增明确的兼容性和证据边界**（直接阅读固定 SHA 的旧普通源文件，不构建其镜像）：

| 项目 | 已验证旧源行为 | 对可靠低延迟软件实现的限制 |
|---|---|---|
| Marker | 保存原 USB frame label，并另有软件序列一致性/年龄检查；旧 timer phase 和 callback observer 并不使用保存的原 frame label 作事件配对身份 | 同一当前 mailbox marker 可供两个合法 phase age；新 marker 的 raw label 也可能重复/跳跃。不得从 age 与 totals 宣称一帧一读。 |
| 应用下一时序 | 旧 timer phase 观测在普通 dispatch 后，原始普通 SPI 不由本次 phase 直接同步触发；采样 callback 读当时最近 SOF 信息 | 未记录每次实际 launch 和其 callback 的关联，不能用 callback 的当时最近 SOF 反推 launch 所属 label。 |
| 有效相位计数 | 旧普通相位计数在后续 late gate 以及实际 compare update 之前增加 | 0 reject 或 phase_count 不能区分 late 跳过、保持值及真正生效的下一次采样调度。 |
| Nonblocking | 旧活动 timer hook 不包含无限等待，使用原普通严格 gate 和有限判断；它有全中断屏蔽区 | 无真实最坏执行时长/中断等待数据；不能认为移植对按键尾延迟无影响。W134 普通前台/IRQ 条件也不同，不复制旧屏蔽策略。 |
| 停止/恢复 | 已覆盖正常 STOP/lease 耗尽后的可用 tick 恢复115及已知非零 rate request 归还原厂。不可用 mode 时清剩余 lease，保留 owner/debt；owner 匹配检查以当前数值为依据 | 不存在停止定时触发后独立、已经证明的 walltime 到期恢复。无以后合法 tick 或已证正常 rate supersession，不能强行宣布已还债；相等数值不是连接期/资源所有权证明。 |
| 软件状态 | 旧 W74 用了此前研究所保留的旧 radio queue2 尾部，并明确依赖 W60/W61 的普通 record 长度/取记录约束 | W134 对应普通 radio 队列路径与 stock 原始字节相同，不能继承旧 reserved-state 结论或直接复用旧地址。这里只确认旧依赖缺失，不测试越界、不改 guard、不建议新地址或资源。 |

特别是软件标记配对：此前 W130 已有原 SOF acknowledge/read 边界模型可见重复 raw label，此处只引用该既有条件证据、不重造该硬件模型。实际标签重复/跳变的发生率仍未知。旧 W74 并非声称原 raw label 为唯一序号；它本来做循环相位调节。因此配对缺口不意味着正常 W74 试验全无价值，也不一定是当时 controller 的控制算法错误。

## 2. 独立纯主机配对参考（仅评价，不是 controller）

`pair_evidence.py` 仅验证完整同一 run/epoch 的软件标记事件身份；无硬件写入或控制/恢复执行。13 个数学条件/否定/正向例：

- 原正常标记周期125的**数学**例中，标记 t=1000，旧允许的 timer 间隔121可能在 t=1000 与 t=1121 都看同一个 marker，age=0/121 都满足旧 coherent+fresh 条件，不能把两个有效相位计数当成两个独立 SOF。严格软件配对统计只计一次，第二个判“同 marker 已用”。这是模拟相位 acquisition 中的合法循环情景，不推定设备实际发生。**不可将评价门槛直接放进旧 PLL**（启动时可能合法两次参考同一 marker，需要单独建立 acquire/lock 状态及证据）。
- 新软件 sequence+2、年龄合法并不足够：raw frame label 相同/跨过一项、sequence 缺口、采样流缺失、wrong epoch、torn/flags、stale 都不能宣布逐周期配对。合法 14-bit frame wrap 和一致52-bit clock wrap 作为条件正对照。旧 W74 由 ARM 清 sequence、有限 lease 里不需要虚构长期 seq wrap；旧日志只有稀疏累计，不符合完整流门槛，不能倒造事件。
- `Callback` 以最近软件 SOF 计 age 本来可以合法，但 launch 所属 marker 可能不同。两个纯示例在 callback=1135、最新标记1125，都得到10µs：launch=1119 属前 marker，或 launch=1125 属后 marker；得到同一个 callback age，却一个跨标记一个不跨。8K软件相位不能从单个回调 age推断 actual SPI read phase。这些数字是数学例，不从 W99 等不同版本扣出的实际时间。
- 只有在同一已证 epoch、合法 acquisition ID、launch 保留自己的 marker 并在 completion/worker 沿用身份时，参考可分类为「同一 acquisition、相同 software marker」或「同一 acquisition、跨 software marker」；无 ID 即 unknown。严格相邻 raw label 与 sequence+2也**仅**是已知软件条件，不证明物理 SOF 或曝光 1:1。先进软件对齐不以光学未知为停工原因，但需要正确软件证据。

## 3. 新的真实原指令回放：W134 的 1/9/17 采集历史在下游完全不可区分

使用 W134 明文已知普通 mode4、真实原 producer、W134 8槽 motion FIFO + nibble/status 手递、原 native motion worker callback、真实普通 source heap/FIFO、原 USB ring consumer、native 软件 endpoint、driver/class/app completion 逐级执行；只有物理 acquisition payload、外部分配/释放、物理 completion 和调度场景作为既有有限虚拟 fixture。没有模拟真实外围写入，也没有改变固件。每种方向先以同样 8 份合法相同 payload 热身、全部正常消费完成。之后分别输入同一合法 motion payload 的 1、9 或17 次，暂未消费，后续运行同一普通 worker/完成链。六个场景：两种 XY 正负方向，每种三条历史。

| 传入的合法 callback payload 次数 | 原 motion FIFO 已有结果 | 软件 USB 完成的普通报告数 |
|---:|---|---:|
| 1 | 1 待取，0 purge | 1 |
| 9 | 第9份按既有满环策略 purge 8，1待取 | 1 |
| 17 | 两轮 purge，共16，1待取 | 1 |

两种方向分别报告 `00000500fdff0000` 或 `0000f9ff09000000`。对于同一方向，三条真实虚拟执行的最终 40B motion header、32B motion ring records、6B handoff token/status、16B source FIFO、640B USB report ring、稳定缓冲、已完成 descriptor address 与 payload 全部逐字节相同。已有 W134 8槽 purge 是原已知策略，不把它重复称为新 bug 或推定当前实机一定溢出；新增的是**完整下游普通软件完成链的反证**：纵使 software SOF phase 统计看似稳定、最新坐标和 USB report 内容正确相同，也不能从这组正常可观察字段得知它是哪次采集，或 earlier 8/16 样本是否被弃。这是有条件逻辑复现，不是实机丢弃频率。

因此可靠低延迟验收必须能看到实际 accepted acquisition，以及 retained / purged / delivered 的独立一致计数，必要时 per acquisition provenance；只保留“最新”不一定等价低延迟（位移、滚轮、按键可能不同语义），不建议进一步主动压小队列或额外 purge。W149/154/155 的普通 full-ring wheel、direct completion、早 release 及 source owner 问题独立存在。即便 controller 相位真的每微帧锁定，不能保证 report queue 里的输入事件被正确交付，更不能据此承诺最低点击或 motion tail latency。

## 4. 可证安全的现阶段改进与后续真实软件目标

- 完成一个**只读 host-side evidence 判定器**（`pair_evidence.py`）拒绝上述误配。它可用于以后真正有身份、同版同epoch、完整 source 软件trace 的评价；现有 W74 aggregate 和 W134 normal payload不能假补，尚不能单独用于控制。不能制造虚假 ID 或占用未证存储。
- 软件相位闭环要先明确两个独立状态：acquisition/lock marker 判据（允许合法 acquisition 过渡又不计虚假唯一观察）、ordinary transport owner。合法真实受支持路径需要完整 generation、模式/频率变更和终止/恢复债，已验证当前 W134 的普通资源归属、不额外全局屏蔽/忙等/等待未知服务。合法已确认原生非零 rate 切换仍可作为退出先清 owner 的参考，只有正确正常上下文才能恢复115；STOP 不得以无 tick 的物理停帧或 sleep 假成功。当前无完整同一 epoch 和已合法状态持久化/所有权合同，不能把旧 W74 安装为“软件候选”。
- 把优化方向限制在普通数据路径：W134 现有安全 CPU 热点优化已保留，先排除报告 ID、失败重试、轮/键边沿与 source→worker queue 停滞等 correctness 限制。未来有同一合法完整日志才比较 phase/数据新鲜度、队列 age/受理与 completion，实际低尾延迟不能由这份离线材料证明。只在当前相同普通配置/模式与负载前后做对照，不把 W74、W99、W134 不同时序拼在一起。不直接改115，不迁移旧 state 地址、不加未知 MMIO/光学或安全权限。

本次仅 host evidence 工具和原指令只读复现，未构建任何可刷/可部署 firmware。用户认可硬件不能实现时优先软件，本次未将光学证据设置为普通软件 phase 对齐的必要条件；真正限制在普通数据/模式/取消与真实合法状态契约。

## 复现

`python -B audit157.py`。固定输入 SHA，13 个纯软件配对/否定例、6个实际普通 W134 虚拟输入历史、5项 source/lifecycle 证据合同检查，既有 W74/W130 模型不重复。连续两次输出 JSON SHA 相同。明确没有实机、物理时钟、实际采集启动、实际 USB 物理传输/主机接受、修改固件、权限或新发布。
