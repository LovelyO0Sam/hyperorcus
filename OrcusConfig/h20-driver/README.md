# 配置器 1.80（纯配置器，W292 固件不变）

[说明](../research/CFG179-LAB/README.md)

legacy 读回清洗（降级 bit4/损坏记录不再读不了）。Windows 上 `build_driver.py --v179` 构建。以下为历史记录。

# 配置器 1.78（纯配置器，W292 固件不变）

[说明](../research/CFG178-LAB/README.md)

预设/探针启用修复（不再被自适应故障封锁连带禁用）+ 故障警告全模式显示。Windows 上 `build_driver.py --v178` 构建。以下为历史记录。

# 配置器 1.77（纯配置器，W292 固件不变）

[说明](../research/CFG177-LAB/README.md)

SameR1 null 守卫 + AutoRecovery 自适应故障清除。Windows 上 `build_driver.py --v177` 构建。以下为历史记录。

# W292（协议 0x0267）

[说明](../research/W292-LAB/README.md)

delivery primask 修复，池 37B/8B。Windows 上 `build_driver.py --w292` 构建，默认 exe 尚未切换。以下为历史记录。

# 配置器 1.75（纯配置器，W291 固件不变）

[说明](../research/CFG175-LAB/README.md)

W271–W290 自适应手动 APPLY 封锁：勾选禁用、预设只填门控、payload 不置自适应位。Windows 上 `build_driver.py --v175` 构建，默认 exe 尚未切换。以下为历史记录。

# W291 有线与无线 SensorLock · 配置器 1.76（实验版，未实机验证）

[研究说明与回退](../research/W291-LAB/README.md) · [离线验证](../research/W291-LAB/RESULTS.md)

协议 0x0266。自适应 edge pop 返回修复代：W276–W290 自适应 edge 返回栈字跳飞，自适应请升级本版；连续/门控不受影响。池剩 33B/最大连续 8B，旧代字节不变；未实机验证。配置器需在 Windows 上 `build_driver.py --w291` 构建，默认 exe 尚未切换。以下为历史记录。

# W290 有线与无线 SensorLock · 配置器 1.75（实验版，未实机验证）

[研究说明与回退](../research/W290-LAB/README.md) · [离线验证](../research/W290-LAB/RESULTS.md)

协议 0x0265。自适应守卫 phase0 cbz 截断修复代：W271–W289 准时 phase0 事件落入守卫中段改写计数/CC，自适应请升级本版；连续/门控不受影响。池剩 33B/最大连续 8B，旧代字节不变；未实机验证。配置器需在 Windows 上 `build_driver.py --w290` 构建，默认 exe 尚未切换。以下为历史记录。

# 配置器 1.74（纯配置器，W289 固件不变）

[说明](../research/CFG174-LAB/README.md)

采样显示健壮性：屏障增量掩码、全模式显示屏障计数、保中心说明修正。Windows 上 `build_driver.py --v174` 构建，默认 exe 尚未切换。以下为历史记录。

# W289 有线与无线 SensorLock · 配置器 1.73（实验版，未实机验证）

[研究说明与回退](../research/W289-LAB/README.md) · [离线验证](../research/W289-LAB/RESULTS.md)

协议 0x0264。空首样本/探针 XY 清零代：存入样本不再携带空帧 XY。池剩 33B/最大连续 8B，旧代字节不变；未实机验证。配置器需在 Windows 上 `build_driver.py --w289` 构建，默认 exe 尚未切换。以下为历史记录。

# W288 有线与无线 SensorLock · 配置器 1.72（实验版，未实机验证）

[研究说明与回退](../research/W288-LAB/README.md) · [离线验证](../research/W288-LAB/RESULTS.md)

协议 0x0263。分发页号提取修复代：W282–W287 的 GET/APPLY 路由失效（r7 未减 magic），本版恢复。池剩 23B/最大连续 8B，旧代字节不变；未实机验证。配置器需在 Windows 上 `build_driver.py --w288` 构建，默认 exe 尚未切换。以下为历史记录。

# W287 有线与无线 SensorLock · 配置器 1.71（实验版，未实机验证）

[研究说明与回退](../research/W287-LAB/README.md) · [离线验证](../research/W287-LAB/RESULTS.md)

协议 0x0262。空 spare XY 清零代：深度1 空样本存入时 XY 清零，合并基不再假设为零。池剩 25B/最大连续 8B，旧代字节不变；未实机验证。配置器需在 Windows 上 `build_driver.py --w287` 构建，默认 exe 尚未切换。以下为历史记录。

# W286 有线与无线 SensorLock · 配置器 1.70（实验版，未实机验证）

[研究说明与回退](../research/W286-LAB/README.md) · [离线验证](../research/W286-LAB/RESULTS.md)

协议 0x0261。空闲探针移位回退代：W285 移位 24 查的是看门狗计数位，探针在门控/自适应误触发、连续模式被抑制，**W285 不要开启空闲探针**（配置器在 0x0260 禁用勾选、APPLY 清 bit4）；W286 恢复 W284 的移位 16。池剩 38B/最大连续 8B，旧代字节不变；未实机验证。配置器需在 Windows 上 `build_driver.py --w286` 构建，默认 exe 尚未切换。以下为历史记录。

# W285 有线与无线 SensorLock · 配置器 1.69（实验版，未实机验证）

[研究说明与回退](../research/W285-LAB/README.md) · [离线验证](../research/W285-LAB/RESULTS.md)

协议 0x0260。空闲探针 gate 位修复代：探针仅连续模式触发。预设卡/只读探针继承配置器 1.67/1.68。池剩 38B/最大连续 8B，旧代字节不变；未实机验证。配置器需在 Windows 上 `build_driver.py --w285` 构建，默认 exe 尚未切换。以下为历史记录。

# W284 有线与无线 SensorLock · 配置器 1.68（实验版，未实机验证）

[只读探针说明](../research/CFG168-LAB/README.md) · [W284 研究说明](../research/W284-LAB/README.md)

协议 0x025f，固件 W284 不变。配置器 1.68：手动只读探针转储诊断页 4/8，零写入不轮询；预设卡继承 1.67。配置器需在 Windows 上 `build_driver.py --v168` 构建，默认 exe 尚未切换。以下为历史记录。

# W284 有线与无线 SensorLock · 配置器 1.67（实验版，未实机验证）

[预设卡说明](../research/CFG167-LAB/README.md) · [W284 研究说明](../research/W284-LAB/README.md)

协议 0x025f，固件 W284 不变。配置器 1.67：四张 fill-only 预设卡（连续稳妥/自适应建议/门控默认/门控保守），强制关空闲流探针。配置器需在 Windows 上 `build_driver.py --v167` 构建，默认 exe 尚未切换。以下为历史记录。

# W284 有线与无线 SensorLock · 配置器 1.66（实验版，未实机验证）

[研究说明与回退](../research/W284-LAB/README.md) · [离线验证](../research/W284-LAB/RESULTS.md)

