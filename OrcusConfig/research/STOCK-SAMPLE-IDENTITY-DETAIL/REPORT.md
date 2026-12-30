# STOCK-SAMPLE-IDENTITY-DETAIL · 普通采样数据归属与无位移恢复

本轮在固定原厂 0.0.1.9 和历史 W134 的已确认普通有线 mode4 数据链上，形成三项新的数据层证据。**不是硬件曝光、SPI时钟、实际停帧或 SensorLock 证明。** 所有输入为已知普通六字节回调 ABI 的有限虚拟 fixture，原始普通 producer、worker、普通软件源及 USB 软件提交/完成实际执行，硬件与明确外部边界不执行；不改镜像、设备或权限，不访问真实外设、不生成/刷写固件。

## 一、真正有数据回调的零XY，可以恢复既有上游 source 未接纳位移

这个发现与 W152 的「下游报告环已有一份等待报告，但是没有已接纳描述符」不一样。W158 已证明上游 source heap 分配失败保留 pending，下一非零运动回调可合并后继续。本轮首次核对的是**上游实际未接纳**时，下一份正常零XY sample 能不能把旧 pending 无损送一次，包含 decoded 首状态位为0的情况。

每镜像8组：两组前次合法有符号位移 (5,−3)/(−7,9)，随后普通零XY结果的四个已知 decoded flag 组合。第一次正常回调在原 source allocator 的明确拒绝边界返回NULL，原普通 native 状态保留旧 pending；没有制造待发 USB ring，FIFO/在途空。然后恢复 allocator 的原正常行为。

|下一 ordinary 输入条件|总 callback 计数变化|首状态有效分支计数变化|上游 source pending 行为|
|---|---:|---:|---|
|无 data callback；或已知 producer 的零长度拒绝 gate 合成对照|0|0|不消费此前 pending，不产生 source|
|六字节数据进入正常 worker，XY=0，首状态位0，第二位0或1|+1|0|此次可以将此前保留的有符号位移提交 source 一次|
|六字节数据进入正常 worker，XY=0，首状态位1，第二位0或1|+1|+1|同样可将此前 pending 提交一次|
|紧接着又一份同样零XY，但 pending 已成功提交|+1|依首状态位|无新 source，旧位移不重复|

上游拒绝的后续都在真实普通代码经过 normal source 接受、普通 report ring 及原软件 endpoint/completion，确认一次且仅一次交付到软件 completion 边界，原 (5,−3) 或 (−7,9) 按原符号和字节完全保留；每组3次真实普通 motion callback，总共一份软件报告。两镜像8组完全相同。没有轮轴并发、另行制造输入、伪造到达事件或持续发送 dummy motion。

**结论**：有效数据回调（存在一份完整普通6B data）和 motion-valid 分支（首状态位1）是不同概念。现有普通代码的上游 pending 恢复不需要再移动鼠标，首状态位0/XY=0的真实数据回调也能参与正常 transport。不能推广成所有失败情况自动恢复：W152 的下游 ring 问题不同，后续没有新 source 就不会从这些空闲回调独立重试；WHEEL-IDLE 不存在运动数据回调时仍会保留普通 wheel pending。不能自造无数据回调、USB SOF 或物理帧来伪装源拥有者与时序。

零长度测试只是现成普通 producer 的入口拒绝门的安全验证，有效本地指针和长度0，不作非零短长度或非法指针测试。原 guard 未读取输入CPU数据（0次）、未改变队列深度、既有数据、side bytes、计数或 pending；**未证明真实 SPI completion 会发出长度0**。完全没有回调是另一观测条件，不代表已证明传感器物理停帧。

## 二、明确普通 data ABI 与两个 aggregate 计数

从已确认原厂 SPI 普通完成/descriptor callback 的上一级数据边界向后（见 [原厂地图](../STOCK-FUNCTION-MAP-MOUSE/REPORT.md) 与既有 W145/W146；本轮只调用已知 producer 输入，不重复硬件读取、上下文、IRQ时序）：

    既有 SPI 完成边界
      → 原普通 producer（完整六字节，本轮只提供已知合法数据）
        → 入口 gate（无 payload 时不读取内容、不入队）
        → 更新两个 producer 共享 latest 状态字节
        → 解析普通 6B decoded record
             [0] = raw byte0 bit7
             [1] = raw byte0 bit3
             [2:4] = signed16 X
             [4:6] = signed16 Y
        → 原厂8×4通知队列 + 共享最新decoded记录
          或 W134 八槽 XY及对应两个状态的每记录普通交接
        → 普通 native worker→callback
            16-bit 总callback-entry计数+1
            首状态位非零 → 另一16-bit motion-valid分支计数+1
            正常已保留pending和新增位移走原普通transport/接受判断
            第二状态位决定既有两个post-status边界之一

