# WHEEL-IDLE-OWNER-REFERENCE：无 motion callback 时独立滚轮事件、唯一报告所有者

## 目标及可交付边界

已知真实原普通代码证据（STOCK-WHEEL-IDLE-DETAIL）表明，valid mode4 无 decoded motion callback 时，轮轴增量在原8-bit pending中保留；正常 timer、inactive maintenance、软件SOF、独立按键报告都未消费它；后续第一份有效零位移采样才能送出。若原传感器实际停帧，这足以成为滚轮拖尾的一个软件依赖条件，但实机停帧和其时长仍未证实。

本次不再增加原固件反例模型，而给出**可运行、可读的软件源级参考**，使用 W160 原实现的 immutable report、单 FIFO、独立 ready、确切 terminal、维护 cadence 与 phase 元数据结构。只增加统一普通输入事件入口、提交歧义及每次 submission 身份。它允许已接受普通 wheel step在没有 motion callback 的情况下由**唯一的**报告 owner产生 wheel-only report；如真实 transport 确认已经 ready，owner在该事件立即尝试，不等下一 motion、SOF或曝光标记。

owner_reference.py 是独立参考实现，verify_owner_reference.py 是10组有限必要合同对照，固定8份已有证据/参考 SHA。不是对 ORCUS 原固件的 patch、编译项目或地址注入；原厂软件 adapter 尚无充分支持证据，不能据此生成可刷版本，也未访问设备。

## 1. 如何从现有软件依赖变为单一 owner

    原合法 ordinary logical events（完成已知普通编码器/机械状态机）
         wheel delta ±1
         motion XY（严格无 legacy wheel 字段）
         logical button state change
                     |
          [同一个有界、串行普通输入入口]
          显式 epoch + source ordinal
          拒绝时 producer 仍持有且不能越过
                     |
          [唯一 OrdinaryOwner]
          接受 → 生成一次 immutable report
          wheel → XY0 + wheel step + 当前已接受 button snapshot
          motion → XY + wheel0 + 当前已接受 button snapshot
          zero XY / unchanged button → 接受原序号，不建额外 report
                     |
          [W160 Single Report FIFO]
          只有 head，最多一个 inflight
                     |
          [已验证真实 ready credit / submit / terminal adapter]

没有相位/采样/maintenance gate 参与普通输入发表。原 wheel step 的所有权必须在整个 producer→owner 合同中转移一次；不能同时继续给旧版 motion callback 使用同一个共享 pending wheel，然后又额外发 wheel-only。参考中 Motion event 明确不允许 wheel 字段；按键不走第二个 direct sender。已接受的普通 source event 和真实输送报告是不同层次：
- Intake.ACCEPTED：原事件已归唯一 owner，即使第一次 transport submit 拒绝，旧 report 仍在 owner FIFO，producer 不得重交该输入事件。
- BACKPRESSURE / CLOSED：source 仍持有原事件；owner 只保存一个拒绝身份见证，不为其创建 report 或另一个输出队列。禁止后续新事件越过它，重复同序号不同内容拒绝；已成功接收的最近完全相同事件重投只确认已接收，不生成重复报告。
- 源顺序是**原串行入口真实 commit order**，不是从独立 IRQ/线程的相似时间戳推断物理先后。所有 producer 必须支持这个合同；若真实物理 rate 让 producer 先溢出而不支持保留/拒绝，参考不能保证无丢失。
- FIFO 中按钮快照是不可变的；后来的按钮状态不会覆盖旧报告。普通轮步 ±1 逐个保留，正负抵消也不拿净量覆盖跨按钮/XY顺序；既有 HID signed wheel 表示无需扩大。代价是高频连续滚轮可能比目前聚合策略多几个报告，真实吞吐和排队要测，不制造没有前提的速度收益。
- 不盲清旧 pending。若将来切换实现，必须有经证实的旧路径已 drain、无仍属于旧 owner 的输入以及确定的 neutral/或专门验证的 held-state 交接策略；绝不能两个 owner 同时工作。

## 2. 复用 W160 queue/ready/terminal，并加强一处关键身份

