# ORCUS 有线普通输入覆盖地图：原厂 0.0.1.9 / W134

**范围**：仅鼠标 37B0:0042 的正常有线读取、排队及报告完成。不是整机反编译、受保护镜像分析或物理测量。没有运行设备命令、写固件或修改控制面板。以下 A 为本轮直接镜像核对，B 为既有已保存的局部原指令回放及源码，H 为历史实机观测。

|阶段和所有者|结论及复核入口|不能从这里推出什么|
|---|---|---|
|mode4 计时中断 → 采集|[W145 audit.py](../W145-LAB/audit.py) 第69–92行；IRQ 0xe06dce8 → selector 0xe072a7c，descriptor +0x43 → 0xe07efbc。原厂/W134 相同；非空 descriptor 时启动 SPI，而不是直接发送待发 XY。W149 的原厂 8K 设置为 115 µs 内部 timer。B|配置回报率并不是实际 USB 速率；timer dispatch 不是实际曝光时间。|
|SPI 完成 → 生产者 → motion worker|descriptor +0x47 → 0x0e07eee0。W112 的启动路径 112→108 个执行指令，CS-low→START 独立路径仍 67；W134 的 8 槽通知绑定 XY/status；每第九次积压触发既有 purge，之后 worker 可交付与只来一份时相同数据。B：[W112 README](../W112-LAB/README.md)、[W134 test134](../W134-LAB/test134.py)、[W157 audit157.py](../W157-LAB/audit157.py) 第60行起。|指令数不等于延迟。报告不能追分丢掉的历史、物理曝光或逐次 SPI 时间。|
|motion worker → 普通 USB 消费者|正常 motion worker prio6；普通滚轮/按键 prio2 与之独立。原普通源节点由堆分配，FIFO交给 prio9 的 USB input owner。W112 的局部 16B record 初始化不是整份堆节点或 USB 数据包的大小。[W145](../W145-LAB/REPORT.md)、[W149 producer_templates](../W149-LAB/audit149.py)、[W151](../W151-LAB/audit151.py)。B|不能用模型的工作线程顺序或平均 FIFO 深度算峰值尾延迟。|
|有线 USB ring → 提交|25 个队位；FIRST 0x0e06e0d8，提交共用稳定 8B 缓冲和 busy。独立直接按下合法时可绕过 ring；故环首与在途描述符不一定是一份报告。B：[W154](../W154-LAB/REPORT.md)。|即便 queue 非满，亦不能仅由 busy 推出完成对象归属。|
|并行 SOF 服务，不是串在数据链中|IRQ 软件通知 → 0x0e077294 type5 → driver worker 0x0e0772dc（prio−8）→ class wrapper 0x0e0824a6 → 鼠标 SOF callback 0x0e080596 (bx lr)，另两类没有钩子。driver 先处理已完成列表；这不是独立的 SOF 定时 SPI/重发。W134 没有继承旧 W74 四个 tap。B：[W152](../W152-LAB/audit152.py) 第32–89行、[W156](../W156-LAB/REPORT.md) 第31–39行。|W74 30 s 的 3,749 个稀疏回调观察只是旧构建实测 H；不是 W134 或 SPI START、物理 IN 或曝光的实测。|
|完成所有者|type6 由 driver → 0x0e082000 → class 0x0e0824ec → app 0x23004ea8 / 0x23002c5c，app 只用 busy 和环深度决定是否弹出，不能鉴别直接发送与 ring head。B：[W154](../W154-LAB/REPORT.md) 第11–17行。|真实 USB/Jitter、实际报错频率、用户端端到端收益均未测。|

## 独立新增镜像证据：软件 8K 模式与实际 USB 服务节拍不是一回事

A：本轮对两个固定 SHA 鼠标镜像独立解析，沿已知普通静态配置类走指针，而非在整个镜像扫描相似字节。两张速度列表都绑定 0x23006ff4，USB class API 中已知描述符选择函数 0x0e0824b6（16B）从 HID 配置 0x0e08993c 选两张表。speed 0 → 0x2300701c → endpoint 0x230079ef；speed 1 → 0x23007008 → endpoint 0x230079f6。都属于 Boot Mouse 接口，两份 endpoint 模板是不同对象、相同 7 字节 `07 05 81 03 08 00 01`，是 interrupt IN、8B、bInterval=1。本轮读到的是初始模板，不是活动总线，未验证枚举是否动态改过描述符。

[微软：USB_ENDPOINT_DESCRIPTOR](https://learn.microsoft.com/zh-cn/windows-hardware/drivers/ddi/usbspec/ns-usbspec-_usb_endpoint_descriptor)：相同 bInterval=1 在 full-speed 的名义服务间隔为 1000 µs，在 high-speed 为 125 µs。只凭面板 8K、静态模板、HID 报告长度、一个 0..124 µs 回调或端口标称 USB3 均不能判定当前协商速度。例：FS 与 HS 的 SOF 均可位于 1000 µs；1100 µs 的回调对于二者的最近 SOF 都可以是 100 µs，仅一个样本不能区分。这不是发现用户的设备真的降速，也不否定 W74 那次 30s 统计。W152 的 0/1 速度本来就是 fixture；W153 两种 fixture 均手动设置 endpoint 0x81、8B、interval 1：软件通过并不能作为总线速度实测。

**可立刻用的软件改进**：`audit.py` 附离线验收分类器，只允许带同次连接的 host 已协商速度及活动鼠标 interrupt IN 描述符的 HS 日志进入“可比较 8K”组；FS/未知/重连/源不匹配分组拒绝。不是固件驱动，不作为锁相启动指令，不加 IRQ 工作。检查的是时序比较的先决条件，并不证明低延迟、逐帧采样或无丢包。

`python -B audit.py` 核对两个镜像及其原选择器指令，执行 11 个分类用例。可选 `--classify-json <文件>` 只读已采集记录的摘要；不自动获取、不信任为独立认证。示例字段：vidpid=37B0:0042, capture_epoch=connection_epoch=该次连接标识, speed_source=negotiated-active-link, speed=high, descriptor_source=active-mouse-interrupt-in, endpoint_descriptor=07058103080001。必须有同次同设备证据才填；没有就返回未知。无设备端代码或新增部署包。下一步可以把此验收条件接到主机面板，只展示“软件采样时序比较资格”；导出记录时一并保存连接标识、实际速度与 endpoint 来源，原有无这些字段的历史日志不能回填。
