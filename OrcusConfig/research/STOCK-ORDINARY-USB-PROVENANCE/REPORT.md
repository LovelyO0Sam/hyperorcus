# STOCK-ORDINARY-USB-PROVENANCE · 原厂普通 USB/HID 路径的精确 SDK 来源对照

范围：stock ORCUS ZERO 0.0.1.9 CPURAD 和 W134 的**正常鼠标/标准辅助 HID 类**。本轮从已明确定址的普通入口和现有有限原生回放出发。FLASH-MOTION-LAB/sdk/PROVENANCE.md 记载原厂自报 Zephyr v4.1.99-1612683d4010 / NCS v3.1.0；本机该 SDK 文件夹只有 GPIO/SPI/GRTC 等必要源码，并未安装完整 USB SDK。故一次性阅读固定 commit `1612683d4010b571be79f21d86edf683aac37679` 的官方公开普通 USB 各文件所需区段。没有更新任何其他鼠标上游，没有下载二进制、没有编译 SDK 或重建原厂工程，没有访问设备、修改固件、执行硬件驱动或私有配置内容。

**结论：21 项现有普通地址获得可追踪的 SDK 源级语义对应；其中14项有强 ABI/行为依据，4项前缀或部分匹配，3项仅角色近似。新增一个独立普通入口 `e0816f2`，完整三指令状态 getter（10 B），V4 未登记；其他20项为既有入口的源级语义增证，不重复计数。源代码契合不代表恢复了原厂源码，更不代表整个固件完全反编译。**

## 1. 普通源码索引

实现来源全部为不可变版本。下面不含厂商私有 report 内容，不以动态枚举结果或底层硬件能力代替源代码。精确函数名候选、地址、匹配理由和可点到源码行的完整版列在 `evidence.json:source_mapping`。

