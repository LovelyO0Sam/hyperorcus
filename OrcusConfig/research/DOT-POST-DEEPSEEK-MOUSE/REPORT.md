# DeepSeek 全量自动反编译后：鼠标普通输入路径的证据交叉核对

## 结论

DeepSeek 的 Ghidra 自动 C 有助于寻找正常运行分支，但不是可直接编译的原厂 C，也不等同已正确恢复全部源码。此次仅审查 V5 已登记的 8 个普通鼠标输入函数的独立 C 文件，未读取全量合集、未运行 DeepSeek 脚本、未进入保护或未知功能、未更改设备或原项目。V5 的 11 段有限范围，9 段原厂/W134 相同，2 段不同（producer 后段、worker），与 W134 的已验证每记录所有权修复一致。逐段相等不等于整函数相等。

新增实际普通软件证据：在普通滚轮 worker 已经累积 ±2、随后没有 motion-valid 位的普通合法六字节数据回调（零 XY）出现时，**原厂及 W134 有线、无线普通 report 路径均可释放滚轮，不必等待 motion-valid=1**。若首次普通 source allocation（有线）或既有接受边界（无线）拒绝，下一份同样 flag=0 的数据回调可以再次尝试，成功后只释放一次。这不是新固件修复，而是现有普通恢复分支的精确定义。此前 SAMPLE-IDENTITY 已确认同类 flag=0 回调可恢复先前待发 XY，WHEEL-IDLE 已确认完全没有回调时滚轮仍待发以及 flag=1 的零 XY 回调可释放；本次补了 wheel 在 flag=0 和普通拒绝后恢复的组合。

## 1. Ghidra C 与既有普通证据

| 普通函数名/入口 | Ghidra C 的正常软件含义 | 确认结论、限制 |
|---|---|---|
| motion producer e07eee0 | 解码普通六字节数据，写共享状态，队列通知失败时清队重试 | 原厂语义吻合已验证普通 producer 范围；W134 后段不同，不能直接拿原厂 C 替换当前版本 |
| motion worker e07ef64 | 等待固定消息，若现有普通 callback 非空，调用共享 sample | 原厂确未检查 get 的结果，确认 W113/W134 所修的旧问题；W134 已改，不能退回原厂自动 C |
| motion callback e072d64 | callback 计数始终加一；motion-valid gate 只控制新增 XY 及第二计数；再进入已有 report 服务 | 原厂/W134 已核定 gate；表中“有效”仅指软件位，不是传感器曝光有效性 |
| 普通 source publish e06df88 | 既有 ordinary lifecycle 条件下分配节点、记录类型与长度、复制 payload、入原 FIFO | Ghidra 生成的 copy 调用漏掉长度；实际普通已证 copy ABI 为 destination/source/len（r2），不能把伪 C 当实现；不改变原厂门禁 |
| first submit e06e0d8 | 检查普通 ring head 与 busy，再走已有提交 | W151–W154 已验证的正常路径；本次没有推翻真实已知 ownership 缺口 |
| ring push e06e9a8 | 普通长度/空间判断后复制记录、更新环索引 | 既有 W150/W155 普通队列证据仍为准；C 丢失 copy 参数，不移植、不改保护或同步语义 |
| usb submit e06ea84 | 普通有效状态才尝试提交，成功/失败决定已有 busy 状态 | 普通入口证据与旧研究一致，实际传输结果为外部边界 |
| application complete 23002c5c | 既有普通完成处理及下一环头提交 | 仍不能以完成字段判断直接按键与普通 ring head 的唯一所有权；W154 结论不变 |

伪 C 中诸如额外 undefined 参数、extraout 临时变量和遗漏 copy 长度，是自动类型/调用约定推断的局限。实际普通 source 的既有复制调用，在可核原指令中 r2 来自长度并限为16，写入长度字段，随后走已验证 copy ABI。此次不探索任何未知分支。另一个普通 wheel 合成字段在伪 C 中看见两个 byte 相加，但只验证了既有机械滚轮生产者；第二字段的合法正常来源/生命周期未在已核普通范围得到证明，**不声称双源溢出为新 bug，不执行猜测写入**。

## 2. 新增有线、无线实证级虚拟对照

沿用已审计普通 mode4、普通 wheel logical phase→映射→worker、普通 source、既有 USB class 完成或者普通 wireless type8 接受边界。原设备和硬件/输入源事件未访问。先执行普通自然编码器相位序列，使 ±2 留存，而且没有 decoded callback；再提供已确认的普通六字节数据 ABI，status 第一软件位=0、XY=0。这样不需要假造任何 motion-valid 标志，不等同真实停帧后的物理数据。

| 路径 | 累计 wheel | 首次普通接收 | 后续行为 | 原厂/W134 |
|---|---:|---|---|---|
| wired | -2 / +2 | 成功 | 普通 source 创建一次，再走原完成；下一回调不重复 | 2 / 2 |
| wired | -2 / +2 | source allocator 拒绝 | 仍留存；下一份 flag=0 回调接受；再一份无重复 | 2 / 2 |
| wireless | -2 / +2 | 已有 type8 接受边界成功 | 普通 payload 中 wheel 正确；下一回调不重复 | 2 / 2 |
| wireless | -2 / +2 | 已有 type8 接受边界拒绝 | 仍留存；下一份 flag=0 回调接受；再一份无重复 | 2 / 2 |

合计 **16/16 个 native ordinary CPU fixture**，8 原厂、8 W134，普通观测全相同。首次接受成功的两次回调 aggregate=(2,0)，先拒绝的三次=(3,0)，即 callback-entry 计数继续增长，但 motion-valid 计数一直为零；一次普通报告成功/已知接受边界与有效位计数不能互相推断。恢复前 wired source 拒绝时没有源节点；无线验证只到已知 ordinary type8 接受边界，不把它说成真实无线送达。

## 3. 供软件低延迟/停帧恢复整合的普通语义

以下是既有正常软件语义的高层参考，非固件补丁：

    ordinary_decoded_callback(data):
        count_callback += 1
        if data.motion_valid:
            count_motion_valid += 1
            accumulate_existing_normal_xy(data)
        ordinary_existing_report_service()  # 独立于上面的状态位
        existing_post_status_boundary()

正确的诊断应区分 (a) 无数据回调；(b) flag=0 的数据回调；(c) flag=1 零 XY；(d) flag=1 有位移。不可用有效位计数的停止推定普通回调已停止，更不可据此推定物理传感器停帧。对于 (b)，不需要伪造数据、强制有效位或新增一个报告 sender 才能服务已留存普通滚轮。对于 (a)，仍缺独立可靠的所有者/ready/terminal contract，现有 WHEEL-IDLE-OWNER/ORDINARY-INPUT-SERVICE-REFERENCE 的限制仍成立。新测量应同版本同连接 epoch 记录已接纳普通 data callback、软件有效位、pending input 和原普通接受/完成边界；不存在物理曝光证明、硬件 SPI/SOF 时间或实际延迟数字。保留既有115us默认与全部 W134 正常数据路径，不回退已有修复。

本次未找到足够新证据可生成实际安全固件；不造新版本。复现入口：

    python -B verify_mouse.py

脚本固定八个 DeepSeek 独立 C 文件与八个既有证据/fixture 文件 SHA256，核对已登记普通 span，并执行小范围16例。全部为软件/虚拟普通数据，仅独立研究文件，无设备访问/固件构建/刷写，无真实 SensorLock 或 FrameSync 声称。