协议 0x025f。合并屏障代：深度≥2 空/抬鼠样本不再合并进 spare 位移，屏障计数 HW+145 采样显示；点击/滚轮不经合并。空闲流探针（默认关，接收器转发未实机验证）/分桶/lead 继承 W283，降级前先关探针。池剩 38B/最大连续 8B，旧代字节不变；未实机验证，曝光/L 未测。配置器需在 Windows 上 `build_driver.py --w284` 构建（OrcusH20Config-W284.exe），默认 exe 尚未切换。以下为历史记录。

# W283 有线与无线 SensorLock · 配置器 1.65（实验版，未实机验证）

[研究说明与回退](../research/W283-LAB/README.md) · [离线验证](../research/W283-LAB/RESULTS.md)

协议 0x025e。stall streak 纪元重置代：arm 时 HW+144/145 与其他门控计数同纪元清零，64 拍看门狗 arm 后重新计数；空闲流探针（默认关，接收器转发未实机验证）/分桶/lead 继承 W282，降级前先关探针。池剩 36B/最大连续 8B，旧代字节不变；未实机验证，曝光/L 未测。配置器需在 Windows 上 `build_driver.py --w283` 构建（OrcusH20Config-W283.exe），默认 exe 尚未切换。以下为历史记录。

## W282（历史）

# W282 有线与无线 SensorLock · 配置器 1.64（实验版，未实机验证）

[研究说明与回退](../research/W282-LAB/README.md) · [离线验证](../research/W282-LAB/RESULTS.md)

协议 0x025d。Continuous Idle Stream 探针代：默认关，连续模式空闲拍可发零位移空报告并计数，接收器转发未实机验证（可能丢弃/合并/限速或改变唤醒节奏），降级前先关闭探针；分桶/lead/看门狗继承 W281，自适应采样不再显示跳过阶段名。池剩 36B/最大连续 8B，旧代字节不变；未实机验证，曝光/L 未测。配置器需在 Windows 上 `build_driver.py --w282` 构建（OrcusH20Config-W282.exe），默认 exe 尚未切换。以下为历史记录。

## W281（历史）

# W281 有线与无线 SensorLock · 配置器 1.63（实验版，未实机验证）

[研究说明与回退](../research/W281-LAB/README.md) · [离线验证](../research/W281-LAB/RESULTS.md)

协议 0x025c。跳过分桶代：门控丢失拍按其他/迟到关门/迟到释放/极端迟到分桶计数（饱和字节），采样显示四桶增量、分桶和与跳过总数校验，恒等式/lead 调节/64 拍看门狗继承 W280；自适应采样阶段首/末地址细化取消。池剩 45B/最大连续 8B，旧代字节不变；未实机验证，曝光/L 未测。配置器需在 Windows 上 `build_driver.py --w281` 构建（OrcusH20Config-W281.exe），默认 exe 尚未切换。以下为历史记录。

## 配置器 1.62（历史）

# 配置器 1.62 自动恢复全套 · W280 固件（实验版，未实机验证）

[说明与限制](../research/CFG162-LAB/README.md) · [离线验证](../research/CFG162-LAB/RESULTS.md)

纯配置器代，协议 0x025b 不变。唤醒/热插拔自动重连恢复上次 APPLY 的配置与接管状态（协议/配置档不一致拒绝写入，W276–W279 自适应拒绝重下发，已一致零写入）；漂移校验默认只提示、自动重下发可选；退避重试有上限、计数日志齐全、开关在 SensorLock 页。需在 Windows 上 `build_driver.py --v162` 构建（OrcusH20Config-1.62.exe），默认 exe 尚未切换；未实机验证。以下为历史记录。

## W280（历史）

# W280 有线与无线 SensorLock · 配置器 1.61（实验版，未实机验证）

[研究说明与回退](../research/W280-LAB/README.md) · [离线验证](../research/W280-LAB/RESULTS.md)

协议 0x025b。审计修复代：**W276–W279 自适应模式不要刷/不要用**（守卫 INVSTATE fault，配置器对 0x257–0x25a 自适应显示警告）；门控关门 256 tick、迟到强制释放、Period 改释放 lead 调节（91=101.8 µs，有效 80–92，U 固定 91）、计数恒等式、64 拍看门狗重开门（静止时恢复计数也会增长）。采样显示关门/释放/跳过/恢复增量、pending 与恒等式校验。池剩 38B/最大连续 10B，旧代字节不变；未实机验证，曝光/L 未测。配置器需在 Windows 上 `build_driver.py --w280` 构建，默认 exe 尚未切换。以下为历史记录。

## W279（历史）


[研究说明与回退](../research/W279-LAB/README.md) · [离线验证](../research/W279-LAB/RESULTS.md)

协议 0x025a（线格式同 W278）。代码池等价瘦身回收代：行为同 W278（PureSync 快门门控默认关、关门 288 tick/释放 400 tick/U 固定 91，自适应与连续模式不变），仅回收池空间为 lead 可调预留。池总剩余 32B→142B、最大连续 12B→64B，旧代字节不变；未实机验证。配置器需在 Windows 上 `build_driver.py --w279` 构建，默认 exe 尚未切换。以下为历史记录。

## W278（历史）


[研究说明与回退](../research/W278-LAB/README.md) · [离线验证](../research/W278-LAB/RESULTS.md)

协议 0x0259（线格式同 W277）。新增 PureSync 式快门门控（默认关）：只勾「逐拍门控 PureSync」、不勾自适应时，逐拍关门 288 tick、释放 400 tick（下一读前 101.8 µs），U 固定 91、投票冻结；采样显示关门/释放/跳过增量。自适应模式行为同 W277。池剩 32B/最大连续 12B，旧代字节不变；未实机验证。配置器需在 Windows 上 `build_driver.py --w278` 构建，默认 exe 尚未切换。以下为历史记录。

## W277（历史）

[研究说明与回退](../research/W277-LAB/README.md) · [离线验证](../research/W277-LAB/RESULTS.md)

协议 0x0258（线格式同 W276）。代码池回收代：行为同 W276（worker 排空合并、三合并计数、stale 保中心继承），池总剩余 10B→94B、最大连续 64B 预留下一代；修复 W273–W276 producer 深度2 合并分支 Keystone 误编码（跳野地址）。旧代字节不变；未实机验证。配置器需在 Windows 上 `build_driver.py --w277` 构建，默认 exe 尚未切换。以下为历史记录。

## W276（历史）

[研究说明与回退](../research/W276-LAB/README.md) · [离线验证](../research/W276-LAB/RESULTS.md)

协议 0x0257。worker 排空合并：接管中 msgq 积压的同 token 样本合并为一报（HW+140 计数），消除 worker 停滞后的背靠背突发（模型 899→0）；采样显示深度2/投票失效/排空三合并计数增量（page4 槽 8/9，此前 136/138 不可读）。stale 保中心、carryover 关闭、阈值 1984、领先 +48 继承 W274。真构建池剩 10B，旧代字节不变；未实机验证。配置器需在 Windows 上 `build_driver.py --w276` 构建，默认 exe 尚未切换。以下为历史记录。

## W274（历史）

