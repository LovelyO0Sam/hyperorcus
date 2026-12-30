# ORCUS 普通鼠标与辅助键盘/媒体 HID：软件提交争用的有限实证

**结论**：两类 HID 的正常软件提交并非完全独立。它们使用同一 USB controller 和同一个 controller mutex，正常获取合同为 K_FOREVER；因此两个合法调用若适逢重叠，辅助提交具备造成鼠标等待该临界区的可能。与此同时，两个合法独立 IN endpoint 的软件队列能够同时各保留一份已接受报告，辅助已入队但尚未完成的报告本身并不会自动阻止鼠标继续入自己的队列。**实际辅助 producer 的线程/优先级、真实争用频率、临界区耗时、USB 主机仲裁及端到端延迟仍未知，不能宣称游戏时实际被拖慢。**

本目录仅研究用户本地 ORCUS stock 0.0.1.9 与 W134 的标准 mouse/keyboard/consumer 普通类、已知 class/driver software path；不触及厂商 report payload、第三配置类、配对、保护/签名、未知外设访问。没有实机、没有生成或修改固件、没有运行实际 USB，也没有向 Windows 注入任何输入。

## 一、独立静态指针证据

|已知普通类|Mouse|Auxiliary keyboard / consumer|
|---|---|---|
|HID class object|0x0e088e98|0x0e088e70|
|HID config|0x0e08993c|0x0e089910|
|HID class 数据|0x2300d5c8|0x2300d590|
|Generic class API|0x0e089968|0x0e089968（同一个）|
|普通 descriptor allocation context|0x230093dc|0x23009400（不同）|
|IN completion callback 已知指针|0x23004ea9|0x0e08059b（未执行/追踪其函数体）|
|SOF user callback|0x0e080597（原单条返回）|NULL|

这两个类的静态数据与正常 submit、enqueue、lock/unlock 6 个既有普通限定代码范围在两份镜像相同。本轮所证的 shared class API 与此前 3 个 HID 描述符的存在不是同一个结论；不同 class 数据及 allocation context 也不证明底层 descriptor 内存池、容量或 DMA 完全隔离。真实 allocator 仍为明确 fixture。

## 二、少量正常原指令回放（明确虚拟边界）

8组：stock/W134 各 × FS/HS 选择 fixture × auxiliary先/鼠标先。每组仅两份合法普通报告：辅助类为标准 Consumer Media ID1 全释放（含 ID 共3B），或标准 Keyboard ID3 全键释放（含 ID 共9B）；普通鼠标为8B、一个相对运动计数。**全部数据仅在虚拟 CPU/RAM**；不含异常输入、不执行任何厂商 report、没有传给实际主机。

- 保持原厂两个已知普通 class 注册和 class 软件归属调用实际执行，不注册第三配置类；两者真实原 class 软件节点都关联同一个已知 Device 0x2300946c，其原 software controller 指针为0x0e088ec0。
- 既有 W153 原 controller software init 在物理 callback 前停止；实际 bus speed、物理 startup、endpoint enable 提供普通成功 fixture。沿用原生普通 endpoint software register 与原正常 submit/lock/enqueue。
- 由于两类描述符静态初始 endpoint 地址均0x81（见 STOCK-FUNCTION-MAP-USB），本轮只在虚拟 RAM 中供给一种合法枚举后地址 assignment：mouse IN 0x81，aux IN 0x82。这是明确 fixture，不是从静态模板猜出用户真实活动端点，也不是改 USB 描述符固件。
- descriptor allocate/free 的物理/allocator 外部边界为明确成功 fixture，分配两份独立虚拟 descriptor；原 generic class submit 填同类来源/context、endpoint 和数据指针、原 native controller lock 及 endpoint enqueue 执行。
- 使用已有单 caller context fixture，不声称捕获辅助 producer 的真实 TCB 或并发调度，没有执行辅助 completion、真实中断、DMA、控制器发送或 Host IN token。

