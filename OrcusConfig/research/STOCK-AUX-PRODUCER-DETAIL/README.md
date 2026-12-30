# STOCK-AUX-PRODUCER-DETAIL · 普通辅助 HID 来源边界

## 本轮新增的实证

原厂 ORCUS ZERO 0.0.1.9 CPURAD 与历史 W134 固定可读镜像的已知普通辅助 IN completion，不仅存在静态 callback 指针：**两个镜像的该已注册普通 callback veneer 都是同一条直接 tail branch，目标是一个新的已定位回调边界。** 本轮只比较这条4B指令以及直接目标到第一未知状态分支为止的14B前缀，两份相同。该处后续条件的业务含义、线程/队列归属未证，未跟踪未知分支、读状态表或执行函数。

|已知普通事件角色|地址|有限范围|证据和可计数口径|
|---|---|---:|---|
|普通辅助类 IN completion callback veneer|0xe08059a（原注册指针 Thumb 0xe08059b）|4 B|S：实际单条直接 tail branch；MASTER V3 已有指针 anchor，可升级为正常回调入口，不能称整个 callback 实现已还原。|
|该直接调用目标|0xe06e034|14 B|B：只到第一个未知状态门，明确的正常回调调用边界，不是新确认的 producer 函数。|

此前未跟踪这个普通 callback。现在可确定它并非已知单条返回，而是转发给既有应用层：至此停止，不对其未证明的控制路径作任何推断。该有限证据不表明 USB 完成唤醒哪一个辅助 producer，也不证明任何物理传输完成。没有进行 native callback 回放。

## 普通 producer 与调度：何处仍无法闭环

既有 [W139 普通原生记录](../W139-LAB/REPORT.md) 证实正常 wheel/button event 线程优先级2、motion 6，另外一条被旧研究标记为 macro 的线程6。W139 的20条普通 button dispatch 仅检查五个原生鼠标按键的合法按下/释放，普通 wheel 有独立合法输入映射记录。**这些既有行为均未证某个普通 keyboard/media 按钮映射进入哪个线程/任务。** 所以不能把2或6直接标成辅助 keyboard/media producer 的优先级。

现有独立 [Factory140 普通用户面板](../W140-LAB/README.md) 和 [USB/普通用户设置目录](../STOCK-FUNCTION-MAP-USB/REPORT.md) 未建立独立、合法的标准媒体消费者/键盘按钮映射调用链。已有 control-studio-v3/NativePage.cs:200 的原配置档恢复 UI 提示明确包括“按钮映射”，但只说明这个用户设置类别存在于恢复操作之内，不能据此猜测其 action 类型、编码、可用写入接口和实际 producer/function。普通 HID descriptor 定义标准消费者/键盘报告，也不能推出合法物理按钮如何选择这个 report。

原普通按钮/滚轮 dispatcher 的已证明路径可用于鼠标按键和滚轮，尚无已建立的标准 keyboard/media 普通输入契约可供新的自然输入 fixture；混合未知 action 路线与厂商私有配置保留为 unknown，没有探测 action 值、枚举私有命令或重建键盘注入。**本轮确认标准辅助 producer 的新增入口数量为0，且不伪造普通输入用例。** 这是限定现有公开/正常证据下的缺口，不声称整个固件不存在相应实现。

## 已知 USB 侧关系与低延迟含义

    标准 keyboard/consumer 普通输入 producer                [UNPROVEN]
        → 普通 report construction                            [UNPROVEN]
        → 已知 generic HID class submit                       [旧证据]
            └─ 同 controller mutex → 独立普通endpoint软件队列 [旧8个有限对照]
                   └─ common generic class/driver IN completion dispatch
                        → 已注册普通辅助 callback veneer
                            → 已知直接 target 的有限状态门    [本轮 S/B]
                                 后续事件、执行线程和来源      [UNKNOWN]

已有 [STOCK-AUX-HID-DETAIL](../STOCK-AUX-HID-DETAIL/README.md) 八组合法普通软件对照说明两类普通 endpoint 队列可以同时有未完成报告，提交时共同 mutex 可能出现真实争用但并没有并发时长测量；普通 auxiliary SOF user callback 为 NULL。原类普通 generic driver/类完成机制共享，并不能决定辅助 producer 是独立线程、哪个优先级或真实物理 IN 服务顺序。该研究与本轮不同的证据不可混成实机延迟测量。不要仅据此删除普通键盘/媒体类、更改鼠标优先级或者断言额外延迟。

如果之后有用户自己合法的标准 button→media/keyboard 映射公开源或完整正常入口证据，先核对实际输入映射与 producer 所有权，再进行一次有限的正常映射 press/release→软件报告→不同 endpoint 的回放；应保持普通输出顺序和不干扰其它类。当前没有足够可靠的普通 producer 入口可复现这条链，不盲扫固件或运行未知入口填空。

## 复核

    python -B verify_aux_producer.py

固定9项既有证据/普通UI来源；核对两份固定镜像身份、已知注册指针和以上两个限定源字节范围；前一 MASTER V3 只有该 callback 指针锚、没有这两个独立入口地址。输出两次一致。这不是新的原生或实机对照。未研究保护区域/权限/厂商私有负载，未访问真实设备，未向 Windows 发送输入，未生成或刷写固件。证据等级与目录增量见 evidence.json。

