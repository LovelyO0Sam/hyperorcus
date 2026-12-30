# W159 软件 deadline 方向：先隔离共享定时节奏，再考虑减少整报告周期等待

范围：用户优先软件低延迟，不等真正曝光锁。本轮仅固定已有原厂/W134 普通路径、W74 历史源码和 W149 已有验证。无设备访问、无 physical MMIO、无固件修改/生成、无权限或保护操作。两份纯软件工具是证据审计和假设模型，不是新固件。

## 1. 新的原厂约束：原普通 rate 入口和旧 W74 PLL 都不是独立 SPI 调度

- 原厂与 W134 的 rate、profile apply、timer IRQ、maintenance 和 class SOF 5 段同字节。查 known direct branch callsites（含已有普通 RAM copy 段）：rate 入口只有 4 个直接调用，全来自 profile apply，参数分别为 1000/500/250/125。不是能够证明任意周期/相位调整受支持的独立 API。直接调用扫描不能排除所有动态/间接路径。普通 class SOF 回调为空。
- 原厂 125 特判输出 compare=115、maintenance threshold=8，另外的普通 rate 参数输出请求值和整数 `1000/request` 的阈值。它还执行原常规 timer 操作；绝不是一个只更新 SPI 相位的函数。纯计算：若把 124/126 这样未经原厂 profile 支持的值当连续控制量，124 对应 threshold=8、126 对应 7，125 本身反而回到115。这里**没有执行非标准 rate 参数，也不建议直接调用**。
- 原 Timer IRQ 的顺序是运动 selector（Mode4 稳态调用普通异步采样路径），然后普通维护计数和 wheel scan。维护路径还确实走自身普通累积/计算路径，不能当作空操作。W74 的旧 phase tap 位于运动 selector 后、维护与滚轮分支前；旧设计只调同一个 timer，原共享维护计数不变。它可能也改变维护/滚轮节奏，不能将旧 phase 观察等同于仅 SPI 对齐。

使用原 W149 已有的 accepted IRQ **虚拟软件事件** fixture，保留原 timer IRQ 指令，普通运动/维护/滚轮调用只计数，逐 tick 比对原厂与 W134：2 维护阈值 × 3 分支测试输入 × 24 个虚拟事件 × 2 镜像，共288个事件，全部实际原指令分派顺序相同。下表的 profile 分支字段是离线 fixture，未推断用户正在使用哪一种，也不是更改建议。

| Virtual threshold | 普通 motion | maintenance | wheel（分支0） | wheel（分支1） | wheel（分支3） |
|---:|---:|---|---|---|---|
|8|24次|8,16,24|每事件|8,16,24|24|
|7|24次|7,14,21|每事件|7,14,21|21|

若仅按理想常数间隔计算，原 115×8=920µs；旧 W74 compare 121–129 对应同一 threshold=8 的 968–1032µs，即共享维护名义间隔相对原 +5.22% 至 +12.17%。轮询分支0同样从115变为121–129，其余轮询分支随维护事件。实际周期、任务完成、用户滚轮或停止响应变化未测，不能断言其必然造成错误，但**这是必须单独保真的普通功能节奏**。即使之前 W74 30s 软件相位日志漂亮，也不能证明不改变其他路径或证明端到端收益。

## 2. 为什么优先考虑软件 deadline（数学上潜在整周期收益，非测量）

不从不同版本日志拼接任何时钟。仅设定一条理想化软件服务机会轴 125µs、名义 free-running motion launch 115µs、给定 launch→普通报告准备完成时间上界 L 与 guard G。在每个服务机会，计算截至 `deadline-G` 数学上已经准备好的最新一次 launch 的年龄。**这只是新鲜度潜力，不是选择/丢弃普通 FIFO 中任何报告，也不是设备实测。**作为对照，假想存在已证独立控制能力时，一份按时启动的采集于 `deadline-L-G` 启动，每125µs一次。其他工作不变且无积压是数学假设，非当前 W134 性能承诺。

| L/G 假设 µs | 原115数学可用新鲜度 min/mean/max µs | 理想有独立控制的125 min/mean/max µs |
|---:|---:|---:|
|10/5|15/70/125|15/15/15|
|20/5|25/80/135|25/25/25|
|40/5|45/100/155|45/45/45|
|60/10|70/125/180|70/70/70|

