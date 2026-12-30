# RECEIVER-SOFTWARE-SYNC-EVIDENCE · 普通接收器的软件发送节拍

固定原厂 Crystal 8K 0.0.1.9 CPURAD 可读 HEX SHA256 `3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3`。范围仅已接纳普通 HID 报告后的合法发送、普通软件 SOF 和 completion。所有 native 运行均为现有本地普通 fixture，非实机；无 RF 时隙/协议、配对、鉴权、加密、保护、权限或未知硬件分析。未执行 DeepSeek 脚本、未刷机/修改固件、未轮询上游。精确 R38 明文尚未比对。公开参考固定 sdk-zephyr commit `1612683d4010b571be79f21d86edf683aac37679`，不主张接收器精确 SDK 构建配置完全证明。

## 1. 新实证：普通8K已经在合法完成后立即接纳下一份，而且 descriptor pool 不止一份

先前的普通 ring worker/completion 原生回放证明完成后会立即尝试后继，但 USB descriptor allocation/final release 仍是桩。此轮将新确认的普通公开 `net_buf_alloc_len` / `net_buf_unref` / pool return 实际原生软件路径接通：

- 原厂普通 motion HID 配置中的 IN pool 初始有 **256 个 descriptor，uninit=256**；实际字段及通用 allocator 的布局与[固定公开 pool structure](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/net_buf.h#L995-L1009)、[标准 HID IN pool 定义](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/class/usbd_hid.c#L714-L739)及[分配逻辑](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/lib/net_buf/buf.c#L215-L325)相符。已知普通 user-data size=10，native descriptor stride=36B。此为固定原厂初始数据，不是当前已安装版本、运行中 pool 占用、或物理缓冲真实性测量。
- 新普通 native entry 0x0E0B5D44 真实标准 allocation，0x0E0B5E40 真实 unref，0x0E0B5CB4 真实 external-buffer descriptor return，0x0E0BFE00 普通 descriptor free generic lock+unref+unlock。正常 IN offer 仍借用应用稳定缓冲，物理 enqueue、lock/unlock、K_NO_WAIT 软件时间换算为明确桩；未调用硬件。原生 allocator/free 本轮未被替换。只供给两份合法普通已接纳 HID 报告，每次 completion 是独立显式给定的本次 report 正常软件事件，不模拟物理 ACK。
- 事件实际顺序：**accept(A) → complete(A) callback → accept(B) → unref(A) → complete(B) callback → unref(B)**。两个 descriptor 原生分配、地址相异、old descriptor 在后继接纳后才返回 pool，普通 A/B 顺序保持。最后2个 descriptor ref=0 真实归还 pool，uninit=254（这是尚未初始化个数，不是剩余容量）。8K 某个真实有效当前 owner completion 后无需再等普通 SOF 就已经尝试下一份，这次新证据进一步验证此时通常不必等待唯一 descriptor 释放才分配下一份。

实际 pool return 只把 descriptor 归还这个已知普通 LIFO；初始 custom destroy callback为空，pool free 对象与普通 source FIFO 是两个独立对象。**不能把 pool free 或 descriptor 可用当作 app source worker 已唤醒**。普通 submit 用 K_NO_WAIT，普通 source worker 并不是在等这个 free pool 的服务。未证明日常 pool 永不枯竭、物理 driver 真正可接纳的时刻、独立失败后 retry ready、或实际 callback/descriptor 所属世代。此前 RECEIVER-BUFFER-LIFETIME-DETAIL 的 teardown 错误覆盖、borrowed buffer 保持所有权和 completion 丢 status 的限制仍成立。

**最低软件延迟建议：** 保留这种当前正确 owner 完成后立即尝试下一份的既有正常8K路径，不故意多等一个SOF，不通过提前 free/清busy/覆写借用缓冲减少表面耗时。这个正常路径已有 native 证据，而非新固件优化或物理延迟数字。

## 2. 新软件 SOF 普通标记层与低回报率的 credit 行为

固定普通 generic HID class callback 表的 SOF slot 已定位到 0x0E0BF664。其正常4条 load 加 call/return 访问注册 ordinary callback，源与[固定版 usbd_hid_sof](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/class/usbd_hid.c#L397-L406)强语义对应。实际普通 app callback 已存在 0x0E0B35A8，本轮通过真实 generic class SOF dispatch 进入之前明确普通的 0x23001D5C alternate-service 前缀。前置 callback 仍为桩，停在旧明确 ordinary SOF 截点，不追未确认的前置/后续逻辑。没有还原 RF 相位或传感器曝光。

在已证合法4K（软件 divider=2）下，空普通队列提供4次明确软件 callback，原厂 tick 实际为 1,2,2,2。随后将一份普通 report 交给既有正常 alternate_push，**第5次软件 callback 即被端点桩接纳**，tick 清0。这不是之前的切率测试，也不重复 R39 模拟 ACK。新性质：原厂低率软件节拍是最小服务间隔+一次饱和可用 credit，不是无输入时仍保持固定绝对偶数 SOF grid；迟到首包可在第一个后续软件服务点尝试，不需等下一个绝对偶数槽。

也即：
- 这份 credit 有普通低延迟意图，可降低空闲后首包等待；不能自动推为真实4K USB绝对相位或曝光同步。
- 如果为了严格软件 grid 要求空队仍消耗已到期 tick，可能比现有 credit 策略多等待一个正常软件服务 slot（在本例第5与第6之间；没有微秒实测）。对于用户以低延迟优先的目标，不建议默认牺牲此性质。
- [公开 HID SOF callback 说明](https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/class/usbd_hid.h#L163-L169)明确软件通知有 jitter/latency，不能将其当实际 USB IN token 或硬件定时器。这不支持真正 SensorLock。

## 3. 真实目前能用的普通事件及不能凭空添加的软件同步

| 普通机会 | 已证可行性 | 可采取的设计判断 |
|---|---|---|
| 新已接受本地普通 report 到来（8K） | 原厂普通 source worker 已证 | 保持普通 FIFO/owner，已有不等待额外 SOF 的路径 |
| 真实匹配当前 owner 的正常 completion | 原厂 native+实际软件 pool allocation/unref已证下一份立即被接纳桩 | 继续使用这类普通机会，不能用跨世代相同 pointer/negative status 推定交付 |
| 普通供给的 class software SOF | 已证 generic wrapper、既有低率 ordinary prefix；本轮证信用 | 低率已有合法尝试；8K普通 alternate-service 不可当独立 ring2 retry。不能复制这个 callback 来盲发 |
| descriptor free pool 可用 | 只证 descriptor 返回其自身 LIFO | 不是 app FIFO 独立就绪事件 |
| class ready true 或软件 USB config/resume | 既有普通 readiness 只改状态，生命周期不证明释放 | 不能据此制造 completion 或直接越过 owner |
| 真正可用的8K独立下一次 retry-ready | **尚未发现新证实的入口** | 需明确 driver 提交可用通知/安全 app 工作唤醒，不能将 SOF/轮询/原始 timeout 当作足够保证 |

8K软件相位对齐若后续有真实公开普通软件接口，首先要求单一正常 owner、同一 transport generation、独立合法 ready-service 和明确失败分类；可使用真实软件 schedule notification 作为线程服务参考，但不能用时间预测覆盖真实 readiness/完成。正常完成→立即下一份已经存在。若想比较严格软件 SOF grid 与 stock earliest-eligible credit，再需要同一时钟的逐事件编号、source-ready/offer/accept/当前owner completion与实际 host IN/ACK，报告 missed/late 次数并保留不同物理事实的证据级别。以前 R31 的批次最后值、R39 的 host token guard 都不测这次新路径的 physical latency；不重复原测试，也不宣称 125us 或其它固定周期的预测结果。当前**没有证据支持部署新的8K独立 wake 或可信硬件相位控制补丁**。

## 4. 复现

    python -B software_sync_native.py
    python -B verify_evidence.py

两组小型普通 native 虚拟组；一组 actual descriptor allocation/free/normal successor chain、一组 actual generic software SOF/ordinary lower-rate credit。无设备、物理总线、固件输出或实际 SensorLock 结论。
