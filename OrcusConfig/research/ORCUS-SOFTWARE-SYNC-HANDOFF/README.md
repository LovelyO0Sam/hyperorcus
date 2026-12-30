# ORCUS-SOFTWARE-SYNC-HANDOFF · 普通软件同步统一交接

**现在已有可运行的普通软件报告所有权、公开 USB 类适配器、采样 advance-only deadline 和单 timer 多路绝对期限参考；没有可直接部署到 ORCUS 的接口适配或经实机确认的硬件 SensorLock/FrameSync。** 这是完整交接入口，接手者可以直接使用已有源码与回归，不再重写四套模型。参考面向掌握完整且合法的自有普通应用/驱动源码的开发环境；不能把原厂自动 C 当成已能重建的固件工程。

本目录只引用兄弟研究目录，未复制源码/固件、未运行较早实验脚本、未接入设备、未编译 C 或制作刷机包。保留原有文件夹结构，不生成 ZIP。此前验证过的 stock0.0.1.9/W134 是研究基准，不代表当前设备安装版本；接收器 R38 精确发布镜像仍未经验证。

## 1. 接手入口（先读这一张表）

命令均在对应兄弟目录下执行。前四份是纯 Python 软件参考；证据层有本机固定普通数据/原生虚拟 CPU 回放，复跑前检查该目录说明、环境及实际输入，不用未知脚本或实机。当前交接仅核验旧报告的通过记录，未重复跑这些实验。

|层|已完成目录、实际源码入口|记录的回归结果与命令|
|---|---|---|
| I 普通唯一报告 owner | [ORDINARY-INPUT-SERVICE-REFERENCE](../ORDINARY-INPUT-SERVICE-REFERENCE/REPORT.md)，[service_reference.py](../ORDINARY-INPUT-SERVICE-REFERENCE/service_reference.py)：`OrdinaryInputService`、`AcceptedEightByte`、`Opportunity`、`Token` | 3组整合因果；旧 W160 8组、wheel owner 10组、receiver rate 5组仍通过（不是全新测试）。`python -B verify_service_reference.py` |
| II 公开标准 USB 缓冲/完成适配 | [PUBLIC-USB-INPUT-ADAPTER-REFERENCE](../PUBLIC-USB-INPUT-ADAPTER-REFERENCE/REPORT.md)，[public_adapter.py](../PUBLIC-USB-INPUT-ADAPTER-REFERENCE/public_adapter.py)：`OwnerBridge`、`PublicClassAdapter`、`Lease`、`ReleasedEvent` | 6/6组；既有三组 owner 回归仍通过。**仅直接8K适配参考**，无 C 编译或真实 USB。`python -B verify_adapter.py` |
| III 普通同 slot 提前采样、独立截止 | [SOFTWARE-SAMPLE-DEADLINE-REFERENCE](../SOFTWARE-SAMPLE-DEADLINE-REFERENCE/REPORT.md)，[deadline_reference.py](../SOFTWARE-SAMPLE-DEADLINE-REFERENCE/deadline_reference.py)：`Scheduler`、`ClockBudget`、`Slot`、`Opportunity`、`StartPermit`、`SampleReady` | 9/9组（包括7组正常取消对照），仅虚拟时序。`python -B verify_deadline.py` |
| IV 单 timer 方案（包含 III，不是第二 scheduler） | [SINGLE-TIMER-SOFTWARE-SYNC-REFERENCE](../SINGLE-TIMER-SOFTWARE-SYNC-REFERENCE/REPORT.md)，[single_timer.py](../SINGLE-TIMER-SOFTWARE-SYNC-REFERENCE/single_timer.py)：`SingleTimerMux`、`TimerContract`、`Cadence` | 9/9组，含3×24基准 lane 对照和5组取消条件；无真实计时器测量。`python -B verify_single_timer.py` |
| E1 硬件资格边界 | [DOT-HARDWARE-SYNC-EVIDENCE](../DOT-HARDWARE-SYNC-EVIDENCE/README.md) | 8普通 auto-C 入口、23限定标记、25 pins；无新逐曝光反馈或调相实证。 `python -B verify_sync_evidence.py` |
| E2 采样身份及 W134 更正 | [DOT-SAMPLE-REPORT-ATTRIBUTION](../DOT-SAMPLE-REPORT-ATTRIBUTION/REPORT.md) | 原生虚拟2初始化对照+2个 W134 双采样输入组；状态 token 非 sample ID。`python -B verify_attribution.py` |
| E3 接收器普通时序 | [RECEIVER-SOFTWARE-SYNC-EVIDENCE](../RECEIVER-SOFTWARE-SYNC-EVIDENCE/README.md) | 2个原生虚拟组：实际普通 descriptor 分配/归还和软件 SOF 低率 credit。`python -B software_sync_native.py`，`python -B verify_evidence.py` |

