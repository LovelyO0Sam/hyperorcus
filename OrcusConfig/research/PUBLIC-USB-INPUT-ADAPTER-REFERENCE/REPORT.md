# 公开 Zephyr USB 类源码级普通输入适配器参考

## 结论与适用范围

这次找到公开且可用于**掌握完整源码的自有 USB 类应用**的普通接口：Zephyr/NCS 固定版本的 class request 回调拥有实际 request buffer 和 transfer result，而 generic HID user 的 input_report_done 不带 result。因此源代码可在标准 class 回调处保留归属、结果和实际释放事件，不必等下一整个软件回报周期才尝试提交已排队输入。该接口不等同原厂已提供的私有应用回调，不能猜写到 ORCUS/W134/R38 中。本次只实现主机纯模拟参考，未生成可刷固件或访问设备。

现有电脑 PATH 未找到 clang/gcc/cl/cc，采用 Python 3.13.16，可运行参考 + 下文接口伪 C，不假称实际 C 编译或 SDK 集成。原 W160/ORDINARY-INPUT-SERVICE-REFERENCE 作为唯一逻辑普通报告 FIFO；新增适配器只有一个明确 buffer 租用记录和一个有界已复制完成事件，不另建输入队列、不重做已有 phase/delay 模型。

## 1. 官方固定源码验证的新路径

一次性验证 nrfconnect/sdk-zephyr commit 1612683d4010b571be79f21d86edf683aac37679 的普通公开 API/源码，不读取私有保护材料、不轮询更新。

