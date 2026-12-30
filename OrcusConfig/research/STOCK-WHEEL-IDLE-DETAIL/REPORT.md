# STOCK-WHEEL-IDLE-DETAIL：无 decoded motion callback 时普通滚轮等待的因果验证

## 结论

普通 mode4 下，已确认的 wheel worker 独立完成滚轮相位映射/队列消费并保留 pending，但它本身不是滚轮报告发送者。**在有效 mode4 descriptor 保持、完全没有 decoded motion callback 的条件下，本次运行的正常 timer 软件顺序、inactive optional maintenance、普通 USB SOF 及独立按键 press/release 都没有把保留的滚轮增量送出或消费。** 第一份有效零XY的原 mode4 运动回调到来后，才把保留的增量正常发表一次，随后清 pending。

这使“真正没有有效运动回调时出现滚轮拖尾”成为一个可证**软件依赖条件**，不只是推测。它仍不是实际设备确有传感器停帧的证明；普通静止通常仍有有效零XY采样，而这与完全无 callback 不同。物理停帧的原因、持续时间、正常工作时是否会命中及真实 USB/RF/host 延迟均未测量。没有新固件或设备操作。

本轮和 W152 的区别：W152 的既有无后继消息重试检验针对**已经在报告环上**的旧报告以及已有零位移回调；本轮原真实滚轮消息已消费但轮轴增量尚在上游普通 pending、源FIFO/环/在途为空，**没有任何 decoded motion callback**。不重做满环、符号回绕或既有零位移报告测试。

## 1. 原普通 owner / 正常调用关系

已验证的普通软件因果链：

```text
normal timer accepted-due software branch
    → original report selector
         valid mode4 descriptor has launch callback:
             tail-call original normal launch
             return (no ordinary source fallback)
    → periodic inactive optional maintenance when due
    → original ordinary wheel scan
         → existing ordinary mapped wheel message

existing ordinary button/wheel worker (priority2)
    → consume wheel message
    → signed pending byte ±1; set ordinary wheel-needed flag
    → return to original queue receive
    # no new ordinary decoded-motion message or wheel source publication

later actual valid ordinary decoded motion callback (mode4)
    → existing consumer observes ordinary wheel-needed flag and pending
    → wired ordinary type3 source / wireless ordinary type8 boundary
    → existing successful ordinary source/acceptance branch clears pending
```

W145 已证明 valid descriptor 的原选择器不会落入缺失 descriptor 的 direct-report fallback。W159 已证明 normal timer cadence 共享 motion、maintenance、wheel；本轮执行实际原软件 accepted-due 分支和 inactive maintenance，不将其当作新的独立发送机会。原 `e072a7c` 路径见 `e072aae` 尾调用 valid descriptor 的普通 launch；原普通 worker 的 increment/flag 路径见 `e06b21a`；已有无线与有线的 motion callback 普通 wheel 消费锚点分别是 `e072f52` 和 `e07300a`。真实普通传输与接收仍未执行。

普通 USB SOF 原 class 注册的 mouse 回调 `e080596` 是 no-op（W152 已证）；本轮在源FIFO/报告环为空、上游轮轴 pending 非零时执行原软件 SOF 队列/driver/class 分派，验证它也不会为这笔 pending 生成报告。非当前已知普通类、optional active maintenance、其他不明动态回调均不外推。

## 2. 完整 native 普通输入实验

每幅原始镜像独立使用既有合法 mode4 fixture，正常8K divider1、维护间隔8（这些是当前合成原设定，不是实际时间）。保留原 normal launch、report selector、timer ordinary 软件分支、扫描、正常 message put/get、worker、inactive maintenance、USB software class 及普通报告生成代码。

真实 timer read/ack 和两次原 encoder 外部 read 在虚拟 CPU 的已知普通边界处供给合成事件/观察，**不执行任何实际外设读写或虚拟 MMIO 映射**。不运行物理 GPIO/SPI/USB/RF；低层 SPI accepted/busy、外部 USB/RF result 和后来有效的零XY数据是明确 fixture。没有制造未知模式、非法 descriptor、未授权接口或重复的假失败恢复动作。

两 transport × 正反方向 × 两种自然 ordinary launch 状态/额外普通动作，合计8组：

- 一种起始正常 launch ready；原 normal launch 调底层已有 SPI launch boundary 一次，提供正常接受结果并模拟原普通 busy marker。之后只提供 accepted-due timer 软件事件，完全不投递 decoded motion callback。
- 另一种起始已有一笔 ordinary busy acquisition 的 fixture；无需新发起未知/额外传输。后续进行普通按键与 mode4 rebind wrapper 对照，但依然不给 decoded motion callback。
- 每组通过普通滚轮相位 0→1→3→2→0（反向用等价已验证逻辑序列）产生两笔真实 ordinary queue mapped wheel step；随后逻辑相位保持不变。两次映射实际由原 worker 消费，未手工制造 pending。
- 每组执行16个 accepted-due 软件 timer 事件，实际 16 次 valid mode4 selector/normal launch入口、16次普通 wheel scan、2次 native inactive optional maintenance。两种 lower launch fixture 分别总供给1次 accepted boundary 或 already busy 的0次；低层未真实启动。全16轮 **motion callback count=0、motion queue depth=0**。原 pending 依次变成±1、±2并保持；原 wheel flag 置位。源FIFO、USB report ring 与真实软件 descriptor in-flight 都为空；没有替 wheel 人工建立报告。
- 4个 wired 场景（含两种方向）在此期间实际原软件 SOF 三次，extra 场景再加一次，共14次原 mouse-class SOF；pending/flag不动、没有 wheel source publish。
- 4个 extra 场景普通合法按钮 press/release 各一次，调用原 mapping/正常 worker message，正常有线 button-only report 各一次完成（wheel byte 始终0），无线则是既有 button-only type7 边界；没有无线 type8 wheel 或普通 wheel source。这些实际普通按键结果仍为传输软件/外部 completion fixture。原有线 release 会产生既有普通 source 调用1次，严格和正常 wheel 的0次区分。
- 每个 extra 场景同时调用原 mode4 rebind wrapper（下一节），维持同一条件；并非执行完整物理 resume。

