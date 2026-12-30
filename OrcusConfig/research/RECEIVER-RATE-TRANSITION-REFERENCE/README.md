# RECEIVER-RATE-TRANSITION-REFERENCE · 普通切率保序参考

本目录是独立纯 Python 普通软件状态机与小回归。没有访问鼠标/接收器、没有固件或硬件操作，不需要设备、网络或第三方依赖。它不实现任何通信/配置协议，也不把软件模型当实机低延迟结果。

## 为什么要修

原厂普通接收器的真实 Thumb 离线证据已记录在 research/RECEIVER-RATE-MAP/native-evidence.json：一次 8K→4K 的明确提交前拒绝及给定后继服务顺序下，旧A（按下）仍在8K ring2、新C（释放）进入低率环，最终端点桩先接纳C、后接纳A，末尾按钮错误；健康过渡对照能保持A→B→C。4K→8K也可能让新报告先进入另一路，而实际普通apply保留了旧队列与tick。真实设备是否出现该切换顺序、R38实际发布明文均未知；不存在实机改善计数。

这个参考专门消除同一个状态机内的跨环顺序问题，不重复上述原生反例测试，不扩大/替换实际固件的缓冲或外设资源。

## 最小策略：报告顺序与回报率节奏分开

- 单一逻辑FIFO保存普通已接纳报告。每条由已验证的同一普通来源提交递增序号及不可变8B payload（按键、wheel、相对XY、原报告其他普通字段均原样保留）。原有有界软件所有权契约保留一份明确 deferred 来源，足量背压；上游必须保持未接纳报告在真实源队列中的顺序和寿命。不同回报率不能拥有互相超车的独立逻辑头。
- 改变实际有效 Hz 只改调度模式，**既不丢弃旧报告，也不清busy、假完成、取消在途token或重置transport epoch**。旧在途提交结果、真实完成继续作用于原有报告；新输入在FIFO尾等待。
- 所有正常有效切率将软件tick和本地服务序号重置为0/初始，服务 generation 增加。相同有效Hz的幂等设置（含UI的1K别名归一到同一Hz）不重置。旧generation/transport epoch的服务请求被忽略；重复服务事件序号不会增加tick。报告所有权token只绑定原 transport epoch、seq、attempt，不因模式改变失效。
- 1K/2K/4K 的下一个软件分频周期分别等8/4/2个新收到的合格普通软件slot，从实际切换后清零起算。无ready、空队、已有in-flight或隔离时，已到期slot仍被消耗；不累积服务额度，也不追赶突发。后续到来的报告共享连续新相位，不在每条report到达时重新清零。
- 8K路径不使用低率tick，切入8K后tick=0，只在已经独立确认的普通直发/就绪服务机会尝试一个FIFO头，不把“0分频”误解为停止，也不凭软件SOF合成额外直发事件。实际8K可能在完成时获得下一次合法服务机会；若能确认该机会，可立即调用独立服务入口，不要求另等一帧。
- 这样确定性的首轮重置可能比继承旧半周期稍晚，但避免切率瞬间没有明确新节拍的提前/挤压。真实USB token时刻、服务源质量与实际延迟未测。此参考选择清晰的保序和一致性优先，不宣称它必然有最短物理延迟。

    change_rate(new_hz):
        if new_hz == effective_hz: return
        effective_hz = new_hz
        service_generation += 1
        tick = 0; last_service_serial = unset
        # owner/ring/deferred/inflight/transport epoch unchanged
    ordinary_source_report(p):
        bounded_owner.offer(p)
    qualified_service(event):
        reject stale transport/generation, wrong kind or duplicate serial
        if lower_rate:
            tick += 1
            if tick < divider: return
            tick = 0
        if not independently_ready: return
        try bounded_owner.service(epoch)       # exactly oldest report
        # no automatic loop or duplicate attempt

## 接纳和完成必须区分

复用已有 research/ORDINARY-REPORT-LAB/owner_contract.py（SHA256 4a1b42315c5915c88ff903d52527f4a74f86ec0662f9423c82d5fe4af100e3bc）。本模块读入并锁定该源级参考，不修改它，关闭 Python bytecode 写入。旧的满环、正常归属、取消模型测试不重复。