W160 已有稳定 queue/head/inflight、拒绝保持、真实 ready token 与 phase/calendar 无关的核心。本例保留它，只扩展 submit 三态及 attempt 身份。
- **已知接受**：head进入唯一 in-flight，等精确 terminal。不等于 USB/RF 到 host 实际交付。
- **明确未接受**：FIFO保留相同 head，不继续发送/忙等，不依赖下一零XY或普通输入制造伪 ready；必须新且真实的 ready credit。
- **接受不明/终态不明**：保留 exact head + 未决 attempt，停止任何新尝试。不能凭时间判断已送达或没送达，否则会重复或丢报告。
- **明确 delivered**：只消费精确匹配的 head 一次。
- **明确 not-delivered**：保持相同不可变 report，下一真实 ready 才重试；新的重试拥有**不同的 attempt ID**。
- 真实 transport-unavailable 事件可撤销尚未消费的 ready credit，但从不移除 in-flight/report。真实 ready/撤销序列要在同一连接单调且有明确有效期；已观察旧 token 不可重复利用。没有已证明的 ready event，不能用 SOF/phase/maintenance 推断。

特别重要：报告 ID 不能替代每次 submission 尝试 ID。W160 原有 epoch + report sequence 在同一 report 明确未送达后重试时，可以因旧尝试迟到重复 terminal 与新尝试共享 report ID。这个参考增加三元组 epoch + report_id + attempt_id，并要求**真实 adapter 接受且回显**这项身份，迟到旧 attempt 不消费同 ID 新尝试。不能只在 owner 内部做一个计数，而实际 callback 仍不可区分；这种真实身份是当前原 ORCUS API 的核心缺口之一。

正常 graceful transition 只在所有普通 producer 明确停止提交且没有未接受输入、逻辑 button mask neutral 时关闭新 ingress，让已接收报告凭真实 ready 自然 drain。若关闭期间又出现普通 late event，它由 source 保留，取消过渡再接受；不允许静默切 epoch 丢弃。过渡结束需 queue/inflight/uncertainty 全空与真实新状态 neutral。突然断连保留旧 head/在途身份；若实际无明确 delivered/cancel/no-delivery 和跨连接 carry/drop 策略，此参考不会伪装恢复成功。不保证断连期间旧 owner 可自动恢复，而是拒绝不可靠重发。已持按键亦需真实普通 button reconciliation，不自行造释放。

## 3. 现有普通接口审计：哪些可借鉴，为什么当前不能部署

| 已证普通原厂功能 | 可借鉴的能力 | 仍欠缺的部署合同 |
|---|---|---|
| 原普通 wheel/button 映射及消息队列（既有 native put/get），wheel worker priority2 | 确认可获得 ±1 logical wheel step；合法普通事件 queue/wake 基础 | 其末端现有 wheel byte+flag 仍由运动 callback 消费，raw button/运动源顺序也未统一；真实源拒绝保留/single ingress 不能假定 |
| 普通 motion worker priority6；原正常 e06df88 分配、复制并向 ordinary source FIFO 发表 | 可表达 ordinary wheel-only report，现有 source 内部成功/拒绝语义 | 不能另从 higher-priority wheel worker 直接造第二份 source 并清共享 pending。W139 证明 forced late consumption 所有权危险；W150 证明原 report ring 满时可合并/丢 scroll；W151 证明源容量/队列拒绝与末端重试缺口。完整提交链不是可靠 owner API |
| 原 normal USB consumer / ring / submit | 原普通 report 已实际存在的软件传输边界 | W154 真实完成字段无法区别 direct button 与 queued report owner；W155 direct button 统一到 ring 也曾证明第二 producer 可覆盖环及顺序；需要同一 serialized source+ring owner 和精确 completion attempt 身份 |
| 原 software SOF 类 hook、normal USB completion | 有合法普通 class/driver 事件路径 | W152 mouse class SOF 已证实际 no-op；无可信独立 ready/空间通知。W151 末份拒绝可能要等新输入，不能编造 ready / 忙等重试。需要真实独立、可撤销、与尝试关联的 ready/terminal contract（若原公开 API 能提供） |
| 原无线 ordinary type8 dispatch 边界 | 普通 wheel signed 值由该路径表达 | 边界返回 accepted 不等于实际 receiver/host 交付。没有验证真实独立无线-ready、拒绝/确认终态及 attempt identity。禁止假定无线 ACK/配对等内部机制 |
| 原 mode4 rebind wrapper 与普通 shutdown 路径 | 已证有已知普通软件状态切换、部分清理/回调入口 | STOCK-WHEEL-IDLE-DETAIL 只验证局部 wrapper，实际完整 resume、跨 epoch 旧状态及同步取消合同未闭合。需要明确正常 drain/neutral/cancel/reconcile，不盲清旧输入 |

