# W134 普通采样→报告身份归因：DeepSeek 自动 C 交叉核对及纠正

## 结论

没有发现新的可证明的 sample ID/时间戳字段，也没有发现独立、每传输一次可用的普通 ready 通知。**有实质纠正：W134 的最终代码并不是 8×10B motion record，而是保留原厂 8×4B 队列，槽内从旧通知值改为 signed XY，配合每槽 4-bit 状态旁表及短暂 handoff token。** 这些 token 携带普通状态及有效/重置生命周期，不承担唯一采样编号或计时。原厂与 W134 的实际已知初始化原生虚拟回放均证实4字节×8槽=32字节。不要以旧候选或 Ghidra 原厂 C 替代最终 W134 源码。此纠正不否定 W134 修复的逐记录所有权，也不否定此前已验证的普通 FIFO 顺序。

更正范围：STOCK-ORDINARY-RTOS-PROVENANCE/REPORT.md 第15行所称 W134 8×10B 错误；其已确认的标准 k_msgq API 语义仍成立。V5 master.json 的普通 record ownership 及有限范围没有该 10B 数值，保持原意。本目录只记录 erratum，不覆盖既有文档。

## 1. 已知 record 构造与真实普通入口

固定 W134-LAB/fifo.py、README.md、既有 motion 回归、原厂与 W134 镜像（沿用已验证 SHA）。原 e07f206 普通初始化块至 e07f20e 的实际调用两版本一致，原生初始化得到以下值（不是手工把 fixture 改成4×8）：

| 已验证普通字段 | 原厂 | W134 |
|---|---:|---:|
| msg_size | 4B | 4B |
| max_msgs | 8 | 8 |
| 普通队列 payload 存储 | 32B | 32B |
| 初始读/写游标 | 起始槽 | 起始槽 |
| 初始已用数 | 0 | 0 |

W134 的语义来自已存在的普通 fifo.py 与实际原生虚拟观测：四字节是两个有符号16位XY；另按槽保存一个4-bit状态值，成功取出转成一次 handoff 状态。有效状态值4..7只编码两个 decoded 普通状态位和有效性；0无效、128为普通 handoff reset 状态，不是样本编号。这里不提出修改该存储、锁、资源或寄存器，也不触及保护区。

DeepSeek 的 0x0e07f212.c 自动函数起始点在实际既有普通 q_init 调用之后，不能拿导出的伪 C entry/签名当完整初始化范围，原真指令及已有回放优先。V5 的有限范围标注仍然必要。

## 2. 新增的普通 native 对照

只运行2组 W134 既有正常 mode4 数据链，每组两份自然 signed XY (5,-3),(-7,9)。两组均先排两条原始普通数据，然后依次正常 worker 和原 USB source/完成软件 fixture；没有设备、时钟/光学采样或实际 USB 操作。不同组仅改变已证明属于 ordinary decoded 第二状态位的 raw status，XY 相同。

| 普通 raw status | 两个队列槽的状态 token | 两次 callback 实际 token | 两次 native ordinary source report（wheel=0） |
|---|---|---|---|
| A | 5, 5 | 5, 5 | (5,-3), (-7,9) |
| B | 7, 7 | 7, 7 | (5,-3), (-7,9) |

两组共4条 ordinary 输入，全部准确交付软件报告。每组中两个不同 XY、不同槽、不同 callback 仍使用相同 token；两组中 token 值不同但最终两份报告字节完全相同。明确证实 **token 不能作为 unique sample ID，report 字节亦不编码 token**。这是针对真实 W134 的4字节/旁表纠正做的小范围因果回放，而非重复 W157 的队列 purge/1-9-17 聚合情形。

已验证 native init 对照2例、普通 W134 两组2例通过。所有原普通 source 与传输软件行为不变，外部物理条件没有执行。没有真实采样时间、更早物理 USB IN 或延迟数值。

## 3. 其他已知普通接口能否补足身份或 readiness

| 已核普通入口 | Ghidra 与已知普通数据流的结论 |
|---|---|
| stock producer/worker | 旧通知/共享 sample；不是当前 W134 的 data handoff。无新的跨路径身份 |
| W134 正常 callback→source_publish | 仅原厂普通 payload（累计位移、wheel、buttons及已有报告字段）；新 token 未随报告传播，source node 是独立的普通分配对象 |
| 普通 source consumer | 已验证的正常 type2/3 读取 length/type/body，转换报告后释放源节点；没有新证明其接受采样 ID/时间戳。其他未知 helper 不展开；无法证明整个固件不存在某种隐藏接口 |
| known iface_ready | 自动 C 确认为查既有 class record、写生命周期 ready 字节，变为 ready 时设置既有 marker；真实普通原指令一致。不是每包空闲事件，不能据此调用第二 sender |
| generic software SOF / registered mouse SOF | 已知 wrapper 转发注册回调，鼠标自己的 callback 是 no-op。不是独立 ready 通知或真实 USB SOF 时间戳 |
| 普通 event publisher/提交边界 | 原有软件事件、普通 descriptor 接受与物理传输是不同层；未找到已证 sample 身份穿透的新增字段 |
| 普通 completion veneer | Ghidra 将复制代码的 23004ea8 veneer 输出为 23002c5c 函数的相同 C 主体，实际已登记普通 veneer 是 tail branch 到当前同一 completion；不是第二条独立通知路径 |

所以这次仅得到 token 语义的纠正和否定归因证据，没有可以直接实现更快合法发送的新已确认接口。不应将 lifecycle ready、重复 token、payload值、SOF marker 或普通完成状态拼接成跨层唯一身份。W153–W160 已确认的唯一 owner / reliable ready / exact terminal / 生命周期条件仍缺。保留既有115µs共享周期，不假造 valid，不新增 sender，不声称物理 SensorLock。

## 4. 复现

    python -B verify_attribution.py

固定12份 DeepSeek 独立普通 C 和13份既有普通证据/验证实现 SHA，使用既有普通原生CPU fixture，不执行任何 DeepSeek 脚本、不浏览全量自动反编译结果、不接设备、不改原文件/固件、不刷机，不轮询上游。只用独立目录。新版低延迟候选必须先得到同一连接 epoch 中普通采样→接受→终态的真正唯一身份或明确有界同一所有者契约；不要拿这次不同 token 误判为序号或时钟。