| 普通语义 | 行为 |
|---|---|
| 提交明确未被接受 | 释放此次attempt但保留同一旧头；待当前模式下一个合法服务机会重试，不自旋 |
| 准确证明提交接受 | 保留原在途所有权，切率不清除它 |
| 提交结果未知 | 不伪造接受或未接受，保留 pending owner 并隔离 |
| 明确完成且已交付 | 仅正确token退休一次；优先后续原FIFO顺序 |
| 已提交后有单独证据明确未交付 | 保留同一头等待合法服务 |
| 完成状态歧义 | 隔离，不退休、不盲目重试；改回报率不可解除 |
| 实际正常transport epoch结束 | 单独执行既有生命周期契约，显式报告遗弃和未决所有权，而非切率的隐式动作 |

不接受原始数值型 USB 状态作为上述分类。已有原厂普通发送回放（RECEIVER-VERSION-CHECK）仅证实若干提交前明确失败可保留旧头；原厂 generic普通IN completion（STOCK-FUNCTION-MAP-RECEIVER）中给定0/-5/-1均走同一应用回调并退休旧头，所以不能把负数认定为从未交付。真实旧完成与连接后的报告归属在 RECEIVER-LIFECYCLE-DETAIL 仍未证明；无凭据不得调用 transport reset 解决不了的问题。

## 测试与适用性

在本目录运行：

    python -B test_rate_transition.py -v

5项普通源级小回归覆盖：
1. 8K→4K，旧按下提交明确拒绝时，新的释放仍跟在旧报告后，重发同一旧owner且最终按钮0。
2. 4K→8K，旧A在途、B排队、新C释放继续 A/B/C；旧tick请求拒绝，旧有效完成仍承认。
3. 4K↔1K，旧1/5个tick不继承，分别需满8/2个新合格软件slot；相同有效rate请求不清相位。
4. 正常空队、迟来输入、失去ready的slot与重复slot，均无假报告、无积攒补发。
5. 切率发生在尚待接受结果时，明确未接纳可安全重试同一报告；已有接受后的歧义完成及未知提交不会因切率被解除。

这些是状态机模型测试，不是固件、设备、实际队列容量、真实调度、物理吞吐或延迟验证。已存在原厂普通回放仅是依据，不在本次再执行。有限队列在过载时只能明确背压，不能承诺永远无损；真实拥有者必须留存并顺序重供未接纳来源。

## 能否使用已知普通 API 安全落地？

现阶段 **不能声称可直接部署**。已知普通软件配置 helper 0x230029AC 只更新已确认的软件调度字段，普通实际 worker 存在两种独立积压路线，现有普通提交拒绝重试有正向原生证据。但仍需：

1. 明确原普通源消息的保留/释放及满队背压、合法有限存储/迁移的所有权，或可证不破坏原两环的切率屏障。
2. 真实合法的设置生效与 source/普通服务之间原子过渡，以及可验证的当前 generation、唯一slot/wake归属。8K普通worker和低率SOF原有服务虽已定位，独立失败重试/保证时钟一致的wake尚未闭合。
3. 原厂完成接口缺少已确认提交来源、传输世代及明确真实交付状态，不能盲目旧/新归属或重试，尤其跨正常物理取消、断开、恢复。
4. R38与当前实机版本的准确可读普通实现、真实单一时钟的配置切换/IN/ACK/报告就绪测量、按钮/滚轮/XY的实际验收。不要在没有这些数据时断言最优延迟或真实FrameSync。

只有满足这些普通接口、所有权、时序前提后，才可能选择统一队列或过渡屏障的一个具体部署方案。本目录没有构建设备固件、没有预置硬件写入或修改任何旧研究文件。

## 记录来源

- ORDINARY-REPORT-LAB/owner_contract.py：固定源码摘要见上。
- RECEIVER-RATE-MAP/native-evidence.json：59a3122c437bfe49e3075cf1a664b3624a36082eb984c4da77e01114920bb4c5。
- RECEIVER-VERSION-CHECK/retry-evidence.json：2811eac03539f74e562b3a761185b40b4937dc17611907a0595ba10abf84a33f。
- RECEIVER-LIFECYCLE-DETAIL/native-evidence.json：9208691d124e761a039da63e284cae79db8a530aa5b4f2e563275ba151ebbc26。
- 本目录 VERIFY.txt 与 SHA256SUMS.txt 记录普通状态机回归与文件完整性。