| 官方固定路径 | 已证普通源码结论 |
|---|---|
| [usbd.h](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/usbd.h#L345-L347) | 普通类的 request 回调参数有 class data、net_buf 和 int err。 |
| [usbd_core.c](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_core.c#L40-L53) / [usbd_class.c](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_class.c#L117-L137) | 非控制端点的正常 request 事件由原 buffer 元数据携带 err，按其 class owner 路由。 |
| [usbd_hid.c](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/class/usbd_hid.c#L113-L143) | generic HID IN completion 不论 err 值均调用无 status 的 user callback 或发 semaphore，随后 free。因此 user callback 参数不足以区分成功/失败。 |
| [hid_dev_submit_report](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/class/usbd_hid.c#L588-L621) | 若没有 user completion callback，函数仅等待 semaphore 后返回0，没有把 terminal err 返回给调用者；同步等待也不是补足 result 的方案。 |
| [普通类 endpoint API](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/usbd.h#L1014-L1074) / [实现](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_endpoint.c#L125-L158) | 类有公开 buffer alloc、enqueue、free、dequeue。enqueue 写入当前 class owner，再进入正式 UDC 队列，仍可因 suspended 等正常条件拒绝。 |
| [UDC request/release 合约](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/drivers/usb/udc.h#L621-L681) / [result 字段](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/drivers/usb/udc.h#L198-L202) | dequeue 释放已 claim 缓冲后产生正常 request event；0返回值本身不能证明回调已处理。err=0 是驱动传输结果成功，不是 PC 应用已消费输入的证据；非零 err 也不统一证明从未传输。 |
| [HID 回调文档](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/class/usbd_hid.h#L87-L180) | 用户回调运行在 USB stack thread，不能阻塞。iface_ready 是配置生命周期，SOF 有软件/硬件抖动；都不能直接冒充每包 ready。 |

精确七份 public source blob SHA 和范围见 PUBLIC-API-PROVENANCE.json。Generic class 可作为自己代码的公开正常实现模板；需要完整正确的合法 USB HID class、描述符、端点和控制行为，不能用私有或未确认的现成 ORCUS 内部接口。这是源码级方案，不是原厂被证实新增接口。

## 2. 最小源级接口契约

一个普通 IN 端点独占一个应用报告 owner。实际应用采用控制器正常分配的 request buffer，填入独立8字节 copy；不借用会被 CPU 改写的单一常驻外部数组。8B copy 是有意的所有权安全成本，不声称物理更快，也不重用 UDC 保留的 user_data 元数据。外部公开 API 的 descriptor 持有期由实际 request 事件裁决。

伪 C 是应用自己的算法，非可直接编译的完整 HID 类：

    // 单一已序列化的应用 owner；只在确有待发且当前可合法尝试时。
    offer(head):
        if not confirmed_active or no_free_lease: retain_head()
        else:
            b = usbd_ep_buf_alloc(own_class, own_IN_ep, 8)
            if b == NULL:
                retain_head(); wait_for_qualified_capacity_event()
                return
            copy_immutable_8_bytes_into_own_request(b, head.bytes)
            bind_unique_report_attempt_before_enqueue(b, connection_epoch, head.id, attempt.id)
            rc = usbd_ep_enqueue(own_class, b)
            reconcile_acceptance_without_reading_released_buf(rc)
            // 明确未接受才本地 free；任何矛盾归属需保留并隔离。

    // 自己的标准 class request callback；不会在这里直接重进 owner 或 send。
    class_request(own_class, b, err):
        exact = verify_live_lease_for_this_class_and_endpoint(b)
        if not exact: return ordinary_ownership_error_to_controlled_recovery()
        notice = snapshot_bound_token_and_result_before_free(b, err)
        notice.free_status = usbd_ep_buf_free(own_context, b)
        publish_bounded_copied_notice_and_wake_owner_nonblocking(notice)
        return notice.free_status
        // 不再解引用 b；不把回调指针作为跨期唯一身份。

    // 应用 worker，确保 enqueue 返回并已登记接纳后处理一份实际 notice。
    drain_notice():
        require_exact_pending_mailbox_object_and_attempt_identity()
        if result == success: retire_logical_report_at_link()
        else: retain_uncertain_logical_report_without_guess_retry()
        if exact_free_confirmed and exact_link_settled and same_active_epoch:
            try_next_existing_head_now_in_same_owner()
        else: keep_lease_or_uncertainty_and_no_new_send()

需要通过受支持的普通 RTOS 唤醒和明确 mailbox 交接提供 nonblocking 发布，且实际目标实现保证一个 request completion 对应一次 buffer release。仅提供真正合格的可尝试事件给原独立 owner，不能当作物理 IN 已到。Buffer 锁定和逻辑 report 可能分别退休。实际 callback 可以先于 enqueue 返回；绑定先于 enqueue、callback 仅复制通知、owner 在返回后再消费，避免同步重入。

**不能用任意旧 pointer 和新 lease 重新配对。** 已经复制了 token 的旧软件通知可按 epoch/report/attempt 拒绝。SDK raw request callback 只携带当前 net_buf 和 err；如果驱动违反正常一次释放合约、释放/重用后又送陈旧 raw pointer，则此接口不能区分，实际驱动必须验证合约，不宣称解决该问题。没有真实匹配 release 时绝不提前重用。多 request chain 未在这个最小方案启用。

公开 API 没有通用的、每次 pool 容量恢复或所有失败重试的独立 ready callback。正常成功释放让自有、单端点独占 owner 恢复本地尝试资格，不等于总线 ready；allocation 或 enqueue 明确拒绝时同一 head 保留，等待应用实际有据的额外 capacity 事件，不忙等，也不伪造 SOF。没有该事件时无法保证任意失败后的时限。恢复跨 epoch 还需实际旧 lease 已释放、logical owner 已确定、来源 quiescent 与中立状态；outer disable/dequeue 返回成功、iface_ready 或 scheduler yield 均不是 fence。

## 3. 小型新增真实因果顺序测试

这里全部为纯软件确定性事件，不是 ORCUS 实测，时间数字仅代表同一虚拟应用事件时钟。

| 测试 | 结果 |
|---|---|
| 普通 wheel、press、XY 入现有唯一 FIFO，旧 request 完成且确认free | 下一已有 head 同 worker 在虚拟42时尝试，不等新的 phase；随后52时尝试第三份。旧数据期间保持不变，缓冲号复用前已释放；已复制旧 token 及非 mailbox 归属的同 token 通知均拒绝。 |
| completion 在 enqueue 返回之前的正常时序 | 先登记后复制完成通知；返回提交结果后才处理。释放一次，未重入/未提前推进逻辑报告。 |
| outer disable 成功但实际 dangling request 尚未回调 | 旧缓冲仍被持有；直到匹配 request error 到达才释放。即便 free 成功也保留逻辑未知、禁止重试/跨 epoch。 |
| allocation 拒绝、enqueue 拒绝、独立 capacity 事件 | 失败后不忙等、不消费 head，本地已分配缓冲释放一次；重复 capacity event 不加尝试；后一明确合格事件才再次尝试。 |
| 驱动结果成功而 buffer free 失败 | 逻辑 link 成功可退休，存储隔离不再使用，后续 wheel 留存，不产生新发送。 |
| 停止后旧匹配 request 成功释放，再启用新 epoch | 原旧 owner 确切耗尽才能启动；复用 descriptor 后已复制旧通知不消费新报告。 |

6/6 组通过；既有 ORDINARY-INPUT-SERVICE-REFERENCE 的三组跨功能回归仍通过。现有 single owner 的遗留 terminal 字符串 delivered 在本适配器中明确指驱动 link result success 的逻辑退休；公开快照只显示 link_success_count，不输出主机交付计数，host_consumption 始终 not observed。

## 4. 当前部署限制

这是用户拥有完整应用源码且可以按公开 SDK 合法构建标准类时的可行普通软件设计。未验证 ORCUS 当前真实 driver/回调控制、构建配置和原厂 private app 对 class request 的完整可用契约；未真正编译 C、未连接USB、未产生固件。不能在 W134 上把伪 C 或这一 status lease 引入固件、不能把现有 no-status HID callback 当可靠终态。保持原115µs共享 timer 和 scan/maintenance 不变。W160 已有的软件 phase hint 可继续独立记录、失效不阻止普通输入，本方案没有实现真实 SOF timing、光学帧锁或实际低延迟实测，也不声称硬件 SensorLock。

复现：python -B verify_adapter.py。仅本目录文件，固定既有输入 owner/receiver 生命周期资料 SHA；不改既有目录、不运行未审查代码。

