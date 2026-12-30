# STOCK-WIRED-LIFECYCLE-DETAIL · 鼠标有线普通 USB 生命周期续图

对象固定为用户本地原厂 ORCUS ZERO 0.0.1.9 CPURAD 与历史 W134。仅从正常已知 USB 软件类与已知普通 app 回调进入，比较和有限回放原普通代码；无真机、MMIO、未知硬件或修改固件。**不是接收器 RECEIVER-LIFECYCLE-DETAIL 的移植。**

## 1. 新的实际普通类 ready 路线

公开与先前研究匹配的 SDK commit `1612683d4010b571be79f21d86edf683aac37679` 的普通 [HID callback](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/class/usbd_hid.h)、[USB class、应用消息契约](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/usbd.h) 将 interface readiness 和 class enable/disable/suspend/resume 分为独立正常事件。该源仅用于核对公开 ordinary ABI，不取未知受保护区域，也不把 SDK 可能的调度选项当作本机实际已启用的功能。

从已证明原厂注册的 normal mouse HID class table 与 generic class API 指针单独读取这些已知普通槽，并执行实际普通 wrapper。此前 W152/W154 直接供给了正常 class active 状态，**本轮连接真实的普通 ready callback 代码**：

    普通 class enable wrapper（既有配置选择的标准通知）
      → 置 software active bit
      → 实际已注册普通 iface_ready(true)
      → 正常本类 record lookup
      → ready字节由0变1；另置 existing ordinary marker=1
      → STOP于后续不透明 service 调用前
    普通 class disable wrapper
      → 清 software active bit
      → 实际已注册 iface_ready(false)
      → ready字节置0
    公有 class suspended / resumed wrapper
      → 两个入口各自仅原单指令返回，不改变上述 ready

普通 ready marker 的物理意义未知；不声称它就是 USB接纳/物理完成、主机链路速度或计时身份。Enable 的未知额外 service 不执行、不模拟；notifier/class ready 只证明普通软件状态更新。Generic suspended/resumed 层的两个 no-op **不是 app lifecycle 或真实物理休眠没有行为**。

## 2. 鼠标 app 生命周期的正常状态行为

公开匹配版本的 [USB普通应用消息枚举](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/usbd_msg.h) 前六项顺序为连接电源有效、移除、恢复、挂起、总线重置、配置变化；原厂已知 app handler 的这六条普通静态分支和 native 执行行为与其吻合。这里向**原已定位正常 app 函数**提供合规虚拟 callback 参数，实际消息注册/具体 publisher 并未找到；SDK 普通 context 回调字段静态初始化为0不是证明真实 startup 不注册，也不能从 SDK 的可选 deferred delivery 布局推断 ORCUS 的实际发布线程、到达顺序或重复次数。与此前 receiver 的实际发布FIFO证据不同，本轮鼠标未知这一层。

每个条件均先用真实 normal source/worker 将合法普通 A 纳入 ring、由既有成功端点桩接受（BUSY=1）；再另经真实 source producer 将 B 保留在 FIFO（尚未消费）。原 source 恢复 helper 按其普通逻辑设 source gate/软件时间标记（时间服务为既有fixture）。没有真实 USB cancel/host 交付或新物理事件。

|普通 app 事件链|mode 变化|BUSY变化（只限原外层函数；不透明后继请求不执行）|source gate变化|
|---|---|---|---|
|ready=1，挂起→恢复|2→3→2|1→1→1|1→1→0|
|实际 mouse class disable后无ready，挂起→恢复|2→3→2|1→1→0|1→1→0|
|条件式重复挂起→恢复|2→3→3→3|1→1→1→1|1→1→1→0|
|普通 class disable/总线重置→class enable前缀/配置|2→1→2|1→1→0|1→1→0|
|class disable/移除→连接→class enable前缀/配置|2→0→1→2|1→1→1→0|1→1→1→0|
|同mode2普通配置通知|2→2|1→1|1→1|

在每个所给正常 callback 之前与之后，普通 ring 的全部640B、源FIFO16B、已存在 B 的原 node 与 payload 一致。所检查的 app handler 路径及 normal class ready callback 都**没有调用已知 ordinary report ring reset / 输入 owner suspend / 输入 owner resume helper**。因此先前 W151 已证一般 ordinary shutdown/owner-resume helper 能重置 report rings（并保留某些源owner），不能当作这里每个 USB app 通知必然经过的全局清理。实际外部栈禁用、后续软件请求/worker仍可能改变此观察；本轮没有运行它们，不声称固件永远不清队列。

