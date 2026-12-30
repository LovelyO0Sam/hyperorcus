# STOCK-FUNCTION-MAP-MASTER-V2 · 原厂普通功能索引第二版

**已识别普通入口地址由 V1 的134增至164，新增30个。** 本次按固定原厂镜像 SHA、镜像角色和规范化 Thumb 入口地址去重，不把同一入口的证据升级、回调指针、分支锚点或局部字节检查夸大成新函数或完整反编译。V1 保留。本版冻结的是已完成的普通功能证据：mouse detail、receiver lifecycle、auxiliary HID，以及封存前刚完成的 motion quality。没有读取或扫描任何固件，不重新做原指令回放、不访问设备、不生成或刷写固件。

## 1. 准确的数量与覆盖

|固定原厂 0.0.1.9 镜像|V1入口|V2不同普通入口地址|既有声明跨度按源地址去重（B）|
|---|---:|---:|---:|
|Mouse CPURAD（a79c4593…ad7ed）|97|115|9412|
|Receiver CPURAD（3c78ed55…c4d3）|37|49|未知（目录未声明跨度长度）|
|Receiver CPUAPP（d4745dbd…cf1）|0|0|未知|
|Mouse CPUAPP|—|未知|本机已知原厂输入缺少单独镜像|

V2 的独立普通目录源行数为180（旧149 + mouse detail11 + receiver lifecycle12 + motion quality8）；旧目录鼠标重复15个，motion quality 中已有 history 边界升级1个，故180−15−1=164。

|按最具体已证范围归类|Mouse|Receiver|合计|
|---|---:|---:|---:|
|完整单指令普通返回小函数|1|0|1|
|声明有限比较跨度的正常入口/局部块，非完整函数|98|0|98|
|已定位普通入口/局部行为，未声明长度|8|41|49|
|仅外部边界|8|8|16|
|总计|115|49|164|

鼠标已有声明的独立目录跨度并集6856 B→9412 B；若另外纳入已完成的**中途锚点及辅助共享锁局部证据**，有限源字节并集为9520 B。两项都是已有局部检查源字节范围，不等于完全还原的指令/函数或完整源代码。整体源/数据分类与全函数分母未知；全固件覆盖百分比保留 null。CPUAPP 有实际原厂文件的接收器核心仍没有任何确认普通入口，不能推断“仅辅助”或“没有USB”。

另外单独收录10个**非独立入口的锚点**（不计入164）：

- mouse detail 的2个普通按键函数中途 code anchor；
- receiver lifecycle 的5个静态 branch/callsite/literal anchor；
- auxiliary HID 的2段已知共享 mutex wrapper 的普通局部证据和1个辅助 IN completion 指针。辅助报告没有独立函数目录，另外4个 span 只是印证已收录的普通 USB 提交/队列入口。

只有鼠标普通 SOF 的单指令返回回调已证整个小函数；receiver 已注册普通生命周期 callback 有正常虚拟执行（其局部实现非完整函数）；辅助 IN callback 仅是已知指针，未执行/研究其函数体。以上明确不同的证据等级。

## 2. 每类入口的证据分布

R=已有原生普通虚拟回放，S=来源显式静态证据，B=外部边界证据。标记可重叠（一个旧 B 边界升级为 N+ 仍保留源历史，不算两个入口）。已登记的有限跨度作为独立证据 flag；各组/各 flag 不能相加替代全固件分母。

|Mouse CPURAD 主标签|入口|普通原生 R|显式静态 S|边界历史标签 B|声明跨度（组内并集 B）|
|---|---:|---:|---:|---:|---:|
|按键|7|0|6|1|876|
|生命周期|11|10|0|1|762|
|运动|15|9|3|4|1434|
|运动质量增量|3|2|1|0|796|
|调度|5|5|0|0|112|
|设置与系数|15|12|1|2|872|
|消息源|8|8|0|0|254|
|SPI 普通采集|4|3|0|1|434|
|计时|7|6|1|0|1728|
|USB/HID|36|35|4|0|1638|
|滚轮|4|4|0|0|506|

总计115个地址，其中94个有普通原指令回放，106个地址有声明有限跨度，16个有显式静态原标签，9个有边界历史标签。重叠标签不作函数数量. 全部组内跨度还可能交叠，整体并集以9412B为准。

|Receiver CPURAD 主标签|入口|R|S|B|
|---|---:|---:|---:|---:|
|普通生命周期|22|15|21|4|
|普通消息源/报告队列|10|7|10|0|
|普通回报率与 SOF|5|5|5|0|
|USB 提交|8|5|6|3|
|USB 完成|4|3|4|1|

总计49个地址，其中35个有普通原生回放、46个有显式静态证据、8个有边界证据，另3个带原有项目普通记录继承。receiver byte spans 仍没有可靠分母或声明，通过行为归属不假算字节面积。

## 3. 新结果对「干净、低延迟」真正有什么价值