下表为每组末尾同一普通 fixture 下的保留状态，而不是测量真实冻结长度：

| 场景 | normal wheel 已接受 | decoded callback | 普通 wheel 报告 | 末尾 pending/flag |
|---|---:|---:|---:|---|
| wired A，只有 normal timer/maintenance/SOF | +2 | 0 | 0 | +2/1 |
| wired B，同上 | -2 | 0 | 0 | -2/1 |
| wired A/B，另含普通按键 press/release 与局部 rebind | ±2 | 0 | 0（按键2次独立报告） | ±2/1 |
| wireless A/B，只有 normal timer/maintenance | ±2 | 0 | 0 | ±2/1 |
| wireless A/B，另有普通按键及局部 rebind | ±2 | 0 | 0（既有 button-only 两次） | ±2/1 |

以上用 native hook 计数实际原 source/no-source 路径，非只看状态值猜测。

### 第一份有效零XY正对照

完成上述独立无回调窗口后，供给一份**合法**的零XY原 mode4 采样，执行实际普通 producer→worker→decoded motion callback：

- wired：保留正负±2生成一份正确有符号 wheel、XY为0的普通 source，实际正常软件提交/完成边界执行；wheel pending/flag清0。
- wireless：保持其他原字段不动，既有 type8 普通边界出现一次，signed wheel字段为±2；接受后 pending/flag清0；
- 随后第二份有效零XY没有重复上次 wheel report。在静止有有效零位移 callback 的情形中，没有必要人为制造 motion，更没有证明实际停帧。

这是真实普通软件所有者的条件式因果：即使 wheel 已被编码器扫描+worker处理并有正常按钮/SOF驱动，若有效 decoded callback 缺席，所验证的路径不会单独送出普通 wheel；后续第一份有效 sample 可以一起带来延迟保留的 wheel。实际机械输入事件到 host report 的时间不确定；16个软件 due 节点不是实测微秒或最大延迟，也不能证明此条件能无界持续。真实设备还可能有其他未验证的超时恢复/事件来源。

## 3. 局部 mode4 rebind 和完整 resume 边界

原 normal runtime resume 中有明确的 `e06d448→e072a20` rebind callsite，也有 `e06d3e0→e0728c4` initial wrapper callsite。W146 已证明普通 shutdown/reset 的 motion queue/descriptor 生命周期。本轮只执行 `e072a20` 原 mode4 wrapper 与已有 opaque lower mode callback fixture：selector仍为普通 mode4、原 wrapper 将 report divider/count 归零，未清 wheel pending、也未提交普通 wheel。恢复已知正常软件 divider fixture 后相同 timer/scan/maintenance继续；不是完整 resume。

整个实际 resume/shutdown 包含原外部服务、传感器状态与物理 controller rearm，实际物理路径、pending普通 wheel 是否被其他阶段清除或补偿未证明。没有执行未知服务、没有把旧状态硬清空，也没有使用缺失 mode4 descriptor 的 fallback 当作“独立发送机制”。真正影响停帧后首报的条件仍需同一实际版本的 ordinary 采样/queue/host 证据。

## 4. 建议与复现边界

不要因本结论而把轮轴发送强行放到每次 SOF、timer fallback 或 thread 中。W145–155 先前已证明普通源和 USB/RF owner、重试、队列存在先决条件；在没有独立正常所有权及接收就绪契约时，直接加第二发送者会有重复消费、滚轮丢失或无谓等待风险。本次**未生成可刷固件或低延迟候选**。

最有价值的下一步是同一版本、同一连接真实普通只读/host 验收，区分三个事实：正常物理 wheel step是否已映射/worker接收、同期是否确有 decoded motion callback（而非仅 timer/IRQ 活动）、第一次软件/实际 host wheel report是否按同一输入所有者到达。只有实际观察能区分“静止仍有零XY正常采样”与“真正缺有效 callback”，确定是否解释实机拖尾、停帧恢复和实际延迟。不能凭本次离线结果声称真正 SensorLock 或达到最低物理延迟。

复现 `python -B verify_wheel_idle.py`。两次确定性完整运行。每幅原厂/W134 镜像：11个普通 scoped 代码段、8组/128个 accepted-due 软件事件、16次 inactive maintenance、16个由真实普通扫描/worker产生的有符号 wheel steps、14次软件SOF、8个独立普通按键转换、4个局部 rebind、16份后来有效零XY callback。输出全部一致，首次恢复型有效采样一次带出保留轮轴；第二份有效采样不重复。11个段是 ordinary call anchors/前缀/既有入口的证据索引，不冒充11个全部新增独立函数。原设备、固件和其他研究目录均保持不变。
