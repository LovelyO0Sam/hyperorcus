# RECEIVER-BUFFER-LIFETIME-DETAIL · 普通接收器借用缓冲的结束条件

原厂可读 Crystal 8K CPURAD 0.0.1.9 固定 HEX SHA256：`3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3`。接续 DOT-POST-DEEPSEEK-RECEIVER 已验证的普通 HID external-data net_buf；只检查其正常已接纳 report 的 USB 软件生命周期和固定公开 SDK 普通接口。仅普通原厂局部、明确虚拟桩；不进入未知物理控制器、实机、RF parser/配对/鉴权/保护/加密/权限等；未运行 DeepSeek 脚本、生成或修改任何固件。R38 精确明文映射未建立。公开参考使用不变的 sdk-zephyr 1612683d4010b571be79f21d86edf683aac37679，接收器精确 build config/自报 SDK commit 仍未单独核实。

## 1. 新确定原厂普通 teardown 的调用链与关键错误覆盖

此前 RECEIVER-LIFECYCLE-DETAIL 真实普通 USB app callback 的下层 stack-disable 是桩；本轮进入已知的 **通用正常配置清除软件层**，在物理控制器和调度接口前停止：

- 0x0E0BE974 普通 `usbd_disable`：先锁，调用实际 `usbd_config_set(0)`，再调用下层 `udc_disable` 边界，清软件 enabled，返回后者状态。原始 0x0E0BE988 的配置返回值被 0x0E0BE98E 下层调用替换，0x0E0BE996 保存后者。与[固定公开 usbd_disable 源码](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_device.c#L296-L321)一致。
- 0x0E0BEF9A `usbd_config_set`：有普通现行配置时经正常 config lookup、0x0E0BF36C 接口 shutdown；保留 shutdown 状态并清旧配置、逐 class 调 disable callback。即使 shutdown 返回错误仍更新这些逻辑状态，并最终返回该错误。[固定公开 configuration reset/set](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_config.c#L55-L132)。
- 0x0E0BF36C 已知普通 `usbd_interface_shutdown`：按已 active endpoint bitmap 走正常 endpoint disable helper；遇下层错误即返回。[公开接口 shutdown](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_interface.c#L103-L132)。
- 0x0E0BF4DC `usbd_ep_disable`：成功 endpoint-disable 后清 active bitmap，再请求 endpoint-dequeue；成功才调用单次 scheduler yield 边界。真正内层取消与调度不执行、不猜。[固定公开 endpoint disable](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_endpoint.c#L32-L53)。
- 通用 0x0E0BFDBA `udc_ep_dequeue` 的静态软件分支与[固定公开 UDC generic dequeue](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/drivers/usb/udc/udc_common.c#L554-L590)相符：普通空队列成功返回，否则委托已有控制器 callback；其实际行为未进入。固定[UDC 公开契约](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/drivers/usb/udc.h#L601-L618)明确最终释放已占用传输缓冲时才通过普通 endpoint-request 事件交回；发起 dequeue/单次 yield 并不能替代应用层确定实际回收事件。

### 两组新 native 普通软件对照

独立虚拟 fixture 仅有 one normal configured HID class/IN endpoint 和之前已证真实 external-data descriptor 借用的合法8B report。进入实际普通 stack-disable/config-set/endpoint-disable/class-readiness 原厂代码。所有下层 endpoint/driver/cancel、锁、scheduler yield 均明确 stub；不模拟实际取消或是否发送到主机。此前生命周期测试的 3/3/2、旧完成回放、率切换等均未重复。

| 下层普通 dequeue 返回 | 实际 inner config_set 返回 | 实际 outer usbd_disable 返回（controller-disable成功桩） | 其他真实普通软件状态 |
|---:|---:|---:|---|
| 0 | 0 | 0 | endpoint bitmap清0；调用yield边界；config=0；enabled=false；ordinary ready=false |
| -5（普通 API 错误对照） | -5 | **0** | bitmap清0；不调用yield；config=0；enabled=false；ordinary ready=false |

两组均未提供下层完成、释放或调度，实际普通 ring 全640B未改变，busy=1，借用的 external descriptor/data pointer和8B内容仍在 fixture 中保持，未观察到 ordinary completion 或 descriptor release。不等同于实机取消后一定未完成；这个对照严格证明 **不能根据外层0、软件清位/ready=false 证明下层 cancel 成功或其回调已处理**。-5 是否在此设备实机出现、何时出现仍未知。新实质结论是通用栈真实的下层错误覆盖，而不是声称必然丢输入。

## 2. 精确普通所有权判定

必须区分三种状态：逻辑 report 所有权、外部借用 storage 是否仍被传输引用、是否实际交付给主机。不存在安全地把这三者合为 busy 位的依据。

| 普通事件 | 能否结束此次 storage 占用 | 逻辑 report 是否已交付 |
|---|---|---|
| 明确未接纳（class inactive、分配失败、明确未进入 endpoint 所有权或明确拒绝） | 该次 offer 无持有；已有其他未结束 owner 不受影响 | 未交付本次；保留逻辑队头，后续有已证合法服务机会才 retry |
| 已成功提交 external buffer | **否** | 未证明，仍持有 storage |
| 实际、身份确认且对应本次 in-flight owner 的普通驱动释放/IN completion | 可结束该次借用；不能利用不确定/仅相同 pointer 的回调猜 owner | 只有有独立明确状态证据才能判定；native 普通 HID callback 不带 status |
| 普通 ready=true/false | 否 | 未知/此前 owner 不变 |
| app suspend/resume、reset/configuration、VBUS remove 软件回调 | 否；要求实际释放事件 | 未知 |
| config reset、endpoint-disable、dequeue success、scheduler yield、stack-disable return0 或 bitmap/status 已清 | 否；不是单一报告的已确认释放 fence | 未知 |
| 下层 dequeue/cancel failure、旧或无法区分 owner 的 completion | 不应提前结束；保留不确定 owner，等待明确回收证据 | 未知，不可盲目重试或丢弃 |

固定 [HID input callback API](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/class/usbd_hid.h#L146-L153) 的普通接口描述输入完成，但[实际 generic HID IN request 源实现](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/class/usbd_hid.c#L124-L133)没有将 lower status 传给该 app callback；与以前 STOCK-FUNCTION-MAP-RECEIVER 已证原生 status0/-5/-1 同一 app callback 完全一致。既有真实 callback 使用同一 stable pointer，因此仅凭 pointer/软件busy 在跨状态期间不能证明报告身份。完整 driver callback/cancellation event -> actual app route 尚未建立，故不能把普通 app completion 误当主机 ACK 或无歧义 cross-epoch 回收。

## 3. 独立 ready/wake 的具体阻点与修复前提

原厂 0x0E0BCFE6 普通 readiness callback 经 class record lookup 后只改变 ready byte，ready真时设另一个已知状态 byte；原厂 0x0E0BCFEA 是唯一直接 call，后续没有普通 FIFO get/put、completion 或独立发送服务 call。先前 receiver native 对照 readiness 保持 ring 与 busy。公开 HID class enable/disable 也只通知 readiness，额外 OUT 工作不是本普通 IN 路径的独立 wake。先前普通 notifier 为另一个 delayable-work reschedule 对象，不证实能唤醒 indefinitely-waiting source worker。

建议普通可靠性契约：成功接纳后将 report bytes 与同一逻辑 owner 冻结；切率/状态转换先暂停新的接纳，再等待已知当前 owner 的回收/完成，逻辑交付不明确则按明确策略保留不确定状态。若确有普通 teardown 源码，可保留两个下层状态而不将前一种错误吞掉；但此举仍不构成真实取消 fence。要落实到该原厂版本，必须确认 actual driver 普通 release event 的 descriptor/cancel 状态和独立服务机会；不能用此报告推断未知底层、强行 re-enqueue、补造报告、提前释放或修改固件。

本轮新增原厂普通软件路径证据，不提供新固件、物理 latency/SensorLock 或现行R38实机结论。

## 4. 复现

    python -B lifetime_native.py
    python -B verify_evidence.py

两组轻量普通原厂软件路径，明确边界。不访问设备，不执行 DeepSeek 未审脚本。保存 native-evidence.json、scope.json 与固定输入 SHA。SHA 不是厂家签名。