已经明确两个计数条件：即使首状态位0，普通 callback 进入总计数仍+1；首状态位1但XY零也增加两计数；最后报告可能0（没有 pending），也可能1（先前 pending）。记录内第二状态位选择两个现有 opaque post-status helper，依原已知 fixture 截在该边界，不解释其物理机制。这两个16-bit aggregate 是普通软件计数而不是曝光FPS、SPI launch ID、实际USB报告数或每份数据新鲜性的证明。既有 maintenance/reset/wrap影响需独立考虑，未复刻它们。

## 三、W134 已保每条XY/两状态，但不等于所有 raw 状态逐条归属

限定原厂/W134 的普通 producer 前缀比较42B，确认在普通6B数据入队前，raw byte1 与 raw byte0 bit5的取反分别更新两个已有普通**共享最新状态字节**。这两个字节没有包含在上述6B decoded callback ABI。本轮不解释它们物理数据手册含义，不推测帧序号、状态资源、传感器寄存器、门控授权或真实硬件状态。

新的无溢出两条正常数据对照：A为 (5,−3)，raw状态fixture A；B为 (−7,9)，另一已知普通raw状态fixture B。两条发送后才起正常worker，队列深度2，从不满环，没有重作W157的1/9/17溢出反证。

|观察|原厂|W134|
|---|---|---|
|普通回调六字节数据/正常软件报告顺序|B,B（既知原共享sample覆盖）|A,B（既知每记录XY正常保留）|
|两个side状态写入顺序|A状态、B状态|A状态、B状态|
|两次 normal callback入口side状态|B、B|B、B（新增的明确非逐记录归属事实）|
|被观测正常 worker/callback 对两side字节的实际CPU读取|0|0|

这不是说 W134 的主要普通输入路径新增了重复位移 bug；相反它在本次安全普通有符号输入下按序保留 A/B。新证据说明两份普通回调到达时观察这个共享side字段，即使 per-record XY 正确，也不能认定是同一原采样的附属信息。本次仅正常 inactive optional、已配置 mode4普通软件链；没有看到这两个side字节参与当次正常 decoded worker/callback 计算，不能据此断言其它正常路径也不用它们，不能推测实际延迟或追踪未知硬件读路径。

原厂重复旧共享 decoded record 与 W113 canceled-get 缺陷、W134 队列满 purge 的已知事例保持分开。没有重复 W145 valid descriptor、W146/157 epoch 或 WHEEL-IDLE 普通无 callback 试验；本轮对照只证明两份常规非满队列数据的 side 字段身份。

## 四、低延迟验收应该如何避免误配

最低限度要在同一明确连接/配置世代内区分这些正常事件的**独立身份或合法关联**：

1. ordinary acquisition launch 被原有普通路径接纳 vs busy/无采集边界；
2. 完整 ordinary 数据真正送到 producer、无数据/未发生 callback、FIFO入队是否接纳或明确 purge；
3. worker 取回该条记录及是否执行 callback、两个 software flag 与 signed XY，在数据层之外观察的 latest side bytes单列，不把它们黏给某条旧记录；
4. 原普通 source 明确未接纳/保留 pending、后续真正接纳的相对位移/轮键语义，以及对应实际普通报告软件接受/完成、断连取消 epoch；
5. 如果要评价真实 sensor exposure→USB IN，另需独立物理同一时间基准。对于软件采样对齐，也必须关联真实 accepted launch/callback/worker/report；仅普通计数、匹配XY值、最新side状态、SOF新鲜度或回调总数均不能补齐身份。

这些是普通证据验收字段的需求，不是声称本原厂已经提供记录ID，也不是建议新增未证资源、写入固件或主动注入事件。缺失的 unique acquisition ID/物理采样身份继续记 unknown。

## 五、目录和复现

两个既有普通函数入口的有限跨度（producer guard、callback counter/gate）分别42/48B与原厂一致，新增数据解释/正常回放证据，不计为新增独立函数；3个普通数据 anchor单列。既有 SPI完成→producer 关系、队列机制及原厂/W134版本差异来自旧普通地图。本轮16个真实普通 source 恢复场景 (每镜像8组)、两组普通非满队列side身份观察；不另堆重复模型。

    python -B verify_sample_identity.py

固定11项已完成的普通证据/代码，原厂/W134身份在原有限 fixture中核验；两次结果一致，四份输出SHA通过。不含任何可刷固件，无设备访问、实机物理时延或曝光结论，无上游更新轮询。