|普通层|原厂普通已有地址|源级参考|
|---|---|---|
|HID 用户注册|e08271e|[hid_dev_register](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/class/usbd_hid.c#L581-L619)|
|HID descriptor 选择|e0824b6|[usbd_hid_get_desc](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/class/usbd_hid.c#L454-L465)|
|普通 SOF、class enable/disable、suspend/resume|e0824a6 / e0825a4 / e082582 / e0824b4 / e0825e6|[generic HID class callbacks](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/class/usbd_hid.c#L398-L453)|
|普通 HID 8B report 提交|e082684|[hid_dev_submit_report](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/class/usbd_hid.c#L548-L580)|
|普通类 IN 完成|e0824ec|[usbd_hid_request](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/class/usbd_hid.c#L105-L134)|
|已定位普通 class owner 路由与注册|e082000 / e082086|[usbd_class_handle_xfer](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_class.c#L111-L129)、[usbd_register_class](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_class.c#L279-L322)|
|普通中层端点提交与暂停状态|e0823c6 / e0816f2|[usbd_ep_enqueue](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_endpoint.c#L126-L140)、[usbd_is_suspended](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_device.c#L212-L215)|
|controller 通用软件 submit、enable、init|e082bac / e082c8a / e082d1c|[UDC enqueue 通用软件 API](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/drivers/usb/udc/udc_common.c#L514-L554)、[enable/init](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/drivers/usb/udc/udc_common.c#L666-L745)|
|USB 栈普通线程注册、类 SOF 通知，event carrier/worker/init 角色|e077470 / e081a80 / e077294 / e0772dc / e077504|[usbd_core.c](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_core.c)|

[公开 HID 用户回调类型](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/class/usbd_hid.h#L81-L170) 的 iface_ready、input_report_done、sof 声明与实际已知原厂指针槽相符。[普通 class API 和不同速率节点类型](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/usbd.h#L309-L393) 也与已观察到的独立 FS/HS 节点、共同类对象、正常回调一致。这里只对照普通字段与普通函数，不解释不在范围内的成员。真实公开 SDK source symbol 匹配度高，但无 ELF/map/Kconfig 或可重复编译证据，不能称位级编译来源确定。

## 2. 三项新增可复核结论

### A. HID descriptor 模板的零长度不是运行态缺陷

之前 static map 的普通 HID descriptor report length 初始皆为0，不能证明实际出错。精确 SDK 原普通注册在保存回调/descriptor 信息时也填写 report descriptor 的长度。本轮在真实 stock/W134 的相同已知入口做原合法普通 registration，并由真实 descriptor 选择器读其 FS/HS array 指向的同一个普通 HID header：

|普通类|静态长度|实际 native 注册后 FS / HS|
|---|---:|---|
|鼠标|0|91 / 91 B|
|标准辅助类|0|163 / 163 B|

两幅镜像均相同，四个合法注册组合通过；callback、report descriptor 指针和长度一并更新。本轮仅检查标准类 descriptor header 和注册状态，不读取辅助私有报告内容，不重演标准 report parser、没有传输任何辅助输入。原来初始0不构成活动 USB descriptor 缺陷；真正连接的速率、接口/端点分配仍未知。

### B. 类已启用并不等于此刻可提交：普通暂停状态的实际 getter

从已知普通中层 enqueue 的此前 stub 边界 `e0816f2` 只进行限定静态读：完整三个普通指令读取公开 SDK 对应的 USB context status.suspended 位并返回，10B，stock 与 W134 字节相同。公开 [usbd_status](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/usbd.h#L229-L241) 和 [usbd_is_suspended](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/usbd_device.c#L212-L215) 与该实际普通 getter 一致。

本轮在原已知合法8B普通 mouse submit fixture 中不再 stub 该 getter。只供应普通虚拟 context 已初始化/启用和 suspend bit（已经由源码类型及上述 getter 确认；非设备操作），class active 保持。实际原层 submit / allocation结果处理 / suspend门禁执行原 Thumb；底层分配、软件 controller enqueue接受以及free仍为此前明确 fixture，不伪造物理完成。

|context 普通挂起|actual getter|submit返回|已知下层 fixture 事件|
|---:|---:|---:|---|
|0|0|0|分配→接受入队|
|1|1|-1（对应普通 EPERM）|分配→释放；未 enqueue|

同样两镜像共四种正常分支，结果完全一致。**不能只凭 app mode2、class启用或 iface_ready 去判断暂停门槛、传输已交付、可安全重试。** 这是正常 USB software API 状态契约，不是硬件实测，不用于控制实机。已知公开源码在正常 resume 会恢复软件暂停状态，但当前实际 ORCUS 栈中该事件发布者、完整时序和旧传输取消/恢复合同仍未证实。本轮没有追执行未确认的 driver/publisher/配置路径。

### C. 完成 ABI 的局限在正式 SDK 也存在

[公开 HID callback 类型和 submit 合同](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/class/usbd_hid.h#L147-L200) 区分应用 report_done callback 与同步等待。官方 class 普通 IN 完成实现会向注册 callback 提供设备及原 report buffer；它**不向该 callback 提供下层 transfer 结果参数**。正常 IN 的源码条件甚至并不以 err=0 作为这个通知的前提。原生 W154 已证原普通完成链在正常 error status fixture 时同样调应用 callback，应用看不到带可靠交付语义的 status。官方中层 class owner 仅定位收件类并非一份 app ring record owner；普通 HID 提交关联报告缓冲而不是自动复制出每份应用报告所有权。故以下区分是源级证据，不只是原反编译遗漏了一个参数：

- class active / software enqueue success / USB complete callback / 主机实际接收是不同条件；现有回调无法独立区分实际交付。
- 原厂使用共享普通8B 稳定缓冲，W154 两条不同 report origin 历史在已知对象、buffer、class、ring 和 callback args 相同。正式 generic ABI 不会神奇补出 app origin、epoch 或可靠 delivery status。
- 保持原来普通 ready/terminal/所有权缺口结论。未在未知资源添加元数据，不用纯软件 SOF 或 BUSY 替代可信 transfer 结果，不出新低延迟固件。

官方头也将 SOF 回调定位为普通栈线程短回调，软件与硬件都有不确定时延；原 W152 证实实际登记鼠标 SOF 回调是返回 no-op，辅助为NULL，故不能以现有 software SOF 直接宣称物理精确同步或把可能等待锁的提交函数自动当安全 SOF 服务。

## 3. 必须保留的代码级区别

源代码与既有二进制不是完全一致重建。固定源码 usbd_core 的事件 carrier 普通实现把事件放进消息队列，主处理线程等待对应事件后分派。W152/W154 实际已证原 ordinary completion 可以先进入完成链，worker 在 ordinary type 分派之前处理既有 completion。两套可观察动作不是一份源码的逐句反编译证据。可能存在本地附加包装、不同 source/config 或编译优化；本轮没有完整构建信息去定性。故 e077294/e0772dc 只能标公共 carrier/thread **角色匹配**，不是精确 SDK 函数体，并不据此多发或主动重试。e077504 也仅普通 init/context binding 角色；e077470 实际线程优先级 -8 与公开源定义相符、观察原声明栈1024B，但不是编译参数/所有普通线程的证明。

另公开 HID enable 的源码还有普通 protocol 初始化及可选 OUT service，先前实际普通 enable 只执行至既有 ready callback 后明确停点，未核对不透明 tail；保持有限前缀证据，不自动映射原未知服务。此前实际鼠标 generic class suspend/resume 是 no-op，不意味着实际 app 生命周期、硬件电源或普通 class disable 后的 cancel 同样是 no-op。

从源码到 ORCUS 的可靠普通数据流顺序：

    普通用户已注册的 HID report descriptor + 回调
      → speed-specific 普通 class descriptor（实际 speed 单独确认）
      → normal class active + ordinary context suspend 检查
      → 普通 class-specific descriptor 分配和外部 report buffer
      → class owner 关联 / generic controller software enqueue
      → 未证硬件传输边界
      → 已有普通 completion / class owner 路由
      → 应用只得 device / report buffer 通知
      → 原已知普通 ring owner 处理（W154 归属问题）
      → 不推断实际交付或取消结果

## 4. 复现与未证范围

`python -B verify_provenance.py` 固定11项既有普通证据；验证本地两个镜像的现有 A/B 身份，限定已确定 getter 10B，比对8个普通新 case group（每镜像2登记+2挂起状态）；只引用既有原生证据，不大量重跑旧研究。两次输出逐字节一致。不在本地保存公开源树；`evidence.json` 含可手工核对的固定版本普通源范围，离线脚本校验本地证据和复演观察，不声称离线重新下载或编译公开 SDK。未实际读 USB bus、执行固件、写设备或刷写。

仍须区分：真实 FS/HS 活动链路及 endpoint mapping 未知；实际 ordinary app 消息发布/注册线程、恢复时序、普通 report terminal 身份和传输结果未证明；真正硬件曝光/相位或物理延迟未测。仅新增一个完整简单 getter，其余地址已登记，不声称所有 complex function 源码完整，整个原厂固件反编译百分比仍无法计算。
