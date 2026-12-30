# 单一普通计时来源的软件绝对截止多路调度参考

## 是否能落地

**有明确的自有源码实现方向：一个已有普通、可授权、可精确表达绝对截止的 one-shot timer，软件维护多个 lane 的名义截止，始终只给同一个 timer 装最早尚未执行的期限。** 不必为运动、维护、滚轮分别申请第二个硬件计时资源。复用上轮 SOFTWARE-SAMPLE-DEADLINE-REFERENCE 的同一普通 slot 提前机制，以及已经确定的普通 report owner，保持 W159 已知固定普通维护、滚轮顺序和节奏。

但是，原厂 W134 的已证115µs共享业务周期与普通 RTOS tick 来源不能直接等价。31.25kHz 对应32µs网格，115µs不是32的整数倍；如果仅有这个公开普通 tick API，就不能精确保留115µs原网格。不能用112/128µs或轮流量化来假装无影响。未经证明具备真正可授权的软件绝对 one-shot、足够精度、正常源所有权、执行/重新装载上界、同一 slot 提前许可，拒绝替换原定时器。原厂 W134/R38 不具备已确认的适配前提，本次不提供可刷固件，不改任何现有115us配置或设备。

## 1. 原正常 lane 约束，而非猜测

直接复用 W159 已确认 stock/W134 的普通 accepted-due 原生回放：115µs原名义间隔，维护阈值8；普通 selector=0/1/3 的已知轮轴分支分别每1/8/24基准 tick（不推定 UI 值的物理含义）。同一正常 due 的原顺序是 motion、维护（若到期）、轮轴（若到期）。原 rate/profile 入口仅有已观察到的正常调用值，不当成一般可编程 phase 控制 API。

单计时 mux 的普通固定基准：

    base[i] = origin + i * 115us
    maintenance due: i % 8 == 0
    wheel due:       i % known_wheel_divisor == 0
    optional motion advance: only a qualified future same nominal slot

在已证授权和足够精度的自有 source 中，只计算 min(下一基准 due, 可选 motion due)。一套普通基准序号固定；motion 若提前**确切接受了同一个 ordinal**，正常到期仍执行其余维护/轮轴，motion 不重复。若未明确接受、机会无效或 owner 忙，原基准 motion 入口不变。定时器从来不以 motion 的下一位置重算维护/轮轴的节拍。

还需要执行/重新装载的上界。参考在原 deadline planner 的许可上**进一步缩小**可选启动窗口：必须在下一固定基准 due 之前留下有据的可选 worker、唤醒误差、非阻塞当次 source 启动和重新 arm 所需预算；这只是更严的条件，绝不制造源许可。正常所有 lane 的最坏总耗时和实际 timer/worker latency 同样须有界，不满足即不部署。当前没有 ORCUS 真实上界。

## 2. 普通公开 timer API：一次固定版本核对

