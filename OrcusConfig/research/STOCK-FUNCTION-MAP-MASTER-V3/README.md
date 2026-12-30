# STOCK-FUNCTION-MAP-MASTER-V3 · 原厂普通功能索引第三版

**独立已识别普通入口从 V2 的164个增至204个，其中鼠标144个、接收器60个。** 原厂完整复杂函数、完整源代码及实际物理时延仍未证。此次仅归并已完成的普通功能目录和证据元数据；没有读取或扫查固件，没有新设备访问、模拟外设、生成/刷写固件，也没有轮询上游。旧 MASTER/V2 完整保留。

## 1. 严谨的范围与数量

|固定原厂 0.0.1.9 镜像|V2入口|V3普通入口地址数|独立目录已登记有限跨度并集|镜像内全部已定义字节（代码+数据+表等）|
|---|---:|---:|---:|---:|
|Mouse CPURAD（a79c4593…ad7ed）|115|144|11104 B|175770 B|
|Receiver CPURAD（3c78ed55…c4d3）|49|60|未知（未有可靠跨度长度）|93564 B|
|Receiver CPUAPP（d4745dbd…cf1）|0|0|未知|43056 B|
|Mouse CPUAPP|未知|未知|未知|已有原输入清单无独立镜像|
|合计已知独立地址|164|204|不可合计未知跨度|312390 B（三份现有镜像）|

**11104/175770≈6.32% 仅是已声明的有限源字节检查范围与鼠标镜像定义字节数的比值，不是反编译完成率。** V2相应范围约5.35%。鼠标独立目录加上明确中途锚点、局部证据/数据 literal 与辅助锁跨度后，源地址并集11330 B，不能替代完整函数计数。接收器已有60个入口，却没有足够的声明源跨度，不得估算接收器百分比。真实代码/数据分类、全功能数目、所有函数的完整边界均未知。

|最具体已证范围|Mouse|Receiver|总计|
|---|---:|---:|---:|
|完整的原单指令普通返回函数|1|0|1|
|已声明有限跨度的正常入口/局部块|126|0|126|
|已定位普通入口但跨度未声明|8|49|57|
|已知外部边界|9|11|20|
|总计|144|60|204|

鼠标122个地址带普通 native 回放标签，接收器46个；包含明确静态证据的分别22/47个，带已声明有限 span 标记鼠标135个。标签未必互斥，V3保留既有边界历史及升级，不把某个虚拟 callback 或两个地址的调用关系计作完整源码。只有已证明的鼠标 ordinary SOF 单指令返回函数可称完整小函数。

### 严格避免重复计算

固定身份键是原厂镜像角色、SHA256及普通独立入口地址。由已完成的63行新增元数据生成56条独立入口引用、9个非入口锚/数据位置、另2条同一函数未定位分支附注。原报告四处明确 caller/veneer 与被调入口地址各自有记录，故展开为两项引用但不宣称两个完整实现；同一地址重复只增加证据。

|V2之后来源|新增独立入口|已有入口新证据|非入口锚/数据位置|说明|
|---|---:|---:|---:|---|
|STOCK-BUTTON-TIMING-DETAIL|5|7|0|旧 continuation schedule 从外部边界升级为有有限 native 证据；其两个未执行外部路线仍未知|
|STOCK-BUTTON-RECOVERY-DETAIL|24|0|1|shutdown 中途 callsite不作新函数|
|STOCK-WHEEL-FUNCTION-DETAIL|0|2|5|已有 scan/map 入口及新的普通局部证据，不误把方向门、worker分支、状态数据作为函数|
|RECEIVER-RATE-MAP|1|2|3|原 apply 为独立入口；两处普通写入块及1个RAM字节单列|
|RECEIVER-SOURCE-DETAIL|10|5|0|两种同一 generic put 分支附注，非新增入口|
|合计|40|16|9|旧164+40=204|

总非入口记录19个（鼠标11、接收器8），两条本轮同一 entry 的没有具体独立地址的分支补充也单独留在对应记录。V3原有入口正式标签或范围变化11个；其余现有引用仍保留新行为证据，不意味着空白或新的入口。完整复杂函数数目证明仍为0。