固定 SDK 普通来源及链接见 II 的 [PUBLIC-API-PROVENANCE.json](../PUBLIC-USB-INPUT-ADAPTER-REFERENCE/PUBLIC-API-PROVENANCE.json)、III 的 [PUBLIC-CLOCK-API.json](../SOFTWARE-SAMPLE-DEADLINE-REFERENCE/PUBLIC-CLOCK-API.json)、IV 的 [PUBLIC-TIMER-API.json](../SINGLE-TIMER-SOFTWARE-SYNC-REFERENCE/PUBLIC-TIMER-API.json)。这些是已核实公开 SDK API，不代表 ORCUS 私有应用已有合格的接口。

`manifest.json` 包含7个组件43个文件的实际 SHA-256/大小、对应回归命令和结果、64个实际 reference 类/方法声明，以及从4份参考源码的字面 pins 验证过的18个独立依赖（23处引用）。例如 I 直接复用 W160、WHEEL-IDLE-OWNER-REFERENCE、RECEIVER-RATE-TRANSITION-REFERENCE 和 ORDINARY-REPORT-LAB 已有参考；不要只拎出单个 .py 离开这些依赖。现有纯软件参考环境 Python3.13.16；先前日志当时未发现 C 编译器。E2/E3 使用已有固定本机普通原生虚拟 CPU/Capstone/Unicorn 及已确认镜像，不是新 SDK 构建或真实驱动。

## 2. 如何把四层真正接成一份普通应用（目前仍是合同，不是已接入）

    正常独立 source 的真实采样/按钮/滚轮
        → 唯一合法普通事件表示（source保留直到明确接受）
        → 唯一 OrdinaryInputService 逻辑 FIFO/head
        → 实际 own USB class adapter / 单 request lease
        → 实际匹配 request result + 已确认 buffer release
        → 唯一 owner 按精确 report/attempt 退休或保留
        → 在真实可尝试事件出现时立即处理已存在下一头

普通采样时机的可选 scheduler 与这个所有权链相接，但不接管 FIFO、buffer 或传输结果。真实数据 ready 时立即 handoff，即使没有相位计划、已错过截止或模式正在变化，也不能等待为了好看对齐、丢弃输入或制造第二份报告。

### I. 唯一报告 owner

- `OrdinaryInputService.intake(event,t)`：接受合法普通逻辑事件或调用方已明确接纳的不可变8B，保留 signed wheel、signed XY、普通按钮与未解释尾字段。两种表示择一；不能既提交同一个 motion/wheel/buttons，再提交它对应的完整 report。
- `service(event,t,outcome)`：`service_reference.Opportunity(epoch,generation,serial,kind,ready)` 是**已经证明的真实普通可尝试条件**，并非计划时间、普通 SOF 或 class ready。只有有合法资格且有未决普通输入时，一次尝试正常 head；明确未接纳仍保留 head、不插队、不忙等。
- `terminal(token,status,t)`：`Token(epoch,report,attempt)` 必须属于确切已拥有的此份尝试。传输接受不等最终结果，暧昧结果不假设未交付、不自动重发。
- `change_rate(... confirmed=...)` 只在确有实际应用的回报率变化时更新普通 service generation，不清空队列/旧在途。请求回显不代表实际配置。
- `begin_transition`、`interrupt`、`finish_transition` 需要真实 source quiescent、状态中立和旧 logical/storage 已结清才能新建 epoch。尚未明确的旧输入保留原所有权，不凭退回、断开、重连或 BUSY=0自动认为旧 attempt 完成。

### II. 源码级公开标准 USB adapter（8K直送）