- **DPI 与普通运动质量**：这次已经将有效 DPI resolver、临时 DPI override、mode4 系数配置及普通按键状态分开。已证 mode4 软件系数的40000轴上限与配置 UI 数值不能直接混作真实 DPI。确切可选速度估计 IIR/非线性 gain 是速度/增益计算，不是随意制造位移中间帧。对于既有受控的3200 DPI + normal mode4 + 可选曲线与额外 X 修正关闭且无积压条件，原生普通软件 motion→report 回放没有附加位移平滑/插值；**尚未确认用户此刻实际曲线/修正值、传感器内 smoothing、实际 CPI 或物理延迟。** 不宣称已做到物理 zero smoothing。已有 history 边界只是证据提升，无新增函数地址。
- **接收器生命周期**：正常 USB 软件事件现在也有原厂注册→队列→消费→应用状态的实际局部回放（6个有限组 / 14个普通软件事件节点）。已有条件 pause/reconfigure 可改变 busy 而保留普通环；条件重复暂停可阻碍正常恢复状态；延迟完成对照不等于真实主机是否已收报告。故先证正常事件归属，不依负完成盲重发，也不因 BUSY=0 假设旧报告不在途。
- **辅助 HID 争用**：两类普通 HID 8个合法虚拟案例证实共享同一 controller mutex（原合同 K_FOREVER），但各自正常独立 endpoint 软件队列可同时有未完成报告。只有真实不同 caller 竞争同一软件锁才可能延后鼠标提交；真实辅助线程、实际等待、USB物理仲裁均未知。不建议据此删键盘/媒体接口、猜调优先级或宣称有多少 µs 收益。
- **回报完整性优先**：既有 report owner/queue、接收器低率环、普通失败恢复、同一连接/采样 epoch 等仍是最重要工程问题。软件 125 µs SOF 附近采集不证明真正曝光锁住；不要再把普通软件 timing 当逐帧 SensorLock。

## 4. 尚缺什么（优先顺序）

详细10个普通缺口和既有证据路径见 [gaps.json](gaps.json) / master.json。重点：

1. 普通报告所有权、入队/完成、队列拥塞与 epoch，区分真实接受、丢弃、完成和物理主机已收货。
2. 当前有线 HS/FS 实际协商、活动端点和真实输入时序身份；同一连接检查 actual configured mode/曲线/X修正，再判断低延迟/干净输入。125 µs 名义服务节拍不等于端到端延迟。
3. 真正传感器曝光反馈/同步的独立物理依据与停帧恢复；当前无物理 SensorLock 证明。
4. 普通接收器生命周期、实际辅助 HID mutex 重叠与输入延迟，只有受控条件性软件证据。
5. R38 精确发布摘要对应可读原应用镜像在先前限定确认范围未找到；原厂 CPURAD 的普通路径不能当 R38 现场 proof。
6. 鼠标 CPUAPP 已知原输入清单未列独立镜像；接收器 CPUAPP 原厂/生成副本一致，但普通 USB/UI/LED/电源功能无已证入口。不得从晶片一般能力或文件存在推断其实际任务。

各问题的证据门槛以正常公开功能/来源为限，未知与明确排除部分留 unknown。没有新的完整复杂函数源码、硬件波形或实际物理延迟数据，因此不能声称整个固件反编译完成。

## 5. 已冻结的独立来源

- 保留的 [MASTER V1](../STOCK-FUNCTION-MAP-MASTER/README.md)
- [Mouse detail（DPI、按键等）](../STOCK-MOUSE-FUNCTION-DETAIL/REPORT.md) · [入口索引](../STOCK-MOUSE-FUNCTION-DETAIL/FUNCTION-DETAIL-INDEX.md)
- [Receiver lifecycle](../RECEIVER-LIFECYCLE-DETAIL/README.md) · [普通调用图](../RECEIVER-LIFECYCLE-DETAIL/CALL-GRAPH.md)
- [Auxiliary HID 共享 USB 调度](../STOCK-AUX-HID-DETAIL/README.md)
- [Motion quality detail](../STOCK-MOTION-QUALITY-DETAIL/REPORT.md) · [增量索引](../STOCK-MOTION-QUALITY-DETAIL/FUNCTION-QUALITY-INDEX.md)
- [普通 USB/HID 总地图](../STOCK-FUNCTION-MAP-USB/REPORT.md)
- [CPUAPP 普通职责未证](../STOCK-FUNCTION-MAP-RECEIVER-APP/README.md)
- [原厂镜像库存](../STOCK-IMAGE-COVERAGE/README.md) · [R38 版本边界](../RECEIVER-VERSION-CHECK/README.md)

复核（只读机器元数据）：

```powershell
python -B merge_v2.py
```

master.json 是保留来源与证据的逐入口目录、非入口 anchor 分表、各核心/子系统范围和证据级别；gaps.json 保存待证问题和证据链接。V2 核验旧 MASTER 与两个新增有清单的研究目录 SHA，另外固定两份 mouse 增量 JSON/verify.log SHA 并核查已完成报告计数。两次 output 一致；本目录 SHA256SUMS.txt 可校验所有文件。没有重读任何原厂镜像或生成刷机包。