[研究说明与回退](../research/W274-LAB/README.md) · [离线验证](../research/W274-LAB/RESULTS.md)

协议 0x0256。stale 保学习中心：12 拍未判定不再把中心重置回种子（温度漂移下静止/抬鼠清零学习成果、重捕获空帧/多帧的极限环消除；模型漂移 ±5% 偏离拍数 408→20）；新增投票失效计数 HW+138，区分慢性延迟冻结投票与标记无效。守卫 264B、edge 388B，旧模式字节不变。其余继承 W273。离线模型+Keystone+py_compile 通过；未镜像构建、未实机验证。 配置器需在 Windows 上 `build_driver.py --w274` 构建，默认 exe 尚未切换。以下为历史记录。

## W273（历史）

[研究说明与回退](../research/W273-LAB/README.md) · [离线验证](../research/W273-LAB/RESULTS.md)

协议 0x0255。投票 carryover 关闭：大救援 push 时守卫置 HW+42，edge264 消费后该拍 stale 且不继承被平移的标记端点（单次大 push 不再产生偏移投票，模型 38 票含 1 偏移→37 票 0 偏移）；生产者合并尾拆独立块（60B+52B，循环瘦身）抗代码池碎片。守卫 252B、edge carryover 392B，旧模式字节不变。其余继承 W272；看门狗/0x07/worker 未动。离线模型+Keystone+py_compile 通过；source-only 未镜像构建、未实机验证。 配置器需在 Windows 上 `build_driver.py --w273` 构建，默认 exe 尚未切换。以下为历史记录。

## W272（历史）

[研究说明与回退](../research/W272-LAB/README.md) · [离线验证](../research/W272-LAB/RESULTS.md)

协议 0x0254。守卫 phase0 救援阈值 1920→1984、救援领先量 +64→+48（慢性延迟上限 256→272 tick）、边界戳 1908 修复、守卫瘦身 252B→248B；其余继承 W271。配置器需在 Windows 上 `build_driver.py --w272` 构建，默认 exe 尚未切换。以下为历史记录。

## W271（历史）

[研究说明与回退](../research/W271-LAB/README.md) · [离线验证](../research/W271-LAB/RESULTS.md)

协议 0x0253。极端迟到辅助相位（捕获戳 ≥1908）改写到下一拍早期 96，不再发布封顶 1920 的已过期比较；救援偏移超过一个 TARGET 步长（36 tick）的样本失效投票端点；投票 TARGET 钳制非对称 r3∈[-3,+5]（TARGET 1448–1736）；深度2队列满时饱和合并 XY 进 spare 并计数 HW+136，不再静默丢位移。其余继承 W270。配置器需在 Windows 上 `build_driver.py --w271` 构建，默认 exe 尚未切换。以下为历史记录。

# W270 有线与无线 SensorLock · 配置器 1.52（实验版，未实机验证）

[研究说明与回退](../research/W270-LAB/README.md) · [离线验证](../research/W270-LAB/RESULTS.md)

协议 0x0252。迟到辅助相位在本拍内救援（比较改写为捕获戳 +64、封顶 1920），不再发布已过期比较值滑到下一拍造成精确 4 kHz；跨拍辅助 END 同样救援，投票 TARGET 钳制 ±5→±3。其余继承 W269。配置器需在 Windows 上 `build_driver.py --w270` 构建，默认 exe 尚未切换。以下为历史记录。

# W269 有线与无线 SensorLock · 配置器 1.51（实验版）

[鼠标更新器、设置与回退](../research/W269-LAB/README.md) · [配置器](OrcusH20Config-W269.exe) · [离线验证](../research/W269-LAB/RESULTS.md)

协议 0x0251。实机遥测定位（读取 8242 = 跨拍 8241 = 跳过 8243，当前 U 恒 0）：截止守卫每拍走完整 abort+重对齐级联，每两拍才送达一读 = 4 kHz；仿真手动清 CC2/锁存 CC5 掩盖了该路径。W269 守卫不再中止链路（超时/跨拍/迟到只计诊断），ref208 首个有线 SOF 直接锚定使参考闭环可自举。停启对不可达、队列保留、写入限频、8 次捕获等待、投票映射与全部驱动选项继承 W268。

[默认配置器](OrcusH20Config.exe) 已更新到 W269。[切换前的默认配置器](OrcusH20Config-Previous-E13E9778.exe) 和 [W268 版本化配置器](OrcusH20Config-W268.exe) 均保留。以下为历史记录。

# W268 有线与无线 SensorLock · 配置器 1.50（实验版）

[鼠标更新器、设置与回退](../research/W268-LAB/README.md) · [配置器](OrcusH20Config-W268.exe) · [离线验证](../research/W268-LAB/RESULTS.md)

协议 0x0250。结构性 4 kHz 修复：07:40 停启重启路径在所有模式下不可达（W234 实测重启延迟 L≈100-105 µs，是门控/自适应模式回报率减半与 W250 冻结的根源），经典暂停调度删除，门控单独模式改读帧标记。投票映射、队列保留、写入限频与全部既有选项继承 W267。未实机验证主机侧 8 kHz 与标记质量。

[默认配置器](OrcusH20Config.exe) 已更新到 W268。[切换前的默认配置器](OrcusH20Config-Previous-E13E9778.exe) 和 [W267 版本化配置器](OrcusH20Config-W267.exe) 均保留。以下为历史记录。

# W267 有线与无线 SensorLock · 配置器 1.49（实验版）

[鼠标更新器、设置与回退](../research/W267-LAB/README.md) · [配置器](OrcusH20Config-W267.exe) · [离线验证](../research/W267-LAB/RESULTS.md)

协议 0x024F。保留所有非抬鼠待解码样本，避免解码延迟时隔拍丢报与合并 delta；`07:42` 写入隔拍限频以减少双帧间隙；CC5 捕获等待放宽至 8 次读取。原有相位、U、增益、门槛、逐拍/自适应和高级选项全部保留。未实机验证，尚不能确认 8 kHz 主机送达或逐帧曝光锁定。

[默认配置器](OrcusH20Config.exe) 已更新到 W267。[切换前的默认配置器](OrcusH20Config-Previous-E13E9778.exe) 和 [W266 版本化配置器](OrcusH20Config-W266.exe) 均保留。以下为历史记录。

## W265 有线与无线 SensorLock · 配置器 1.47（历史版本）

[W265 资料](../research/W265-LAB/README.md) · [离线记录](../research/W265-LAB/RESULTS.md)

更正：W265 存档镜像实际使用未加固的捕获守卫，原说明中关于 DSB 已生效和反向成因的断言缺乏依据。W266 的核对以实际镜像为准。

# W264 有线与无线 SensorLock · 配置器 1.46（历史版本）

[鼠标更新器及使用说明](../research/W264-LAB/README.md) · [配置器](OrcusH20Config-W264.exe) · [离线对照与限制](../research/W264-LAB/RESULTS.md)

针对 W263 有线无线标记全部跳过及无线读取掉速，改为两组标记，允许有界后移。驱动显示超时阶段、回调、跨拍和本机无线提交结果，修正 Raw Input 到达通知误判。保留原配置选项。未实机验证，重负载仍可能全部跳过。