**只选 I 或 II 内部的 I 实例，不能把两者分别实例化成两个 sender。** `OwnerBridge(port,... class_active=...)` 已创建一个 `OrdinaryInputService(8000, ...)`，是唯一本地逻辑 FIFO；其代码仅8K直接普通提交模式，未实现低率切换的真实 adapter。该 bridge 不等同于现有原厂应用的 generic HID user 回调。

合法自有源码的端口适配必须实际拥有符合标准的普通类/endpoint：

- port 提供 `class_key, in_ep`、`alloc(payload)`（真实可独占 buffer copy）、`enqueue(handle,request,t)`（明确接受/拒绝/未知）、`free(handle)`（真实成功确认）。只用已有受支持的普通 SDK/设备接口，禁止假设原厂私有 driver 已提供这些契约。
- `PublicClassAdapter.offer` 在真正 enqueue 前绑定 report/attempt，使用独立稳定8B copy；不要让下一个输入覆盖仍在途的 borrowed source buffer。
- 真正匹配普通类 `request(class_key,ep,handle,err)` 只复制一份带 token 的有界通知并尝试实际 release，非阻塞唤醒 owner；可能发生在 enqueue 返回之前，不能直接重入 owner/再次 submit。
- owner 在普通 worker 中通过 `handle` / `accept_copied_event` 匹配通知，分别处理 logical link result 和 actual free 结果；真实匹配成功且 free/owner 都已确定，`pump` 才立刻尝试已有下一头。驱动 `err=0` 是 link result，不是 PC 应用已经消费的证明。非零同样不保证从未送达。旧 pointer 释放后复用不能替代 attempt/epoch 身份。
- `capacity_event(... qualified=...)` 必须来自确实存在的额外正常容量/可尝试事件。公共 API 不保证每个 pool 恢复都发独立 ready。一份普通 descriptor 可用、lifecycle ready=true、旧 SOF 或 timeout 均不等于 source worker 已被唤醒，不制造假事件。free失败保留隔离；迟到/不明完成不盲重试。
- `stop` / `restart_drained` 的确切 drain 依赖真实释放和逻辑 owner 终态、source 中立及已停止入队。disconnect/disable/dequeue 零返回都不等于排空 fence。

**不能把源码级 adapter 的独立 copy 或更保守等待释放直接称作比真实 stock 更快。** 这是严谨的所有权保证，需要后续测量。在确实具有正常且已验证成功的 stock 路径，先保留合法 immediate successor 行为。

### III. Deadline planner：把一次真正采样提前，而不是延后或额外采样

`deadline_reference.Opportunity` 和 I 的 transport `Opportunity` 虽同名但**不同类型、不同 serial 域、不同语义**，不要混用。这里的机会包含同一真实单调时钟内的下一报告服务截止、有效窗和误差，而不是发送资格。

`Scheduler.consider(slot,window,permit,now,...)` 只使用经验证的真实独立 `StartPermit`，允许开始同一个原本将发生的 `Slot(epoch,generation,ordinal,nominal_due)` 一次。将 deadline 的保守下界减去可验证的最坏采样→合法报告接纳时间、dispatch jitter、时钟不确定度与安全裕量，在许可范围选不迟于 latest 的受支持时刻。若原 nominal 已满足，不变；没有合法提前时刻，也不变。

- `alarm` 在真正尝试前重新核对同一次许可、机会、实际时刻、source 和 owner，要求能够明确接受/拒绝。已明确提前接受后，`baseline_due` 只给同一 slot 记账，绝不再采一次。
- `SampleReady(slot,ready_us,payload)` 的 payload 对 planner 是 opaque 普通真实数据，**不是已验证的8B HID 报告**。`sample_ready(data,now,ordinary_handoff)` 立即 handoff。适配代码必须先依合法 ordinary source 形成明确唯一事件表示；sample slot ordinal 不是包含按钮/滚轮/运动的全局普通事件 ordinal。需显式维护二者的真实归属关联，而非把两个相同数字当同一身份。
- `ordinary_handoff(data,now)` 在该合同中应返回 **literal bool** 明确 ownership acknowledge；I 的 `Intake` 是枚举，不能用普通 truthiness 当接受。仅真实接受为True；如同一精确事件已拥有的重复，需要实际核对相同来源/身份/内容的确认，不是将任意拒绝或重复一律算成功。拒绝时 source 保有同一份未变数据。
- `change_mode` 撤销未提交可选计划；提前已接纳的真实 acquisition 若后续晚到，仍要完整 handoff，不能丢、重采或为了相位重发。若接受结果本身未知，停止可选路线、由已知 source 归属恢复裁决，不能在同一 slot 再启动一份。