**最小可落地前提**并不是寻找一个能调用的发送地址。需要作者提供/验证受支持的 ordinary source-level接口集合：一个有界串行 ingress/retention/唤醒机制；让所有 normal wheel/XY/button 事件都经过同一 owner；能从真实 transport readiness 独立触发 owner（无需任何 motion sample）；明确同步 submit 三态以及终态携带 exact epoch/report/attempt；真实断连与旧状态交接合同。若真实低层只能返回 ambiguous，reference 会停在 unresolved owner，不能出自动刷候选。

当前可以确认没有这样的完整可信适配器，因此**只交源级参考，不修改原 firmware、没有生成可刷镜像、不部署**。不猜普通硬件的时钟、捕获/权限、未证外设或安全接口。

## 4. 十组有限序列验证（实际运行参考代码）

源级入口：python -B verify_owner_reference.py。它加载既有原普通代码离线证据（STOCK-WHEEL-IDLE-DETAIL 的8组全部确认 no decoded callback 和待处理±2），固定8份 source/evidence SHA，并真实运行上述新增参考代码及 W160 继承队列。**新模型的时间与 adapter event 全是合成合同，不是实际 ORCUS 运行或物理测量。** 另外原 W160 自带回归仍通过，未改其文件。

| 参考验证 | 关键结果 |
|---|---|
| 轮步到达时已经真实 ready；随后才有零XY callback | 合成时刻11/502的±1 wheel直接尝试；500/1000的后继零XY不再生成报告 |
| 正常 press、wheel、极值XY、release、反方向wheel | 容量3满时拒绝且原source保留，不让后来事件超越；顺序和每份 button snapshot完全保真 |
| 明确 submit reject / terminal not-delivered | report head保持，只有新ready尝试；相同 report ID 的旧 attempt 迟到 delivered/not-delivered均拒绝，正确新attempt只消费一次 |
| submit acceptance unknown | 明确标未决，忽略陈旧 ready/不匹配 terminal，等精确确定结果再推进 |
| terminal unknown | 同上，不能凭下一输入猜测交付 |
| 正常 controlled epoch transition | source quiescent+neutral后关闭入口，排完旧报告；拒绝旧epoch ready/completion，新epoch才接受 |
| 过渡期间 late wheel + held button | late wheel仍source持有，取消过渡后准确收回；不虚构按键释放，不可未经权威 neutral 直接切新epoch |
| abrupt disconnect / unknown | 旧两个报告保留，最多一次尝试；即使知道旧attempt未送达也不编造跨连接自动重放策略 |
| phase标记丢失、维护与wheel cadence | 保留W160正常时间元数据，真实ready前不因维护/时间制造尝试 |
| 真实 ready 撤销 | 旧ready无法复用，后来合格新ready才尝试已有普通报告 |

两次确定性运行一致，共23次合成 submit attempts、20个明确 delivered reports，两个报告在 abrupt 负对照仍保留未交付而不是丢失；没有真实传输或实际延迟数值。

**预期软件作用**：在原 sensor callback 缺席但实际 transport 真正可收时，普通 wheel事件已完成后不再必须等待下一次 sensor callback；若 transport 忙、队列积压、取消/完成歧义，则必须遵守正确 owner，低延迟不能凌驾正确性。此参考不宣称绝对最低 latency、真正 SensorLock 或任何硬件同步已实现。