115/125 的23个数学机会覆盖23个相位，相对理论 guard 的均值余量55µs、最大110µs。在 L=20,G=5 的假设中，225启动、245 ready 达到250机会要求；248只表示 guard 不足（不宣称真正错过设备 USB），251则已错过假设250机会。若下一375机会能接受该普通报告，下一机会相对原目标晚125µs。**不能将这些假设数字说成当前 W134 的延迟，不能通过丢弃旧 motion、跳过 wheel/按钮或改变 FIFO 来实现数学最新。**实际报告积压、直接按键误完成/满环 wheel 缺陷仍会破坏“每机会可用新样本”前提。软件 phase 目标仅用于某份真正有所有权的新报告，不代表曝光。

## 3. 最小软件参考合同，而非驱动实现

`deadline_contract.py` 是纯观察器/假设合同，无任何 actuation API。实际 W134 的 adapter gate 为 false；默认继续原生产/调度115，不等待相位，不停止输入。模型真值路径只表示：在已证合法独立定时适配、维护/滚轮 cadence 不受影响、同连接/已应用配置 generation、唯一普通 acquisition/report owner 均成立时，才可评价 `next_deadline - L - G` 的目标。L/G 必须来自匹配的同一轮普通软件路径证据，不采用 W74 稀疏 callback age 当作 L。13种合同测试包括：无 adapter 保持 fallback；正常 readiness 与真实 terminal 同一 owner 退休一次；迟到启动保留普通 owner 而不认证 phase；guard miss/真正错过假想 deadline 仍不丢报告、不擅自重试；重复/丢失 marker 取消尚未开始的计划，已开始 owner 不清除；两个新鲜合格 marker 才重获候选；idle/wake/mode/stop 先原路径，旧 owner 无合法 terminal 时不进入新相位计划；未知 provenance 直接不合格。`ready` 从不等于服务接受或真实 USB 完成。

这给出今后 **独立普通软件调度、deadline 新鲜度、共享维护保真** 应满足的最小源级合同，非任意内存、寄存器、硬件资源、未知计时 API。当前已知 rate/IRQ/SOF 路径中没有证明这样的独立控制入口。不要把 rate helper 用成 PLL，不复制 W74 state、不循环等、不软件触发额外采集、不直接改115。

## 4. 两个实际证据缺口，明确下一步而非再堆数学模型

1. **同版本、同连接、同普通源/报告所有者的时间轴**：需要普通 launch/成功 acquisition callback→worker ready→source 消费/endpoint 接受→software service 边界及正常 completion、丢弃/合并和真实队深，并记录 profile 实际应用与普通停止/恢复 epoch。使用同一合法时基和可核验 owner/ordinal，不插入等待、不只采末次 marker。先证明 W134 的多数尾部延迟是否真的因为错过一个普通服务机会，再定 L、G；可比较普通 Raw Input 的 host 间隔但不要伪造内部对应。没有该证据，无需依赖光学等待，也不能以历史回调 phase 选固定目标。
2. **独立普通控制合同或共享 cadence 等效保证**：需要合法的、已证能在不改变 SPI CS→START、普通维护/滚轮节奏及空闲/恢复、报告一次性所有权的条件下安排采集的入口，以及停止/模式变化不会遗留 owner/restore debt 的合同。当前原厂仅证明离散 profile reapply，共享 timer 无此分离，W74 旧状态又不适用于 W134。若不能确认，保留原115、只做普通输入 CPU/生命周期修复和被动证据采集，暂不部署新相位控制。

## 5. 复现

在 W159-LAB 执行 `python -B audit159.py`，固定旧证据/source hashes 和原厂/W134 image pin；无设备访问。静态5段比较、4直接 known callers、12组原 native ordinary accepted IRQ replay / 288虚拟事件、4组数学 freshness、13组合同测试通过。该程序输出 JSON，不写原文件。没有真实硬件时钟、报告物理送达、无线相位、曝光或者 SensorLock 的新测量。无固件、release、zip 或刷机。