### IV. 单 timer 多 lane：可选替代 III 的定时接入

`SingleTimerMux` 已内部构建 `Scheduler`，不可并行再启动另一 III planner。前提是**真正属于自己的正常绝对 one-shot 定时来源，实际普通worker时钟和已证有界的处理/重装开销**。

`Cadence` 保留已证 W159 原普通 nominal 115µs 基准（仅既有正常mode4/8K），maintenance每8基准事件，已知普通 wheel selector 0/1/3分别对应1/8/24事件（不推定这些 selector 的 UI 含义）。如果 motion 真正提前接受了同一 slot，到原 due 时仍按原顺序处理普通维护/滚轮，motion只记账一次。不能以 motion 的可选时间重算其他 lane。

`SingleTimerMux.wake(now,source,...)` 只把 timer expiry 当提示，在同一个序列化 worker 重新读取实际可验证单调 `now`；原始 ISR 的预定 nominal 时间不能冒充实际时间。普通 source adapter 需要合法 `motion,maintenance,wheel,advance,handoff`；`offer_plan` 只是合法提前机会，`sample_ready` 仍交唯一 owner。 `mode_change` 受真实旧 source 排空约束。

**若唯一可用时间源为31.25kHz，量化32µs，无法精确表示115µs，不启用这个 mux。** 公共 Zephyr 的 absolute timeout/one-shot API 能表达软件设计，不代表目标 OS 允许任意子tick控制。不得换112/128µs或轮流量化冒充原网格；不得用忙等、猜测时钟或修改未知硬件获得表面精度。过载跨过旧 due 时不能补历史采样来伪造无损，需真实测出 missed 和已知普通恢复；原 stock late 行为尚未完整证明。

## 3. 真正接入 ORCUS 前的重要已证事实，不要被旧版本覆盖

1. **W134 队列语义已纠正：** 8×4B signed XY 记录，配合每槽4-bit状态旁表和短暂 handoff token，不是旧候选8×10B。E2 原生 normal init 已确认两版普通队列4B×8。不同真实软件样本可以同 token；不同 token 也可能生成完全相同普通报告。token不是 sample ID、帧号或 timestamp，不能给软件/硬件闭环提供逐曝光反馈。
2. 当前 stock/NCS generic HID user `input_report_done` 缺少 transport result；已证较低层的标准 class request API 在**自有正常 class 实现**才提供 request buffer 和 err；没有原厂已有的用户层可直接部署适配接口。原普通 source/USB 的 pending、ready、terminal/epoch 仍有真实归属缺口。
3. **接收器 stock 8K 正常成功路径已在真实普通虚拟 CPU 证据中立即接纳后继。** E3 的合法 allocator/unref 普通链中，旧普通 completion 后可以先接受下一份、再归还旧 descriptor；不需要等额外普通 SOF。在实际当前状态/精确 R38未证的情况下，不应因独立单lease reference 而先给它强行增加等待或提前 free。
4. **接收器原厂低率4K存在饱和 credit 行为**：无报告的普通虚拟 SOF 通知下累计1,2,2,2；迟到报告进入后第5个普通软件回调立即接受，清 credit。I 软件参考低率到期机会在空时消耗、不积攒（用于更严格服务合同），与原厂这里的 credit 机制不等价；不能默认用它追固定相位并牺牲首包延迟。先保存已验证的正常 earliest-eligible 行为，并独立比较真实普通 rate/服务、队列顺序及实际时序。不把软件回调时刻当USB实际 IN。

## 4. 实际接入的最小证据、验收顺序与 fallback

不再重复合成模型。下一位开发者先解决实际已知普通接口，而不是继续制造触发样本或更换没有证据的定时器。manifest 记录9项门槛，至今皆未达到针对实际 ORCUS 部署质量的证明。推荐顺序：

