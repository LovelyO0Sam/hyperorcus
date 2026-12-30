# 普通软件采样 deadline 调度参考：advance-only，独立源预约与回退

## 结论

这次不是重复普通 report owner 的“ready 后立即提交”，而是实现一个可运行的**普通采样启动时机决策**：以已知的下一合法报告服务截止为目标，在这一普通采样本来的时刻会错过截止时，从截止向前减去经验证的上界，选择最靠后的合法提前采样时机。只允许提前原本就要进行的同一份普通逻辑采样一次，不添加额外 SPI 读取，不推迟本来应当发生的采样，不改维护/滚轮 timer。任何不能证明的计划走原有正常采样路径。

这是一份自己掌握完整源码、拥有真实普通独立启动/预约接口的应用参考。**当前 ORCUS W134 没有已证可以这样使用的独立普通提前预约接口、精确同一 sample→report身份、可靠的下一合法服务截止。** 不能把这份参考直接变成安全可刷固件，也不能将软件调度说成 SensorLock 或真实曝光同步。本次不生成固件、不访问设备、不改变原厂行为。

## 1. 具体 deadline 决策

需要三个不同来源、同一单调时钟且可核对连接 epoch / 模式 generation 的普通事实：

1. Slot：独立普通源下一份真实逻辑采样的 ordinal 及原名义 due。原始源负责时间表、计数、最小安全采样间距；不是观察一个 motion-valid 位或者猜测 SPI timer。
2. Opportunity：同 epoch/generation 的下一真实、已限定的普通 report 服务截止，包含其 serial、观察时刻、有效期、deadline 不确定度。普通 SOF 软件标记本身不足以建立此输入；现有公开 USB adapter 的本地可尝试状态也不是 USB IN 的已知时刻。
3. StartPermit：真实普通 source 明确授权**同一个下一名义 slot 提前启动一次**，包含有效区间、明确的可启动最早时刻、闲置/独占所有权及可以确定接受或拒绝的原子语义。禁止用未知传感器寄存器、缺省 descriptor 或伪造有效位代替该许可。

时机计算：

    cutoff_low = deadline - deadline_uncertainty
    budget = proven_worst_path + dispatch_jitter_bound + clock_uncertainty + safety_margin
    latest = min(cutoff_low - budget,
                 opportunity_valid_until - one_clock_unit,
                 start_permit_expires - one_clock_unit,
                 nominal_due - one_clock_unit)
    target = floor_to_supported_alarm_grid(latest)

proven_worst_path 必须覆盖该 deadline 实际需要的采样、普通 decoded 数据出现、源数据合法处理、报告准备/普通 owner 接纳上界，不能用平均值或政策估计代替。若原 nominal_due + budget 已满足 cutoff_low，保留正常名义采样，不单纯追相位改变。若 target 不在源许可、未来机会和时间粒度之内，走正常 cadence；当一个真实普通可启动事件恰好在当前且时间仍合法时可 now 直接尝试，不必把当前事件人为等待到不可能的闹钟。对于实际已接受提前采样，后续名义 slot 由源预约原子记账为同一采样，只消耗一次，原后继周期网格不变。

这是已给定约束中的最晚合法 advance-only 候选，并不是任意延后采样或额外读取所能达到的全局最优。若源不能保证提前同一 ordinal 的安全最小间距、数据不重复、成功/失败的原子所有权，就不能启用。

### 回退与恢复

- 可选 alarm 与现有正常采样、维护、滚轮调度独立；等待可选 target 不阻挡普通 due、按键、滚轮或已经真实 ready 的样本。
- 过期/缺失/重复/变化的机会、许可不匹配、owner 忙、source 不安全、明确拒绝、错过 latest：取消未提交的可选计划，原正常 due 继续。旧 alarm 即使晚执行，也必须以同一个 plan identity 和新鲜条件复检。
- 已有同一 ordinal 实际 sample-ready 在可选 alarm 前出现，立即交原 ordinary handoff，取消该计划；没有等待到 target、没有第二次采样。
- 提前启动一旦被原 source 确定接受，不因相位后来失效而丢弃、重读或回滚真实输入；真实数据 ready 时立即交原 owner。若 owner 拒绝，原 source 保留同一输入，后续由原合法输入契约重交。物理完成晚于 deadline 仍不得丢弃。
- 模式变化取消尚未提交的可选工作；实际已经开始的源及未接纳数据必须先明确耗尽及同步普通生命周期。接受结果不明确说明源违反必需合约，不能盲目回退再启动一份重复采样；停止可选路径，交原源恢复和归属裁决。该边界不是正常相位等待。
- 不新增有线/无线第二 sender。现有 ORDINARY-INPUT-SERVICE-REFERENCE / PUBLIC-USB-INPUT-ADAPTER-REFERENCE 保持唯一普通报告 owner；实际 source-ready 调用原 handoff，deadline planner 不接管输入 FIFO、报告缓冲或 USB 终态。