## 2. 原厂普通功能实际推进

- **按键与 Rapid**：[时序](../STOCK-BUTTON-TIMING-DETAIL/REPORT.md) 已区分按下/释放的前确认与各自后续 pending。匹配的 Rapid 槽同时略过该按钮的普通前按/前放，并保留后 pending。普通正延时转换到内部 scheduler ticks，不是实际 µs；当前按键设置、实际左右槽、物理延迟和四个 delay 的合法编辑接口尚未知。
- **按键恢复**：[注册和补偿](../STOCK-BUTTON-RECOVERY-DETAIL/REPORT.md) 已证八个普通 work 注册，六个正常原回调在观察到后继 press/release 时可补偿 pending 内变化。四个读型还有二次读否定控制。普通 shutdown 请求取消8个 work 并清记录2..7，尚未证实际已经链接的 timer 取消、running callback同步结束及真正恢复。合法 profile index 更新与 delay cache 应用可能分代，不能简单删 pending 来追求低延迟。
- **滚轮**：[普通 wheel](../STOCK-WHEEL-FUNCTION-DETAIL/REPORT.md) 已确认三次相位变化识别、四种普通 selector 逻辑、有效零XY采样下普通滚轮也会上报。完整合成四相循环产生两个事件；实际一机械格的相位关系未测。原普通 signed 8-bit 累加存在回绕边界证据，但真实性能/积压到达概率未知。
- **接收器切换回报率**：[普通 apply](../RECEIVER-RATE-MAP/README.md) 有5个合法本地码/5个有限软件切换场景。合法 apply 不维护旧、新两个环的共享保序，本次有一个明确未接纳旧 press 后新 release 先被软件端点接受的条件案例；并非真实用户在线测量。独立 [普通保序参考](../RECEIVER-RATE-TRANSITION-REFERENCE/README.md) 五项模型测试只列建议，0个原厂入口、无固件。
- **接收器普通源所有权**：[普通 FIFO](../RECEIVER-SOURCE-DETAIL/README.md) 已不只用假 get 指针：真实普通 get/append、分配归属头、消费/成功下游复制及释放均有明确 fixture。两份正常报告在源缓存复用后仍保序保留8字节；真实普通 app publisher、独立重试 wake、真实 allocator/scheduler/释放完成边界未知。普通 coalesced notify 使用不同对象，不可当成确定失败重试。

## 3. 低延迟与真实 SensorLock 尚欠证据

详见 [gaps.json](gaps.json) 的12项待证问题，每项含已有文件、正确性判断与下一步证据。优先解决普通报告源所有权、真实 accepted/completed/cancel 身份、队列积压和跨连接/跨 rate 保序；区分有线 HS/FS 与设定频率、普通采样对实际 USB 报告的新鲜度。按键 profile 跨代与滚轮积压属于新增普通需要核实的风险。不要直接将有限 CPU 指令/软件参数/callback timing 宣称真实 SensorLock、无平滑或最小延迟。

其余明确未知：接收器 CPUAPP 普通独立职责；鼠标 CPUAPP 单独原厂文件未在既有输入清单；R38发布 exact readable digest 在此前限定路径未找到。不能声称 CPUAPP 仅辅助、原厂/R38字节完全相同，或凭受保护内容补缺。未合并本次任务截止时仍运行的 STOCK-WHEEL-IDLE-DETAIL；它不应作为本封存版本的计数。

## 4. 复核与文件

保留 [V2](../STOCK-FUNCTION-MAP-MASTER-V2/README.md)、[V1](../STOCK-FUNCTION-MAP-MASTER/README.md)，其余入口出处见 master.json 与 V2 的既有来源链。V3新增五个目录的普通证据和原厂范围来自所列固定源，按镜像身份严格去重。验证使用16个固定输入SHA及四个已有完整SHA清单，两个纯元数据独立生成结果相同。无需固件/Unicorn/设备。

    python -B merge_v3.py

本目录 master.json 为逐入口与锚点的机器目录，gaps.json 为独立缺口清单，verify.log 和 SHA256SUMS.txt 记录本次验证。没有 generated firmware、刷机包或 ZIP。

