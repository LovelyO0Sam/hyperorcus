# STOCK-BUTTON-RECOVERY-DETAIL：普通按键 pending 补偿与停止清理

## 新的可证结论

前一份按键时序研究只证明 pending 状态会暂时拒绝后继边沿，尚不能判断后继真实转换是否被恢复。本轮定位了实际原厂普通延后工作回调注册、回调上的再观察/补偿，以及普通 shutdown 清理。原厂 0.0.1.9 与 W134 的所有选定代码段及独立 native 观察一致。没有访问设备、GPIO、真实定时器、权限，未改固件、未刷机。

**结论一：六个原厂普通按钮延后工作回调确实具有 pending 后继状态补偿。** 对已经映射的按下，如果 release 发生在映射后的 pending 窗内且没有新的外部 edge callback，下一次正常延后工作观察到 release 可以再次调用 continuation，从而恢复 release。相反，在已经映射的 release 后的 pending 窗内，观察到 press 可以重新调用普通 edge 入口。两种补偿仍遵循原普通前确认等待和 Rapid 条件，不是强行抢占或直接送 USB。

**结论二：另四个普通读取型回调在 post-release 后补偿 press 时会再读一次。** 首次观察为 press、第二次已变回 release 时不会映射假按下。两个 Rapid 槽对应普通缓存型回调，使用缓存观察，不是同样的二次读取策略。尚不知道物理输入何时更新缓存/实际采样命中率，不能断言实际所有短脉冲均被记录。

**结论三：原正常 shutdown 确实有普通按键工作取消与记录清理。** 主 shutdown 的明确普通 callsite `e06d5dc` 调用 `e06abe8`，先请求取消八个原工作对象，然后将正常记录 2..7 的边沿 latch 恢复到 idle、accepted/pending/辅助状态清0。它不是全部8个物理按钮的完整清理证明：这段循环不清0/1，后者的其他原重臂路径未执行。普通工作取消不是已证明的同步 join，已在运行中的回调是否能跨恢复必须另证。

**结论四：合法 profile 切换并不会通过其普通 index 更新立即取消已映射 press 的 pending。** 随后 release 补偿对新的活动 Rapid flags 和当前 delay cache 再执行原条件。配置的物理应用世代、实际重臂/按键映射一致性尚未知，本次不是实际错误频率的测量。

## 1. 是实际注册的普通工作回调

原 ordinary workqueue setup `e06ab28` 依次调用八个原初始化 wrapper（另有其他合法普通工作，不展开）。每个 wrapper 的原 `e08599e` 初始化函数直接把对应 function pointer 写入其已有普通 work 对象。离线执行全部八个纯初始化入口，实际读取各已初始化 callback 字段及初始 software work flags，原厂/W134 一致。六个普通 `button_continuation_schedule` 路由的原 work 对象与对应初始化一致；shutdown 清理又取消同一组8个对象。这使六个补偿函数不是孤立出现的未注册片段。

| 类型 | work init wrapper | 原回调入口 | 本次验证 |
|---|---|---|---|
| alternate rearm 0 | e069ca4 | e06a104 | 初始化 native，callback body 仅静态边界 |
| alternate rearm 1 | e069cb4 | e06a224 | 初始化 native，callback body 仅静态边界 |
| Rapid 对应缓存型 1 | e069cc4 | e06a358 | 原已注册 callback native，缓存逻辑观察为 fixture |
| Rapid 对应缓存型 2 | e069cd4 | e06a3a8 | 同上 |
| 普通读取型 1 | e069ce4 | e06a3f8 | 原已注册 callback native，普通读取 API 边界 stub |
| 普通读取型 2 | e069d78 | e06a450 | 同上 |
| 普通读取型 3 | e069d88 | e06a4a8 | 同上 |
| 普通读取型 4 | e069e88 | e06a500 | 同上 |

两个 alternate rearm callback 含不同原硬件重臂行为，未执行相关代码或推断实际引脚。其 callback 注册和清理身份已证，不外推上述六个普通 callback 的重复读取语义到二者。

## 2. 高层普通补偿语义

两个缓存型本次直接观察已有逻辑状态；另外四个调用原普通读取边界，以下仅将其结果视为0=候选 press、1=候选 release。不解释为物理 GPIO 电平或实际 L/R 槽。

```text
ordinary_registered_continuation(work):
    observed = original logical input observation
    result = original continuation(button_id, observed)
    # result==3/4 are pending clear cases for accepted pressed/released.

    if result == 3 and observed indicates release:
        original continuation(button_id, release)
        # Existing release gate (ordinary pre-confirm or matching Rapid)
        # runs normally. It may schedule confirmation rather than map now.
    elif result == 4:
        if this is a read-type descriptor:
            observed = original logical input observation again
        if observed indicates press:
            original edge(button_id, press)
            # Existing press gate runs normally.
    else:
        return to original work machinery
```

第一次 continuation 清除原 post-accept pending，不凭空生成另一事件；第二次 continuation/edge 是原厂特意补偿同一 ordinary button 状态。普通前确认启用时按其 delay 调度，Rapid 匹配时可以在该 callback 立即映射 press/release。但是真实 USB/RF 消费、实际机械采样及工作调度延迟仍未测量。整个短暂 press/release 完全发生在两个观察之间且结束回到同一可观测状态时，这些回调没有恢复全部中间历史的证据；同级观测不会凭空生成事件。这是观测信息限制，不把它描述为已有物理丢按 bug。