八组结果一致：
1. 两个普通提交均调用同一个 native controller mutex（虚拟 software state 0x230070e8），原锁参数为 K_FOREVER；每次真实 native 释放完成后 mutex 正常归还。
2. 普通 descriptor allocation 函数调用携带各自 class 的独立 allocation context。该具体 allocator 的实际容量和底层资源共享关系未验证。
3. 不论哪一类先排入队列，其已接受记录仍归属原 endpoint 软件队列。第二个合法提交成功，分别在两个独立软件 endpoint queue 各保留一份正确所属 descriptor；先入队的一方尚没有完成。本轮无任何完成或释放事件，未执行辅助 completion。
4. 两个镜像的普通软件结果完全相同。此条件下没有“等待另一 endpoint 完成才可 enqueue”的结构性依赖；没有证明物理 IN 调度并行、没有测得实际延迟。

## 三、普通控制流和可推出的边界

```text
普通 mouse HID class              普通 keyboard/consumer HID class
    (自身 data/context)                 (自身 data/context)
             │                                 │
             └── Generic HID submit 0x0e082684 ─┘
                       │
                各自 descriptor context → normal allocation
                       │
              0x0e0823c6：关联普通 class/所属 Device
                       │
              同一 Device 的 controller 0x0e088ec0
                       │
              0x0e082bac：获取 controller mutex（原 K_FOREVER）
                       │
                  按 configured endpoint 选择
              ┌────────┴────────┐
            mouse queue        auxiliary queue
              └─ 各自普通 software enqueue ─┘
                       │
                  归还共同 mutex
                       │
             实际 driver service / HOST IN / completion
                     [physical UNKNOWN]
```

**竞争边界**：公共 mutex 临界区会串行执行；若真实辅助 producer 持有它、鼠标提交恰好同时到来，普通 mutex 等待可以影响提交时机。这里是基于已验证共同 mutex/K_FOREVER 合同的**条件推论**，没有供应一个伪造的并发持锁场景，也没有测量发生概率、等待微秒或 P95/P99。另一端点已经排队与另一 caller 此刻还持锁是不同情形；本轮实际验证前者不必自动阻塞鼠标软件入队。另类的普通 SOF callback 为 NULL，不能据此确定全部 producer、优先级或整个 driver 的物理仲裁策略。

USB interrupt endpoint 的 `bInterval` 是 USB bus 规范的服务间隔，受 negotiated link speed 影响，并非固件线程优先级、实际报告到达次序或物理传输证明。详见 [Microsoft USB_ENDPOINT_DESCRIPTOR](https://learn.microsoft.com/zh-cn/windows-hardware/drivers/ddi/usbspec/ns-usbspec-_usb_endpoint_descriptor) 和既有 STOCK-FUNCTION-MAP-USB。实际鼠标/auxiliary endpoint 分配仍须合法独立现场证据；这里不重复 USB-LINK-AUDIT，也未运行该现场工具。

## 四、对降低延迟的决策

没有证据把辅助类删除、停用或提高鼠标中断优先级会带来实际收益；这么做可能影响普通键盘/媒体功能、USB 枚举和完成语义，不出这样的固件候选。真实热点可能是已存在的普通 report owner、队列积压等缺口，而不一定是低频辅助输入。

若今后需要确定此条件争用是不是实际延迟来源，最小有效证据是同一普通设备连接与回报率下，明确已知的正常 auxiliary producer、它的 mutex 获取/释放及对应 mouse accepted submission 的共同时间和来源标识；不把软件 enqueue 当物理完成。需要分别保留无辅助普通事件/实际存在普通辅助事件的可比较记录、峰值与分布，并确认没有输入缺失。未具备这些正常可审计证据前，实际收益和服务优先级保持 unknown。

## 五、可复核

```powershell
python -B audit.py
```

复用 W152、W153 的既有 ordinary 虚拟 fixture/固定 stock 与 W134 digest，源脚本和前一 USB map 摘要固定。新脚本不重复原全镜像扫描/重型回放；仅核对已知普通范围和局部 8组正常提交，预期输出 identical 两次。evidence.json 记录逐组 native 结果，verify.log/SHA256SUMS.txt 可核对。无实机、无刷机、未修改任何原文件；没有实际 USB 优先级/延迟结论。