关键区别：

- 有ready的普通挂起样在原 app 外层发起 e06d6f8 已知 ordinary 后继请求；其在 MASTER V4 仅静态前缀锚，**实际普通 app 直接 caller 已定位**，本次只保留其调用边界，不执行内部。恢复时真实普通 source-gate/time-clear 执行，另去 e06d734 已有不透明后继边界；原外层不直接清 BUSY。此前接收器的已证路径可能清 busy，但不能将其套到鼠标。
- 无ready的普通恢复走另一原正常 mode2分支，实际原外层清 BUSY 及一个已有但用途未完全证实的普通标量，再清 source gate。这里只证普通软件清除，不等于旧报告已经完成/取消、允许盲重发。
- 新确认的 source-gate/time-clear 是原普通 helper 调已有原子 store 后清软件 mark；不是 report ring、源FIFO、线程等待状态或旧 descriptor 身份的清理。
- 条件式重复挂起通知的第二次真实 app 处理会将保存的前态2覆盖为3；恢复时取到3仍处在状态3。恢复仍清同一个普通 source gate/time mark。该结果为限定正常软件事件序列，并未证实设备/底层服务能重复产生这种通知，不做真实触发，不宣称线上锁死。
- 同态配置5原普通路径保持所有已检查状态；实际通用类通知与应用状态机先后关系才是未知关键，不能把软件 visible mode2 当重新建立 report epoch 的证据。

## 3. 目录增量与实际验证边界

|地址（普通局部证据索引）|普通含义|比较跨度|等级|
|---|---|---:|---|
|e0731a8|原注册普通mouse class record lookup|40 B|N+|
|e08053c|真实 iface_ready callback|30 B|N+|
|e0825a4|普通 generic class enable 前缀|50 B|N+|
|e082582|普通 generic class disable|34 B|N+|
|e0824b4|普通 generic class suspended 单指令返回|2 B|N+|
|e0825e6|普通 generic class resumed 单指令返回|2 B|N+|
|e06df48|实际普通 source gate/time clear|22 B|N+|
|e08047c|本路径已有原子 store helper|14 B|N+|
|e0733ac|已有 app consumer 六条普通分支的扩充证据|268 B|N+|
|e06d6f8|此前静态 prefix，现有真实已知普通直接 caller；opaque 请求|32 B|B|

两幅镜像对应范围字节相同；表格长度均为有限比较跨度，不称复杂函数完整源码。相对于 MASTER V4，前八项为新增的独立入口，最后一项为已有不计数锚点经实际 direct caller 证据提升到普通边界，e0733ac 为既有地址增证，共9个独立入口/边界增量（两个单指令返回可证为完整小函数），不是10个全新复杂函数。e073476 只是 e06d6f8 的直接普通 callsite anchor。真实普通消息发布/注册入口未知，未为其造地址、线程或模型。

## 4. 对低延迟/恢复的意义

真正安全的普通输入优化需要合法的 ready/disable、普通 app event的实际来源/顺序、旧 descriptor 的确定取消或交付、source 和 ring/attempt owner 的同一 epoch。BUSY或source gate清除只是局部软件状态，不能推定物理输入已经交付、允许重复提交，尤其不能以迟到完成、任意状态清空或假定恢复成功来降低表面延迟。普通输入 owner 在此前 W151 real native suspend/resume 的已证清理合同与 app 事件并不自动连接，需保留两个概念的差别。

当前最小剩余证据：已注册正常普通 USBD 消息回调与真实 publisher/consumer 行为（不扩大到未知混合分派）；各 class ready 状态由真实配置、suspend/resume和cancel何时更新；app 已有不透明 follow-up 请求的合法普通后续结果/owner归属；同连接普通事件报告接受和实际完成/首次恢复报告。未具备这些证据时不建议改状态机或刷机。

## 5. 复现

    python -B verify_wired_lifecycle.py

固定11项前序普通证据与两份镜像身份，在本机原虚拟CPU fixture 执行每镜像六组、13个普通 app callback，真实类ready/disable及enable前缀、类suspended/resumed no-op、普通 source gate clear，所有可观察结果相同。两次JSON输出一致，所有交付SHA通过。无设备访问、实际USB/RF/传感器事件、未知后续服务执行、物理延迟测量、固件生成或修改。