[默认驱动](OrcusH20Config.exe) 已切换到 1.47/W265；W264 版本化驱动为 [OrcusH20Config-W264.exe](OrcusH20Config-W264.exe)，1.46 备份为 [OrcusH20Config-Previous-W264.exe](OrcusH20Config-Previous-W264.exe)。以下为历史记录。

# ORCUS H20 8K 配置器 1.45 · W263 实验版

[1.45 版本化驱动](OrcusH20Config-W263.exe)。保留 [W262 备份](OrcusH20Config-Previous-W262.exe)。[W263 鼠标更新器、参数说明和退出方法](../research/W263-LAB/README.md) · [离线结果和限制](../research/W263-LAB/RESULTS.md)

支持 W263 协议 `0x024B`。有线和无线均检查 SPI 标记配对和超时，更新了普通门控释放时间显示。驱动升级不会改变旧固件时序。仅离线验证，未确认真机曝光锁定或端到端延迟。以下为历史记录。

# ORCUS H20 8K 配置器 1.44 · W262 启用死机热修（历史版本）

[默认驱动](OrcusH20Config.exe)（切换前先用 [W262 版本化驱动](OrcusH20Config-W262.exe)）。W262（协议 0x024A）修复 **W261 实机确认的启用死机**：W261 重写 deadline 守卫时把定时器基址放进 r7，而接管 ISR 只保存 r0–r6（`push {r0-r6,lr}`）——启用 SensorLock 后第一拍就把被打断代码的 r7 覆盖成 0x5f9a3000，被打断流解引用即 HardFault，整机挂死（驱动报「诊断命令发送失败」、光标冻结）。W262 守卫改回保存集内的 r5（W256–W260 实机验证过的写法），回绕推进语义不变；新增 r7–r11 下毒回归（在 W261 hex 上精确复现失败）。仅离线验证，未实机刷写；详见 [W262 说明](../research/W262-LAB/README.md) 与 [离线结果](../research/W262-LAB/RESULTS.md)。**1.43 / W261 已停用**，驱动备份为 [OrcusH20Config-Previous-W261.exe](OrcusH20Config-Previous-W261.exe)；W260 驱动为 [OrcusH20Config-Previous-W260.exe](OrcusH20Config-Previous-W260.exe)。


# ORCUS H20 8K 配置器 1.43 · W261 SensorLock 修复版（已停用）

[默认驱动](OrcusH20Config.exe)（切换前先用 [W261 版本化驱动](OrcusH20Config-W261.exe)）。W261（协议 0x0249）修复了 W260 面板暴露的核心问题：**deadline 守卫在实机上每拍放弃整拍**（辅助跳过 ≈ 每拍、有效标记 0.0%、锁定从未生效，有线无线同病）。守卫改为回绕感知 + 跳过推进：标记窗口错过时推进到下一个仍可达的相位而不是放弃，探针恢复发射、观察恢复、锁定恢复。exit 完整泵对、0x20 IPR、自适应与全部既有选项不变。**实机发现启用 SensorLock 即死机（r7 覆盖），已被 W262 取代，不要刷写**；本段保留作对照，详见 [W261 说明](../research/W261-LAB/README.md) 与 [离线结果](../research/W261-LAB/RESULTS.md)。1.42 / W260 驱动为 [OrcusH20Config-Previous-W260.exe](OrcusH20Config-Previous-W260.exe)（备份在默认 exe 切换后生成）。


[默认驱动](OrcusH20Config.exe) 与 [W260 版本化驱动](OrcusH20Config-W260.exe) 一致。W260（协议 0x0248）基于 W259，修复其实测回归（卡顿 110→555、送达 8.7/10、启动卡顿簇）：W259 为省池空间把每次 END 出口的调度 poke 去掉了，RTOS 线程切换在配置高峰期被饿死。W260 出口尾块恢复完整泵对 `bl 泵; bl poke; pop`（与原厂逐指令一致），同时保留 W259 的"先处理后泵"次序（修 W258 读样被泵拖延的问题）。自适应、deadline 守卫、三次帧标记与全部驱动选项不变。仅离线验证，未实机刷写；详见 [W260 说明](../research/W260-LAB/README.md) 与 [离线结果](../research/W260-LAB/RESULTS.md)。1.41 / W259 备份为 [OrcusH20Config-Previous-W259.exe](OrcusH20Config-Previous-W259.exe)。


[默认驱动](OrcusH20Config.exe) 与 [W259 版本化驱动](OrcusH20Config-W259.exe) 一致。W259（协议 0x0247）基于 W258，用 W258 实机数据定位并修复残余合并 delta：反汇编证实原厂专用处理器是在**末尾**运行射频泵（SPI END `0x0e06d810 bl 0xe075880` 后 pop；TIMER130 同），而 W258 把泵放进了 ISR 入口——射频繁忙时泵先跑完回调清单，把传感器读样拖过 TIMER130 比较点，该拍无 decode、运动量并入下一报（实测：110 次卡顿、最大间隙 0.712 ms、counts 散布带过宽、规律性 0.25 ms 尖刺）。W259 把全部接管出口汇入一个 `bl 泵; pop` 尾块，泵序与原厂逐指令一致；调度 poke 仍由 TIMER130 原厂尾部每拍执行。自适应、deadline 守卫、三次帧标记与全部驱动选项与 W258 相同。仅离线验证，未实机刷写；详见 [W259 说明](../research/W259-LAB/README.md) 与 [离线结果](../research/W259-LAB/RESULTS.md)。1.40 / W258 默认驱动备份为 [OrcusH20Config-Previous-W258.exe](OrcusH20Config-Previous-W258.exe)。


[默认驱动](OrcusH20Config.exe) 与 [W258 版本化驱动](OrcusH20Config-W258.exe) 一致。W258（协议 0x0246）基于 W256，修复无线模式每报告位移增量（delta）偏高：反编译证实原厂**每个**中断处理器末尾都运行一对"泵"（`FUN_0e075880` 清挂起标志并回调清单——RF 发送环出队/发包状态机由它驱动；`FUN_0e0753c0` 内核配额错位时 pend PendSV），W256 接管后的 SPI END 是全镜像唯一跳过这对泵的向量，无线下每拍 4–8 次 SPI END 全部不再泵，发送环积压后运动回调持续累加到 `0x2300e044/e042`，主机看到合并后的大 delta。W258 在接管 SPI END 进入点内联这对原厂函数（与共享桩同序）；TIMER130 侧本就落入原厂尾部，无需改动。SPI END 中断优先级有线/无线均保持 0x20（W256 行为），停止恢复原值；W257 的"无线降优先级"路线维持撤回。自适应控制器、deadline 守卫、三次帧标记与全部驱动选项与 W256 相同；「采样 2 秒」保留「单事件 Δ」。本版仅离线验证，未实机刷写；详见 [W258 说明](../research/W258-LAB/README.md) 与 [离线结果](../research/W258-LAB/RESULTS.md)。1.38 / W256 默认驱动备份为 [OrcusH20Config-Previous-52352C7E.exe](OrcusH20Config-Previous-52352C7E.exe)。