|阶段|需要在同一个真实连接/版本/配置世代可核对的最小事实|缺证怎么办|
|---|---|---|
| A 合法源码/单 owner | 掌握真实目标普通 source/USB class/driver 合法接口和确切构建，可验证一次接收、可拒绝与保留；真实 per-acquisition ID或独立可证串行同一 owner；按钮、滚轮、运动唯一逻辑表示 | 继续原正常 source/report，不移植参考到未知原厂内部位置，不添加第二 sender |
| B 传输结果和恢复 | 真正普通 submit 接受/拒绝/未知；epoch+report+attempt；原 buffer 独立身份，实际释放、匹配 terminal；真实 capacity/recovery source，旧 source quiescent 和 neutral、旧报告/存储确切结清 | 明确未接纳由原 source/队列保留；未知隔离、不盲重试；未终结不开始新epoch |
| C 实际同一时基 trace | 原名义 due、实际合法 start、完整 data callback/worker ready、普通 source admission、报告接受及可靠终态/释放的**实际**单调时刻及误差；核实机会截止、最大处理/唤醒界与队列年龄，区分真实 USB IN/ACK测量 | 只保留原115及正常立即 handoff；不把软件 SOF 标记、状态 token、日志均值当逐帧/实际截止。无需等光学资料才能解决普通 ownership |
| D 软件样本时机 | 真实同slot独立 StartPermit、允许原子提前且最小安全间距、真实时间量化、实际 worst-case bound；选择III或IV之一，并保留普通维护/滚轮顺序和 cadence | 没有合法advance/真实独立时间源或不支持精确115网格，则禁用可选相位；正常due与现有报告发送不等待 |
| E 真实数据验证 | 用已验证同一连接/版本/负载比较软件准备时机、实际总线服务（若有合法独立记录）、原 owner/退出/恢复。记录 sample count、丢失/重复/合并、错过的槽、队深、P50/P95/P99/max及实际误差，不用其他版本的历史日志拼接 | 无真实事件证据就不报告物理µs收益、不报最低延迟、不产可刷包 |
| F 硬件目标单独评价 | 真正独立逐曝光标识（低速静止也可核对）、实际共时钟 USB/无线与光学反馈、受支持并测得调相/停帧恢复 | 继续普通软件方向，不将软件 ready/时钟标记叫 SensorLock 或 FrameSync，不猜硬件控制 |
| G 实际交付 | 按真实目标编译、完整有界回归、功能/恢复安全验收，正确批准的发布和回退机制与实际验证 | 目前仍无可验证实际目标源码/adapter/物理证据，保留正常版本，不自动刷机 |

以上 trace 是**字段和验收合同，而非已经存在的寄存器、诊断包、实际测量或新设备工具**。机器清单列出了需要的不同身份域：采样slot ordinal、普通源event ordinal、report ID、attempt ID、buffer lease、transport opportunity serial、sample deadline opportunity serial。不必每个都嵌入真实 HID 报告；只有合法自有源码能维持可信跨层关联才有资格记录这些事实。实际正常输出字段不能被错误假设为内含frame ID。软件 stack callback/link成功与主机/游戏消费的物理时序也须分开。若未来实施受支持的真实普通测量，仅保留任务所需同一目标短记录、不额外采集其它设备/用户活动。

**推荐开发接续次序：** 先在合法 own source 做 I+II 唯一 owner 与可靠完成，保持原 cadence；之后有C证据才尝试III/IV的可选advance，接收器单独保留原正常8K immediate successor及低率credit。再比较实测，硬件透光/帧反馈若后来获独立合法证据，再评价真正曝光锁。公开源码的可能实现方向不是原厂私有接口已经可用。现阶段无新的实机延迟、硬件锁或可刷软件同步版本。

## 5. 清单复核（本目录唯一运行脚本）

在本目录执行：

    python -B verify_manifest.py

只核对7个兄弟目录里列出的43个文件真实SHA-256和大小、6份原有manifest共32行、4份reference module实际API声明、18个直接依赖的pins、既有回归记录/证据。不会 import 或运行任何旧实验、访问设备、运行原始镜像、生成/修改固件或轮询上游。新 `manifest.json` 的9项实际部署证据门槛状态均为未证明。已有两次确定性清单复核记录见 verify.log；若后续有人更新了组件，应在新的快照中重新审核，不静默覆盖SHA。

目录保留 `README.md`（本页）、`manifest.json`、`verify_manifest.py`、`verify.log`、`SHA256SUMS.txt`，所有现有参考代码仍在其各原文件夹。无需 ZIP。
