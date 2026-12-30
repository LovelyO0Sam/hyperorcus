# 接收器 R38 发布适用性与原始普通 HID 提交失败契约核对

2026-12-28。本轮仅检查既有本机普通源码、已记录构建摘要、公开可分析的 stock receiver 明文、普通 USB class/端点提交接口及有限虚拟 CPU 回放。没有访问实机、读写设备或制作固件，没有尝试提取任何受保护固件或研究安全层。

## 1. R38 的末份普通输入丢失：证据提高，但仍不是发布二进制实证

research/ORDINARY-REPORT-LAB 已用原厂 Crystal 8K 0.0.1.9 正常 8K worker 回放：预先积压25份时，末份按键释放+wheel±1+XY(77,−48) 的输入消息在适配器返回0后仍被释放，最后 host 端点桩仅收到旧报告。4组满环反例和4组24深度对照已运行。本轮没有重复该回放，不把旧的 R27 重复队头错误重新计为新 bug。

这次独立匹配了 5 个已有发布包 SHA256 与记录的摘要（见 version-evidence.json）：

| 版本目录 | 记录明文 CPURAD SHA256前缀 | 实际发布文件 SHA256前缀 |
|---|---|---|
| W17/R15 | e71f0c96… | c9d3e90f… |
| W34/R27 | 9e172007… | 553f1ca9… |
| W74/R27 | 9e172007… | e46d9baf… |
| W75/R27 | 9e172007… | e46d9baf… |
| W88/R38 | 690af5fe… | a8d59e27… |

W74/R27、W75/R27 的接收器安装文件逐字节相同摘要，且 W34/R27 的记录明文与它们一致。R38 的发布 verification.json SHA256 也与 manifest 一致，usb38 子记录与原 research/W88-R38-LEASE-LAB/usb38.json 逐值一致。注意本地摘要及自生成记录是**一致性与追溯证据，不是外部身份认证、真实性或实机部署证明**。

已有普通源级构建链：

- R11 phase_queue_w12.py:36,102 full→返回0；已有测试正常预期 ring满时拒绝。本机 R15 phase_rapid_w17.py 普通复制/发布更新从 0x23001bfe 开始，未改变此前的 full拒绝判定，保留原有 5,400 组队列回归与192个 pipeline组合（R15 manifest记录，与源码断言一致）。
- R27 research/W34-R27/pair.py 的 baseline 按 R15 已记录明文摘要绑定输入；普通 relative 适配路径仍将8B交给普通 adapter(:213)，另只改变普通 busy/peek顺序(:216起)。W34/R27 offline.json 记录旧重复头75→0，225个条件性交错通过；这是已修另一问题。
- R28 research/R28-LOCAL-PHASE-LAB/r28_v2.py 使用 research/W75-R27-WIRELESS-AUDIT/audit.py 的既有 W74/R27 记录引用；R29/R30/R38 源码建链锚点在 version-evidence.json，未重新运行构建器或提取包装内容。
- R38 release88.py:4,11,34–35,40,42 历史构建逻辑把普通 receiver builder 所产 HEX 再解析并核查内存，与发布记录绑定文件摘要。R38 verification 的 600 direct、225 interleave、144 submit、150 endpoints 均已存在。regression33.py 的 direct 用预置 ring 验证正常 worker/完成路线；不是“来自已接受源消息的最后释放+滚轮+位移在满环时成功交付”的试验；不能用这些数据证明那一项已经修好。

在本机 R38/R37 独立研究、发布目录和既有 build/orcus/super 中查找现成明文 HEX（仅限定路径的小范围扫描），未找到 R38 记录的 690af5fe…；已有 CRYSTAL_8K_CPURAD_PREVIEW_0.0.1.9.hex 为 f37e9ae0…，不能冒充 R38。没有运行、解包或重建任何发布固件。**结论：强源码/构建记录继承证据表明没有所见普通 full策略修复，但 R38 实际发布明文的这条指令路径仍为未知，不能声称本轮独立直接复现 R38 缺陷。** 若以后提供明文且与记录摘要匹配，可以同一普通测试重新验证。不会因此建议自动刷入旧版或新包。

## 2. 普通 HID send 在提交拒绝后的可证重试正向价值

原厂 CPURAD HEX 摘要固定为 3c78ed550e27544dda29ad9ac573768f2088fd6fc899fa7114a72496266bf4d3。

过去接收器 ordinary 测试将整个 USB endpoint 作为桩。本轮多走一层**真实原厂普通类提交逻辑**：普通 ring worker →0x23001e9c→0x230039a0→普通 driver class 0x0e0bf8d6→vtable 普通 submit 0x0e0bf842。以原始镜像的普通 class/vtable 指针校验进入标识，启动后的运行态 config、class active 位及 callback 表为明确虚拟 RAM fixture；仅实际物理速度、descriptor allocation、driver enqueue/free 边界使用桩。没有访问外设或修改硬件。以合法8B A=(button1,wheel+1,X11,Y−7) 和 B=(button0,wheel−1,X3,Y5) 建立两项普通队列，slot 0/24 两种回绕。