# ORCUS H20 8K 配置器 1.38 · W256 实验版

[默认驱动](OrcusH20Config.exe) 与 [W256 版本化驱动](OrcusH20Config-W256.exe) 曾一致；默认现为 1.40 / W258。**1.39 / W257 已因实机反馈变差撤回，不再推荐**：无线与有线间隙增多，无线 delta 未改善。在默认 exe 被占用替换前，请直接运行 [OrcusH20Config-W256.exe](OrcusH20Config-W256.exe)。


实机反馈 W257 有线与无线的间隙均比 W256 多，无线 delta 也未改善；默认已回退到 1.38 / W256。以下为原发布说明，仅作存档：

W257 协议 0x0245，支持有线 SOF 和 Crystal ACK。它在 W256 基础上修复无线模式每报告位移增量（delta）偏高：**无线传输下 SPI 结束中断保持接管前的原厂优先级**，不再以 0x20 抢占射频/报告定时器中断；有线仍使用 0x20，停止接管时恢复原优先级。自适应控制器、deadline 守卫、三次帧标记与全部驱动选项与 W256 相同。「采样 2 秒」新增「单事件 Δ」（平均 |dx|+|dy| / 最大单事件），便于对比无线 delta 分布；优先级调整后无线「辅助跳过」可能增加、有效标记比例下降，位移读取仍每拍优先完成。本版仅离线验证，未实机刷写；详见 [W257 说明](../research/W257-LAB/README.md) 与 [离线结果](../research/W257-LAB/RESULTS.md)。

# ORCUS H20 8K 配置器 1.38 · W256 实验版

[默认驱动](OrcusH20Config.exe) 和 [W256 版本化驱动](OrcusH20Config-W256.exe) 一致。保留 [W255 驱动](OrcusH20Config-W255.exe)。下方旧版的默认文件说明只适用于当时发布的版本。

W256 协议 0x0244，支持有线 SOF 和 Crystal ACK。自适应模式将周期写入移到第一组标记后，时间不足时优先保留下一次位移读取。使用「采样 2 秒」时保持窗口在前台并快速移动鼠标。W255、W256 可同时对比固件与主机位移事件，W256 还可查看辅助跳过计数。建议从 8000 Hz、相位 20 µs、U 91、增益 2、净分 24 开始。只更新驱动不会更换鼠标内的调度。真机回报率和曝光同步仍待验证。[有线降速排查和退出方法](../research/W256-LAB/README.md) · [离线对照报告](../research/W256-LAB/RESULTS.md)

# ORCUS H20 8K 配置器 1.37 · W255 实验版

[默认驱动](OrcusH20Config.exe) 与 [W255 版本化驱动](OrcusH20Config-W255.exe) 相同。保留 [W254 驱动](OrcusH20Config-W254.exe)。下方旧版的默认文件说明只适用于当时发布的版本。

W255 协议 0x0243，支持有线 SOF 和 Crystal ACK。自适应模式每拍三次标记、一次位移。建议从 8000 Hz、相位 20 µs、U 91、增益 2、净分 24 开始。增益 0 固定 U，保留标记统计。旧协议沿用各自的控制器。只有更新鼠标固件后才会使用 W255 算法。尚未验证实际曝光同步和延迟。[实验步骤与退出](../research/W255-LAB/README.md) · [含启动与突变的压力回放](../research/W255-LAB/RESULTS.md)

# ORCUS H20 8K 配置器 1.36 · W254 实验版

[默认驱动](OrcusH20Config.exe) 与 [W254 版本化驱动](OrcusH20Config-W254.exe) 相同。支持 W235–W254。下方旧版的默认文件说明只适用于当时发布的版本。

[鼠标更新器、使用与回退](../research/W254-LAB/README.md) · [离线结果与限制](../research/W254-LAB/RESULTS.md) · [校验摘要](../research/W254-LAB/summary.json)

W254 以有线 SOF 或 Crystal ACK 为参考，提前安排双标记读取。连续同向时加快周期修正，标记重复时最多维持两拍原命令。建议 8000 Hz、逐拍控制、自适应帧同步、相位 20 µs、U 91、增益 2、门槛 24。增益 0 可作固定周期对照。高级调节、Motion Sync、Ripple 和恢复方向均保留。已验证 540 组模式与高级选项及 310 组增益与门槛。离线模型的突变滑差减少，稳态帧龄与抖动有所增加。尚未实测曝光或主机收包。

# ORCUS H20 8K 配置器 1.35 · W253 实验版

[驱动 1.35](OrcusH20Config-W253.exe) 与默认 OrcusH20Config.exe 一致。W253（协议 0x0241）把 W252 的自适应帧同步重构为有线 SOF 与 Crystal ACK 共用的双标记控制器：每拍一次完整位移读加两段帧标记读取，周期写入生效延迟折算进比较点，同向第 6 次起投票按 4 分计，连续 12 拍无法判断时从起始 U 重新捕获。修复 W252 投票平衡与队列 dispatch 计数（HW+108）冲突、X 轴反向两处成因（轴寄存器写入失败重试读回、RF 携带位移溢出改饱和）、接管前 SPI/配置档/互斥门控。SensorLock 页新增「填入建议值」（相位 20、U 91、增益 2、门槛 24）与「恢复方向」（重新初始化传感器并重新接管，配置保留）。建议先试相位 20、U 91、增益 2、净偏差门槛 24。仅离线实验，尚未验证逐帧曝光和主机收包。[更新器、模型、修复明细与退出方法](../research/W253-LAB/RESULTS.md)。

# ORCUS H20 8K 配置器 1.34 · W252 实验版

[驱动 1.34](OrcusH20Config-W252.exe) 与默认 OrcusH20Config.exe 一致。W252 的自适应帧同步改用每拍两次帧标记读取，保留连续、普通逐拍和高级调节。建议先试相位 20、U 91、增益 2、净偏差门槛 24。仅离线实验，尚未验证逐帧曝光和主机收包。[更新器、模型、回归与退出方法](../research/W252-LAB/RESULTS.md)。下方默认 EXE 说明仅对应历史版本。

# ORCUS H20 8K 配置器 1.33 · W251 实验版

[驱动 1.33](OrcusH20Config-W251.exe) 与默认 OrcusH20Config.exe 一致。W251 改回倍率 1，并在空读或抬鼠时跳过暂停，保留连续、逐拍、自适应和高级调节。仅离线验证，未确认主机 8 kHz 或曝光锁定。[更新器、测试结果及退出方法](../research/W251-LAB/RESULTS.md) · [原默认驱动备份](../backups/OrcusH20Config-before-W251-87A2734F.exe)。以下默认驱动说明仅对应历史版本。

# ORCUS H20 8K 配置器 1.32 · W248 实验版

[驱动 1.32](OrcusH20Config-W248.exe) 与默认 OrcusH20Config.exe 一致，支持 W235–W248。新增最近 END 相位偏差显示，修复开关关闭时异常回复被判成功的问题。W248 改进有线 SOF 与无线 ACK 异常恢复。仅离线验证，详见[测试、固件和退出方法](../research/W248-LAB/RESULTS.md)。下文默认 EXE 均指对应历史版本。