## 3. Native 普通序列回放（两幅镜像独立）

真实 native ordinary work 初始化入口产生的 callback 指针用于调用**已注册**六个普通回调；没有发后继外部 raw edge 事件，单纯改变合成的下一次普通观察并调用原 work handler。work 真实投递时刻和逻辑观察来源为 fixture，外层普通 GPIO read API 不执行。

- 六个普通 descriptor 各一组普通非零前确认 delay；两 Rapid 匹配 descriptor 各一组合法 Rapid 开启，合计8组完整自然短按、后继释放、再按；50个实际普通 edge/work handler 观察节点。所有组普通映射序列恰为 press, release, press。在 release/re-press 窗内均不给新外部 edge callback。
- 两 Rapid 匹配槽在 pending 到期观察变化时直接映射对应后继事件；普通非零前确认时，同一原回调只安排 219 tick release 或 157 tick press 的合成前确认，下一既有回调确认才映射，未跳过其既有 delay。
- 四个读取型的二次读取反转否定对照：第一次 continuation 观察 press，清除 post-release pending 返回4，第二次 read 观察 release；native 不再进入 edge，不映射假 press，后续一个独立合法外部 press 才正确映射。
- 六个普通同级观察对照：pending 到期仍观测之前已 accepted 的 press 时，仅 clear pending，不增加映射。若完整中间脉冲未被观察则无法区分于无脉冲，非物理回放。
- 合计2个合法 profile switch 场景：旧 profile Rapid1 已映射 press，普通 profile2 index 切换后关闭 Rapid1，原 pending 仍在。后继 release 由原 callback 补偿，未缓存应用时调用旧合成前/后 release 7/3（219/94 ticks），执行原普通 cache copy 后调用新 13/6（407/188 ticks）。这是明确普通软件路径，但并未执行完整物理 profile apply，也未证明真实配置交错的频率、实际按钮映射应属于何代。

以上数是合成普通 RTOS tick 参数，不是实测时间，也不宣称 click-to-HID 延迟。

## 4. Shutdown 清理：明确效果与保留边界

原 W146 只验证普通 SPI teardown 之前安全范围。本轮**静态**确认原 shutdown 后续存在正常普通 callsite `e06d5dc -> e06abe8`。独立 native 回放的是 `e06abe8` 的普通纯软件清理前缀，停止在后续其他物理服务之前。

```text
ordinary_button_stop_cleanup_prefix():
    for each of the eight existing button work objects:
        original cancel(work)    # existing timeout and queued work cancellation
    for normal_record in records[2..7]:
        normal_record.edge_latch = idle
        normal_record.accepted = released
        normal_record.post_accept_pending = false
        normal_record.auxiliary_pending = 0
    # Original later services not executed.
```

第一组 native 清理：原 state machine 产生两个已映射 pending press 及四个等待前确认的普通记录；work delivery fixture 未实际插入真实 timeout list。执行正常纯清理前缀，实际调用八个原 `e0859ba`，六个记录确认为 idle，并且下一合法虚拟普通 press 从清洁记录重新走原前确认。不是实际 resume 或物理第一次按键的证明。

第二组更进一步：不 stub 原 `e07db68` work submit，只把底层原 timeout-list insert 作为普通边界。两份实际普通 press 分别产生已映射 pending 和待前确认，native work timeout marker 从初始化 0x100 变为 0x108。原清理按顺序调用正常 timeout-cancel helper 并实际尝试 unlink 对应两项；因 lower timeout-list insert 是 fixture、没有连接真实 timer list，走原 no-link branch。两者 native marker 复位 0x100，记录也清成 idle。**实际已链接到 RTOS timeout list 的节点取消、已执行工作同步退出、真实恢复事件及跨 epoch callback 未在本次模拟。** 原 cancel helper 的 native code 调两个 cancellation routine 后返回；调用方不检查是否已 running/同步完成，不能据此声称已完全闭合跨恢复所有者。不要移植或随意增加全局清空。

原另一个普通 startup prefix 初始化8个记录的 latch/pending，并调用 ordinary workqueue setup；这不是证明每次 resume 都重新走该 startup。没有实际 profile/恢复中途插入任意物理事件，无依据声称新的 race 或实际断连丢按。

## 5. 可复核文件与后续适用范围

本轮索引25个 scoped code segments，其中24个独立 ordinary routine/entry（有些仅前缀或边界，不称全函数）及1个 shutdown mid-function call anchor。原厂和 W134 段完全相同，范围/hash 逐项记录。其识别依赖既有 button timing 和 W146 普通路径，不重复上一轮48组延时换算。

`python -B verify_button_recovery.py` 两次结果完全一致。每幅镜像 8 个原 work init、8 组完整补偿/50节点、4组二次读取反转、6组同级观察负对照、2个普通合法 profile pending 场景、1个原纯软件清理和2个 native timeout-pending marker 清理。没有实机时长、没有设备访问、没有固件或回退候选。

此前担心“pending 内后继转换完全不补偿”的说法应修正：对这六条普通已注册软件回调，**已存在正常补偿**，故没有理由从代码直接宣称漏键，更不应简单删除 post-accept pending。用户需要的最低延迟仍应保持普通正确状态与现有 rearm；若实际物理短脉冲捕获/恢复不良，需要同一版本下实际普通输入观测时间、callback 递送与 host report 合法测试。两个特殊硬件 rearm 路径、缓存真实更新时间、真实输入边沿及跨恢复完整交付仍 unknown。