- [kernel.h：绝对 tick timeout](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/kernel.h#L1485-L1497) 与 [普通 timer start/stop](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/kernel.h#L1678-L1724) 提供自有 timer object 的正常绝对 timeout 表达和重新装载。固定 [kernel/timer.c](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/kernel/timer.c#L169-L186) 的相对 duration 修正不施加在绝对 duration 上，旧 pending timeout 被替换。[period 逻辑](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/kernel/timer.c#L51-L75) 对 K_NO_WAIT period 不作周期续装，故自有软件可以一只正常 one-shot timer 重装绝对期限，而不是三个独立 timers。
- **真实 worker now 不能假冒 timer nominal time。** 固定 [timer.c 62–74](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/kernel/timer.c#L62-L74) 表明在使用该类 64-bit timeout 的 kernel timeout handler 中 uptime 可能基于预定事件时间而非实际当前时刻。实际 timer callback 也在 [system clock ISR](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/kernel.h#L1635-L1645) 中执行。因此本设计 ISR 只作有界、不阻塞的 worker wake hint；worker 重新读取已经验证能代表实际时间的同一单调时钟，再按绝对截止决定，不将 ISR 中的 nominal timestamp 当成采样/报告/CPU 延迟。
- 原正常一只 timer 的 callback 仅携带 timer object，不含本设计 arm 序号；迟到旧 expiry/rearm 早期通知都不能冒充新 compare 的事件身份。不能靠 stop 或 start 返回猜旧工作完成。serial 仅留作软件日志，所有 wake 都只是提示，worker 只处理当前实际已到期的绝对 ordinal，且每份正常 slot 只记账一次。当 due 尚未到时重装同一绝对最早期限，不推迟到 now+115。实际实现须合并重复 wake，保留 bounded handler/重装上界。
- 固定源码 SHA 和具体范围在 PUBLIC-TIMER-API.json，不代表 ORCUS 当前原厂存在/可调用这组独立应用 API。

自有源码中的适配伪代码（不是原厂寄存器/固件移植）：

    normal_source_timer_expiry(own_timer):
        bounded_nonblocking_wake_of_existing_owner_worker()
        # 不能在此假造 sample、发送普通 report 或用 nominal ISR 时间估延迟

    owning_worker_event():
        now = actual_verified_monotonic_worker_time()
        # 首先按原顺序服务当前已到期的普通 lanes；
        # optional advance 须真实独立 source/报告机会许可并再次校验
        mux.service_due_ordinals_once(now)
        absolute_next = mux.min_pending_due()
        if absolute_next <= now:
            process_current_due_once_in_owner()
        else:
            k_timer_start(owned_timer, K_TIMEOUT_ABS_TICKS(convert_exactly(absolute_next)), K_NO_WAIT)

实际合法 timer 的粒度必须精确表示原 cadence，超时和处理程序最坏界必须证实；不控制系统 tick 配置，也不靠忙等或未知硬件时间源。如果只有32us tick，则上述 exact conversion 的先决条件不成立，当前参考完全拒绝启用 mux（不 arm 任何新 timer）。one-shot 用公开 API 不等于有真实115us定时精度、硬件曝光锁或更快报告。

## 3. 小组确定性普通对照

9/9 软件合同组通过。结果只用确定性虚拟时间，所有 operation 均普通 source fixture，不是 ORCUS 物理输出或 USB 延迟。

| 对照 | 结果 |
|---|---|
| 无可选相位，selector 0/1/3 各24基准事件 | 与 W159 已存原生普通 lane ordinal 逐项相同。共享截止顺序为 motion→maintenance→wheel，无遗漏，不重新做原厂逆向。 |
| 第8槽 motion 在 fixture900提前正常启动 | 同一个普通第8槽在920不重复启动；维护/轮轴仍920，下一基准1035不变；真实数据事件 fixture940立即交 handoff，不等相位。 |
| 可选 worker 上界约束 | fixture maintenance due920、保守 guard12；最晚 optional start908，不靠拖延维护获得指标。预算是合同输入，而非 ORCUS 实测。 |
| 机会缺失/变化、owner忙、明确拒绝、迟到 alarm共5对照 | 普通920三lane照常；旧/重复 timer wake 不再次执行已消费 ordinal |
| 原正常 motion busy | 仍按原入口让 source 判断；原维护及 wheel 照常，不以 motion 接受结果支配其余 lane |
| 粗32us tick或未证授权来源 | 完全不启用、不 arm，原外部 source 保持 |
| 工作延迟跨多周期 | 记录每lane错过的名义机会，参考只执行实际最新 due 每lane一次，停止 optional sync，下一固定网格保持；不能补做历史物理扫描或宣称没有丢失 |
| 模式变化 | 仅取消未提交 optional；旧 callback 不能授权新 slot；同一经过确认的普通基准网格不动 |
| 真实 worker event 已在 optional target | 同一 worker 当前执行一次，不设置伪造过去闹钟；之后重新 arm 下一个固定期限，旧 callback 无害 |

**特别区分同到期全部执行 vs 过载丢失。** 当一个 timer wake 使三 lane 同时到期，模型保证全部按原顺序服务。若实际系统 job 延迟到跨过多个周期，无法追溯真实运动或滚轮采样。因此参考明确记录 missed lane opportunities，禁用可选提前，不假造多次历史回放。这里约束是自有源码参考的保守 late policy，而非原 ORCUS 定时器真实错过事件语义；实际应用必须证明最坏调度和执行上界、防止过载，并验证原普通 late/恢复处理后才可替代。

## 4. 部署边界及下一步

当前仅以已确认的 W134 原115µs cadence 为准，未推定任何新周期。软件 sample ID、真实 deadline、独立同 slot source permit 均仍缺。单 timer 参考消除了“必须抢第二个未知 timer”的设计假设，但不是证明原厂的 rate entry 可安全重装。需要完整自有普通 source/合法定时文档与同一 worker 的实际 clock/latency bounds 后才能按这个方案接入；无法支持真实115网格时保留原路径，不制造固件版本。没有物理延迟测量、曝光检测、真实硬件/无线或实机数据。

复现：python -B verify_single_timer.py。独立文件，固定已完成软件 deadline 源码及既有普通 W159 等证据 SHA，无设备访问、原文件更改、固件输出、刷机或保护相关操作。