## W249 抬鼠标光标不动修复（2026-12-31）

用户实机反馈 W248 复发「抬起鼠标后光标不动，按键/滚轮正常」（W218 曾出现，W219 以 dispatch 屏蔽修复）。离线探针定位：R1 接管的 `hw_deferred` 把 ISR 快照直接交给运动 producer，其中 lift 样本的状态字节（bit3=1）未被队列 dispatch 屏蔽覆盖，可进入原厂抬起状态机（0xE06A0A4）并卡死运动投递。修复在 ISR 投递点就地清除该位（`ldrb/bic/strb` 三条指令，快照 sp+1），与 dispatch 屏蔽一致；真实 lift 状态仍由 ISR 记入 HW+0x6a 驱动暂停门控，XY/gate 字节不变。修复后探针确认 lift 样本 `AC BF…`→`A4 BF…`，仅 bit3 清零。test248 全绿（192 项原厂对照、50 次启停）、逐拍 26 组、自适应 104 组、恢复 180 组、有线/无线 × 连续/逐拍/自适应抬鼠序列投递存活。新 HEX SHA256 `955ccf74…`；鼠标更新器已用修复后 HEX 重打包（`ORCUS-H20-W248-ADAPTIVE-LAB-MOUSE-ONLY.exe`，EXE SHA256 `7e866880…`，内嵌明文校验 `955ccf74…`，Lab 模式不自动刷写）。附带发现：当前源码下 W247/W246 对照构建因 `hw167_body` 代码池不足无法复现（预先存在，与本次无关），对照以历史 JSON 为准。

# ORCUS H20 8K 配置器 1.31 · W247 实验版

[驱动 1.31](OrcusH20Config-W247.exe) 与当前 OrcusH20Config.exe 一致，支持 W235–W247。W247 修复有线和无线自适应窗口上限的恢复等待，启动前复核 8 kHz 和活动档。仅离线验证，突变场景多帧减少、空读增加。详见[实验报告、更新器与退出方法](../research/W247-LAB/RESULTS.md)。下方旧版本介绍中的默认 EXE 指当时的版本。

# ORCUS H20 8K 配置器 1.30 · W246 实验版

[驱动 1.30](OrcusH20Config-W246.exe) 与当前 OrcusH20Config.exe 一致。支持 W235–W246。W246 在有线及无线自适应模式中增加缩窗失败回退和连续运动下的快速搜索，采样时显示回退窗口及剩余等待组数。仅离线验证，部分场景仍有空读和多帧。详见 [测试报告与退出方法](../research/W246-LAB/RESULTS.md)。以下历史版本的 EXE 对应各自发布时的文件。

# ORCUS H20 8K 配置器 1.29 · W245 实验版

[驱动 1.29](OrcusH20Config-W245.exe) 与本目录 OrcusH20Config.exe 一致，兼容 W235–W245。[W245 实验说明、测试与退出方式](../research/W245-LAB/RESULTS.md) · [鼠标更新器](../release/W245-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W245-SYNC-LAB-MOUSE-ONLY.exe)。仅离线验证，未刷写。下文各版默认 EXE 说明仅对应当时发布的版本。

W245 在有线 SOF 和无线 ACK 两条路径上提前安排下一笔 SPI 事务，修复抬鼠后残留的无线校正和恢复时的计数跳变。选择 8000 Hz，勾选允许接管，选择模式并 APPLY。增益为 0 时门槛置灰，保留原值。连续、逐拍和自适应下均验证了四项高级调节的仿真寄存器写入。尚未测量真实曝光或 USB 延迟。

# ORCUS H20 8K 配置器 1.28 · W244 实验版

[版本化驱动](OrcusH20Config-W244.exe) 与本目录 OrcusH20Config.exe 一致。W244 需要在 8000 Hz 下手动接管。保留连续与 W243 逐拍模式，新增自适应窗口，先释放、后暂停、下一拍读位移。仅经仿真，依赖暂停后位移锁存。详见 [测试结果与失败条件](../research/W244-LAB/RESULTS.md)。

# ORCUS H20 8K 配置器 1.27 · W243 实验版

[驱动](OrcusH20Config-W243.exe) 与本目录 OrcusH20Config.exe 一致。W243 增加可选的 8 kHz 逐拍门控，支持有线 SOF 与 Crystal R45 无线 ACK。默认连续模式，门控下 U 改为控制释放时刻。仅通过离线仿真，尚未确认真机逐帧曝光。详见 [模式说明、失败条件与离线测试](../research/W243-LAB/RESULTS.md)。

# ORCUS H20 8K 配置器 1.26 · W242 实验版

驱动 [OrcusH20Config-W242.exe](OrcusH20Config-W242.exe) 与本目录 OrcusH20Config.exe 相同。支持 W235–W242。配套 [W242 鼠标更新器](../release/W242-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W242-R1-SYNC-LAB-MOUSE-ONLY.exe) 基于 H20 8K 1.10，仅离线验证，未刷写。无线仿真使用 Crystal R45，更新包不改接收器。

W242 恢复周期基值、增益和连续位移门槛的实际固件控制。W241 只存储这三个值，1.26 连接 W241 时会禁用对应控件。W239 及以上的高级选项读取失败时停止应用，不再用全零覆盖。W239 主机预设仅在已接管且 8 kHz 时自动重放。详细行为、构建与验证见 [W242 实验记录](../research/W242-LAB/RESULTS.md)。

## 历史版本

# ORCUS H20 8K 配置器 1.24 · Crystal R45

1.24 新增 **W240（0x0235）** 支持，并把 W240 旧调节字持久化到鼠标固件 MRAM 槽 `0x1A72E0`：固件启动时 `legacy_load` 读回 RAM（页 8 w11 可见），arm 时再校验并写传感器寄存器。驱动对 W240 只使用页 8：`R1Reference()` 把 w2/w9 与 accepted(w3) 规范化为旧页 7 数组，`R1LegacyWord()` 读 w11；`MeasureR1` 显示“接受参考”而非“错误”，旧调节字显示标签为 W240。**W240 下驱动 1.23 的 `w239-preset.txt` 自动重放不启用**，旧调节以固件 NVM 为主，避免主机预设覆盖；R1 相位/U/增益/门槛仍需 APPLY。W240 仅离线构建与测试，**未刷写、未实机验证**；详见 [W240 结果](../research/W240-LAB/RESULTS.md)。1.24 文件 `OrcusH20Config-W240-1.24.exe`（`h20-driver/OrcusH20Config.exe`、`OrcusH20Config-W240.exe` 与发布目录同步），SHA-256 `90d79a81273223966489f2d5dd004ca566edc6b2db4b5f01fb42af8d1511a0f9`。**W240B**（同协议 0x0235）是 W240 的 PRIMASK 热修复版，推荐刷 [W240B 更新器](../release/W240B-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240B-R1-NVM-LAB-MOUSE-ONLY.exe)，修复 SET 后中断被禁用导致的“应用后传感器配置或接管状态不符”；驱动 1.24 无需更新。