| 普通发送边界 | native 返回（有符号） | 实际调用边界 | 失败后普通环 |
|---|---:|---|---|
| class不活跃 | −13 | 不分配、不enqueue | 逐字节保持，busy清0 |
| descriptor未分配 | −12 | 只调用 allocation | 逐字节保持，busy清0 |
| enqueue明确拒绝 | −16（桩返回值，仅此条件） | allocation、enqueue、free | 逐字节保持，busy清0 |

6/6 原生回放上述失败没有接收任何 descriptor。随后特意提供一次独立合法的普通 worker 服务机会，普通环首 A 被成功接受；再执行正常完成 A、B，所有被接受的8B严格 A→B 各一次、环空、busy清0。没有把物理“负状态”直接解释成确定未交付；第一、二种是真实 native 代码拒绝在入队之前，第三种的明确拒绝来自接口桩，native free说明其设计合同期望未转移所有权，并不证明所有实际驱动非零结果。

这个正向结果不重写已有 owner_contract。它证明**存在原始普通入口能够在确定未被提交的条件下安全复用旧环头**；在正常服务时不需要重排或合并输入，也不必为了重试修改 ring payload/所有权。但真正的独立唤醒还没有证据：

- 原8K worker提交失败后走普通剩余检查，再到 FIFO wait 0x230019c8（等待参数在前一普通路径已经识别为全1；不模拟实际阻塞调度）。
- 对已知另一回报率服务入口 0x23001d5c，每次失败后执行2次，原生 rate helper 在8K返回0，6/6 未产生 ring2 重新提交，普通环及busy不变。因此不能直接用这个已有周期入口冒充普通8K重试来源。
- 成功生产时的原通知调用已有源码，不足以证明失败后在没有后继输入时会产生独立再次调度；没有完整普通事件队列/服务生命周期链或同一已确认 SDK 的公开本地 HID 契约可供核实。不能凭 API 名或别的硬件 SDK 推定可安全移植。
- 完成 status/descriptor 世代与重连后的映射仍不清楚。不得把已经可能交付主机的非零完成一概重试。仅有确定未接受时可重新服务同一环头；在没有独立无自旋唤醒证据前，不植入固件。

## 3. 接收器正常子系统功能地图与下一轮覆盖缺口

| 子系统 | 当前可证 | 尚需核对（仅普通路径） |
|---|---|---|
| 已接收普通输入消息 | 8B 普通输入、真实8K worker、已接收消息在满环释放的原厂指令回放 | 普通上游消息分配与交付寿命、序号/源归属、无输入时的正常事件和取消；不分析 RF 包或鉴权 |
| USB ring2 | 25槽，单独16B内层记录、普通adapter、peek→stable→submit、完成退休、有条件满尾丢失、旧R27忙序已修 | R38 精确明文、环满是否有普通反压/保留机制、真实并发顺序、复位时缓冲所有权 |
| 其他正常回报率 | 已定位普通 rate helper；8K新回放证明另一个回报率服务不重试ring2 | 低频普通运动环队列容量、保序/切换/清队列，正常报告分类；不研究控制或未知外设 |
| 普通 HID class | vtable ordinary submit 路径，未接受的三种边界与合法后继服务正向回放 | 普通 descriptor生命周期、真实 enqueue 合同、注册与完成回调状态、正常完成失败判别 |
| 普通事件调度 | FIFO wait、生产通知和8K另一回报率 callback 已知部分正常路径 | 确定的独立可用/重试 wake、调度上下文、来源消息可保留直到队列可用、如何避免自旋或过时提交 |
| 普通连接生命周期 | 既有直接完成标志控制、虚拟完成和条件式回放 | USB class configure/unconfigure、普通停止/恢复与队列清理、已在途 descriptor 跨连接、旧回调归属及可靠取消 |
| 时序证据 | R30/R31 历史软件 SOF 与独立批次末值；RF-TIMING-AUDIT 验证输入日志的事务一致性 | 同时钟实际 IN/ACK+ready、真实端到端分布、当前实机版本，不能以软件SOF/桩推导物理延迟 |

本轮不是整个固件完整反编译，更不是 SensorLock、FrameSync 或真实低延迟验证。下一轮应从普通 source消息的所有权、普通服务唤醒和正常 USB 生命周期边界补齐功能图；不越入配对、加密、身份、保护或访问权限。若缺可读、可信实现或实际测量，继续标未知，不添加臆造接口。

## 4. 复现

在本目录执行：

    python -B version_check.py
    python -B retry_native.py

前者只读明确的本机发布文件摘要、现有 manifest/回归记录及普通源码锚点。后者只读固定 stock 明文，使用已有本地 Unicorn 进行6组小规模普通软件路径回放。结果分别留在 version-evidence.json、retry-evidence.json；SHA256SUMS.txt 为本独立分析文件的完整性清单。没有写入已有工程文件、固件或设备。