## 2. 公开软件 API 适配与31.25kHz精度限制

仅一次性核对固定官方 sdk-zephyr 1612683d4010b571be79f21d86edf683aac37679 的公开普通时钟/工作 API：

- [k_uptime_ticks](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/kernel.h#L1859-L1868) 提供 system ticks 的同一 uptime 时间域。若实际32µs粒度，只采用真实精度和误差预算；不把 ticks 显示成微秒就当高分辨率。
- [K_TIMEOUT_ABS_TICKS](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/kernel.h#L1485-L1497) 可在源自有普通 work 中表达绝对 tick 截止；[k_work_schedule_for_queue](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/kernel.h#L3826-L3840) 或自有同类 work 的正常重排接口只用于这个可选计划；必须处理返回值，不假设工作准点运行。
- [k_work_cancel_delayable](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/kernel.h#L3939-L3959) 可能在工作仍运行时返回。因此取消不是一个实际采样 stop fence；回调身份复检、source 原子许可、真实结果必须存在。不要在普通 USB stack 回调里阻塞或忙等。实际独立 work/采样启动 API 必须由自有源码应用明确实现，不能复用原115us共享业务定时器作为一个可任意移动的独立采样闹钟。
- [普通睡眠精度说明](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/kernel.h#L584-L593) 也表明微秒睡眠不能脱离 kernel tick 与实际调度条件。

31.25kHz 意味着一个 tick = 32us。W159 既有原厂普通115us cadence/维护相关证据并不等同普通软件拥有可独立定时的接口；也不能把 nominal 125us 服务周期四舍五入到任意更精细的相位。必须将实际 clock 量化和唤醒/执行不确定度纳入上界，向下选择不迟于 latest 的 alarm。如果真实唯一可用时钟的分辨率就是32us，其测量误差也应计入，窗口可能完全被吃掉。普通 fixed 115us 的维护/滚轮行为不动。官方两个固定源码 blob SHA 及范围见 PUBLIC-CLOCK-API.json。

## 3. 有限确定性合同回归，非实测性能

9/9 组通过，其中包含7个正常取消反例。仅对已给定及模型化的合法独立源/机会合同测试；所有时刻是确定性虚拟时钟，不是物理 ORCUS 延迟。

| 测试 | 模型结果 |
|---|---|
| nominal115，fixture deadline125，预算20+2+3=25，32us alarm grid | latest100，提前可选 target96；同一 ordinal 在96被接纳，已给定真实普通数据事件 fixture112立即交原 handoff；名义115只记账一次、下一230仍正常 source cadence。没有实际延迟或物理帧数据。 |
| nominal 本来满足截止 | 完全保留名义源事件，不延后追相位 |
| 缺失/陈旧/新机会，owner忙、许可变化、明确拒绝、迟到 alarm | 七个正常对照，未成功 advance 时原名义115均照常；没有人为等待或弃样 |
| 量化和时间误差 | [49,60] 无合法32us未来 alarm 时不伪造精度；若真实 source-ready 许可事件已经在49，则可立即尝试。细 clock fixture 和32us额外时钟不确定均分别控制 |
| 已确定提前后数据很晚、owner首次拒绝 | sample-ready 立即交，原 source 保留相同 payload 后再交；不因过期 marker 丢弃/重读 |
| 模式切换或缺少独立 advance 接口 | 未提交的可选任务取消；新 epoch 原普通事件继续 |
| 重复机会与过早/旧名义事件 | 不生成第二任选启动，按原来源的明确 ordinal 与原 cadence 处理 |
| source 未能返回明确接受/拒绝 | 按源所有权未知停止该可选方向；不盲目再次采样 |
| 原样本已实际 ready 早于可选 alarm | 立即 handoff，取消同 ordinal 的计划，重复/新机会也不能再次计划同一已获得数据 |

没有可用且已证同一版本同一连接 epoch 内真实采样→报告身份/时间戳/服务截止的完整数据（DOT-SAMPLE-REPORT-ATTRIBUTION 证明现有 W134 的状态 token 不是序号），所以诚实地不计算 ORCUS 实际 deadline 命中率、平均或尾延迟。最重要新增接口缺口：1. 原 source 一次性同 slot 独立提前预约的真实正常 API 和确认边界；2. 一致时域中可用的真实下一服务机会、实际最坏 path latency 与调度误差。原软件 SOF marker、状态 token、普通 lifecycle-ready 和 USB completion 无 status 回调均不能补这些缺口。

## 4. 复现

    python -B verify_deadline.py

固定八份既有普通研究/owner 证据 SHA；只运行本目录普通纯软件脚本。没有设备操作、固件生成或刷机，不轮询上游，不修改任何已有代码或保护。软件相位 fallback 的可运行参考已完成，仍不是可刷入的真实 ORCUS 实现，不能保证实测延迟。