1.23 为 W239 增加驱动侧持久化：APPLY 成功后保存相位/U/增益/门槛/旧调节字/高DPI 到 `%APPDATA%\OrcusH20Config\w239-preset.txt`；下次连接 W239 且读到默认/不同值时自动停止、写入 5 字节 R1 载荷、重新接管并回读。应用默认（旧调节全零）会删除保存文件。**这是驱动侧恢复，不是固件 NVM**：未运行驱动直接开机仍为默认。1.23 文件 `OrcusH20Config-W239-1.23.exe`（`h20-driver/OrcusH20Config.exe` 与发布目录同步 1.23），SHA-256 `c2dcf9b52be0a5d9925c16e05e77b7f01dec6342c0acf8afea2caf7cfcfbf447`。

1.22 修复 W239 上 APPLY 后误报“应用后传感器配置或接管状态不符”：APPLY 后读回页 8 之外再读页 7 w9 的旧调节字，再与界面比较。固件无需重刷（仍为 W239）。1.22 文件为 `OrcusH20Config-W239-1.22.exe`（发布目录 `OrcusH20Config.exe`/`OrcusH20Config-W239.exe` 同为 1.22）；SHA-256 `8fc255b500b9de4212bfbe87e1c4856a3fa380134c244d3878f3e505255725ad`。

1.21 新增 W239（0x0234）支持：在 R1 下恢复 Advanced Sensor 的 **CPI Downshift、Set-down 平滑、停后抗抖/死区、高 DPI 滤波**。W239 的 R1 SET 8 追加 2 字节旧调节字，arm 时写对应传感器寄存器；驱动读取页 7 w9 回填并启用这些控件，APPLY 时发送 5 字节并读回验证。**固定传感器 FPS、B/C 组、btnTiming/btnStudy 在 R1 下仍禁用**（ForceFPS 会与 R1 动态 U 调节冲突）。W239 仅离线构建与测试，**未刷写、未实机验证**；详见 [W239 结果](../research/W239-LAB/RESULTS.md)。W237/W238 下这些旧控件仍按原设计禁用。W239 去掉了 GET 页 2/3/4/5 且不含 W238 诊断计数。

1.20 新增 W238（0x0233）支持与只读诊断显示：SensorLock 页采样后追加“W238 诊断：重传忽略 / 节拍拒绝 / 全空读 / 残差 µs”，读取页 7 的 w0/w2/w6/w7。W238 仅鼠标固件；Crystal 接收器无需更新。

新增 SensorLock 页，支持 W235、W236、W237、W238、W239、W240。连接鼠标线时优先走有线。无线时保留接收器并拔掉鼠标线，重新读取。仅 8 kHz 可接管，选择参数后点击 APPLY，易失参数重启后恢复默认。W235 没有连续门槛。W235/W236 无线可读、启停，改参需接线。W237/W238/W239/W240 支持无线改参。旧五相参数在 R1 下禁用（W239 恢复其中 CPI 降档/平滑/死区/高 DPI 滤波四项；W240 将这四个旧调节字持久化到固件 MRAM）。

点击采样 2 秒并持续移动，查看参考来源、更新次数、最近 END 相位和运动命中率。静止时可能没有新 ACK。无线不显示鼠标本地 USB busy 作为接收器状态。接管不代表逐帧锁定。关闭驱动不会自动停止接管。详见 [W237 无线验证](../research/W237-LAB/RESULTS.md)、[W238 离线结果](../research/W238-LAB/RESULTS.md)、[W239 结果](../research/W239-LAB/RESULTS.md) 与 [W240 结果](../research/W240-LAB/RESULTS.md)。


## W233 有线固定脉宽实验 · 配置器 1.18

[实验说明和回退](../research/W225-LAB/W233.md) · [驱动](../h20-driver/OrcusH20Config-W233.exe)

在 W232 基础上整体平移两笔事务 4 µs，保持间隔 24 µs。新增四档读取点、调相补偿和分组比较。仅离线验证，未刷写，尚未证实逐帧曝光。Crystal 无需更新。

Windows x64、.NET Framework 4.x。本轮离线验证版本运行 OrcusH20Config-W233.exe。非官方实验版本，基于 1.10。驱动不自动刷写。R45 尚未在实机安装，请先保留原始镜像和恢复工具。

## W232 有线写入时序实验

[驱动 1.17](OrcusH20Config-W232.exe) · [实验、判读和回退](../research/W225-LAB/W232.md)

W232（0x022C）固定 70 µs 读取，第二次事务按伪随机序列在 26/30 µs 切换。仅离线验证。请使用对应版本的采样工具，W231 和 W232 的页 4 统计布局不同。

## W231 有线交替读取实验

[实验与回退说明](../research/W225-LAB/W231.md) · [驱动 1.16](OrcusH20Config-W231.exe) · [鼠标更新器](../release/W231-MOUSE-1.10-CUSTOM-UPDATER/README.md)

W231（0x022B）上电不再自动接管。以有线 8K 手动应用 SensorLock 后，在有线采样分析中启动限时实验。固件扫描 66–74 µs 并复查候选数据边界。结束恢复 70 µs。没有实机曝光测量。Crystal 无需更新。

## 在线调频

无线页使用接收器本地接口 37B0:0036 MI_02。首次需要支持新命令的 R45 CPURAD，CPUAPP 沿用 Crystal 1.10。鼠标使用正常原厂无线表的兼容版本，例如 W226。若以前刷过双端固定锚点实验版，需先恢复匹配的原厂无线表。

1. 只连接一个 Crystal 接收器。打开 Wireless · 无线频点，驱动会查询已保存策略、当前五个数据槽和两个原厂连接锚点。点击「读取接收器」可刷新。旧固件会拒绝新命令，保存按钮保持禁用。
2. 选择「固定数据频点」并填写第一格，或选择「自定义五频跳频」并填写五个不同的频点。可选 2403–2480 MHz，每个值与两个当前锚点均需相距至少 3 MHz。固定模式把同一频点写入全部五个数据槽，连接和重连使用原厂锚点。
3. 点击「保存到接收器」。驱动重新核对接收器、旧频表和锚点，写入后再查询校验。保存不会主动断开当前连接。超时后先读取再判断，程序不盲目重发。
4. 关闭再打开鼠标，让它重新建链。点击「读取接收器」检查当前数据频表。接收器断电后会从 MRAM 重新加载。若锚点变化引起冲突，本次建链使用原厂选频，保留保存值。
5. 要撤销固定频点，选择「原厂自动跳频」，保存并重连。鼠标的 Factory Reset 不负责清除 R45 的独立记录。

调频不依赖 SensorLock 或 8000 Hz。固定单个数据频点会降低规避同频干扰的能力。当前数据频表表示接收器选频结果，无法直接证明空口质量或鼠标已同步。

R45.hex 是开发用接收器 CPURAD Intel HEX，不能直接当作厂商升级包，也不能写入鼠标或 CPUAPP。详见 [R45 存储和测试说明](../research/W225-LAB/rx/R45.md)。

## W229 无线传感器配置修复

W229 修复“无线模式下应用传感器配置后提示传感器配置读回不符”。根因是原厂接收器的 target 2 中继先按请求 `q[4]` 扫描非零字节再裁掉尾零，而旧页 8 SET 只声明 8 字节，导致位于 `q[15..16]` 的 flags 与 fpsId 两个字节没有转发；鼠标收到的是 `00 00`。W228 及更早固件还把长度 8 编入 target 校验，因此仅改驱动不能兼容旧鼠标固件。

W229 鼠标固件允许无线页 8 SET 声明 16 字节，GET/停止/接管仍使用 8 字节；驱动 1.14 在经接收器中继写入页 8 时发送 16 字节。W229 保留 W228 的 07:40 A/B 对照，运动时序路径不变。**无线修改停后抗抖、高 DPI 滤波、固定帧率、平滑修复和下降沿开关需要 W229；旧版经无线只能读取，驱动会明确提示更新固件而不是发送会写坏的旧格式。** 有线页 8 配置仍沿用 8 字节请求。修复不需要改接收器中继，现有 R43/R45 接收器可继续使用；只需更新鼠标到 W229。

在线频点页使用接收器本地接口；只更新鼠标可用 [W229-MOUSE 更新器](../release/W229-MOUSE-1.10-CUSTOM-UPDATER/README.md)，Crystal R45 与 W229 的组合包见 [W229-R45 更新器](../release/W229-R45-1.10-CUSTOM-UPDATER/README.md)。更新器仍是未签名实验包，只供可恢复设备使用。

## W228/W229 无示波器 A/B 对照

W228/W229 鼠标可通过 Advanced Sensor 页的「B 组 · 无上升沿」切换 07:40 写入方式，点击 APPLY 后生效。默认 A 组。单击「有线采样分析」在前台采集 12 秒，仅将汇总保存至文档目录 ORCUS-Pulse。需要有线、已接管和已应用。只比较运动数据的周期性，无法从 Raw Input 证明逐报告曝光。详见 [W228 操作和判读](../research/W225-LAB/W228.md) 与 [W229 实现及曝光验证边界](../research/W225-LAB/W229.md)。

## W230 完全不写 07:40 的对照

W230（协议 `0x022A`）在 W229 基础上把原 B 槽改成真正的 C 组：A 组仍是每拍 `07:40=0x41→0x40`，勾选 C 组时两次 `07:40` 事务变成读取 `07:40`，不再写该寄存器；其余 Bank 切换和运动读取不变。驱动 1.15 会自动把复选框显示为「C 组 · 不写 07:40」。因此可用 A–C–C–A 对比自由运行基线与固件触发，再和 W228/W229 的 B 组（写 `40→40`）一起区分“写动作”与“bit0 上升沿”。详见 [W230 判据与步骤](../research/W225-LAB/W230.md)；鼠标更新器见 [W230-MOUSE](../release/W230-MOUSE-1.10-CUSTOM-UPDATER/README.md)，与 R45 的组合包见 [W230-R45](../release/W230-R45-1.10-CUSTOM-UPDATER/README.md)。

## W227 时序实验

使用 W227 鼠标固件时，在 Advanced Sensor 页选择「8K 同周期实验」再点 APPLY。此操作选择 8000 Hz、SensorLock、固定 8000 fps，保留 Motion Sync 和其他选择。固件读回三个帧率寄存器。估算周期相同无法证明逐帧同步。W226 及以前保留原有配置入口，实验按钮不可用。详见 [W227 原理与采集说明](../research/W225-LAB/W227.md)。

## 传感器和按键

Basic 页可设置回报率、直线修正、LOD、1–5 个 CPI 档位和独立 X/Y。Buttons 页的五个滑条共用档案消抖值，SPDT 预设对应 0/2/4 ms。

Advanced Sensor 页保留原厂 Ripple、Motion Sync、Tracking、角度、CPI 降档、落地平滑和固定帧率选项。W226 新增两项实验调节。选择 8000 Hz、启用 SensorLock 后选择档位并点击 APPLY。低回报率关闭接管。高级配置保存在 RAM，重启后需重新应用。

| 项目 | 档位与寄存器 |
| --- | --- |
| 停后抗抖 / 死区 | 06:6B 跟随原厂（轨迹值 0x20）、0x00、0x3F。该寄存器可能影响停止运动后的抗抖超时。0x00 不能直接解释为零死区。 |
| 高 DPI 滤波 | 0D:4F 跟随 Ripple、关闭 0x00、低 0x80、中 0x81、高 0x82。覆盖档在接管时优先，写入后触发 00:47=1。档位名沿用参考项目，实际滤波强度尚未标定。 |

接管时写入并读回覆盖寄存器，失败走原生配方恢复流程。选择跟随原厂并应用可撤销覆盖。原厂 Ripple 开关仍存储在设备档案中。原厂重放、切换档案等场景下是否持续生效需上机验证。

W222–W225 共用 schema 0x0225。刷新只读，无法仅凭默认值认定为 W225。启用落地平滑时旧固件可能拒绝。W226=0x0226、W227=0x0227、W228=0x0228、W229=0x0229、W230=0x022A；旧版本禁用较新的调节，无线写入页 8 需要 W229 或更高。驱动优先使用有线 37B0:0042，其次经接收器 37B0:0036 中继。

W226 修订版继续使用 0x0226。勾选 SensorLock 表示允许接管，状态栏的“SPI 接管中”来自设备读回，无法证明每次曝光与 USB 轮询一一对应。驱动在诊断超时或协议未知时禁止写入。基础配置未通过校验时不会启动接管。离线预览禁用重新读取和恢复出厂。

## 构建和测试

在 h20-driver 目录用 PowerShell 运行下列命令。固件脚本依赖本仓库 OrcusConfig 下的构建基底、Python、Capstone、Keystone 和 Unicorn。保留相邻研究目录。驱动独立构建，无需内置固件。固件构建需要保留 R43.hex 原文件。

~~~powershell
Push-Location ../research/W225-LAB
python recipe226.py
python recipe227.py
python recipe228.py
python recipe229.py
python recipe230.py
python test_wireless_cfg.py
python test230.py
python test229.py
python test228.py
python test_wireless_ref.py --w228
python test_early_publish.py --w228
python test227.py
python test_wireless_ref.py --w227
python test_early_publish.py --w227
python test_exposure.py
python test226.py
python test_lift226.py
python test_wireless_ref.py --w226
python test_early_publish.py --w226
python test_clock.py
python test_channel.py
Push-Location rx
python radio45.py
python test45.py
Pop-Location
Pop-Location
python build_driver.py --w228
python test_driver.py --w228
python build_driver.py --w229
python test_driver.py --w229
python build_driver.py --w230
python test_driver.py --w230
.\OrcusH20Config-W230.exe --demo
~~~

离线截图使用 --screenshot out.png --tab 0 到 3。截图强制使用演示数据。详见 [W226 验证记录](../research/W225-LAB/W226.md)。


