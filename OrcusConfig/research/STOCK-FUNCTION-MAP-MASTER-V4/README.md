# STOCK-FUNCTION-MAP-MASTER-V4 · 原厂普通功能索引第四版

**V3 的204个已识别普通地址增至214个：鼠标154，接收器60。** 这次只合并六份已完成普通研究的明确元数据，保留 V3 及之前快照，不重新读取/扫描固件，不运行新原指令回放或设备、不生成/刷写固件、不轮询上游。新增功能入口、内部普通分支、数据锚与边界严格分开。

## 1. 已知范围，不是反编译完成百分比

|固定原厂 0.0.1.9 镜像|V3普通入口|V4普通入口|独立目录已声明跨度并集|镜像定义字节（代码、数据、表等）|
|---|---:|---:|---:|---:|
|Mouse CPURAD（a79c4593…ad7ed）|144|154|11354 B|175770 B|
|Receiver CPURAD（3c78ed55…c4d3）|60|60|未知（未声明可靠跨度）|93564 B|
|Receiver CPUAPP（d4745dbd…cf1）|0|0|未知|43056 B|
|Mouse CPUAPP|未知|未知|未知|已知原输入清单缺独立镜像|

**11354/175770≈6.46%** 是已登记有限源字节比较范围占鼠标原镜像所有定义字节的比例，V3同口径6.32%。另外包含明确内部普通片段/代码锚与辅助普通证据的合并有限跨度为12678 B。这些面积既非完整原厂代码体积，也非反编译百分比；接收器范围未知不可假算，三份已有镜像定义字节总和312390 B 不可当完整代码分母。完整复杂函数及全固件反编译率保持未知。

|最具体的普通证据范围|Mouse|Receiver|合计|
|---|---:|---:|---:|
|完整原单指令返回小函数|1|0|1|
|有限源跨度的普通入口/局部块|135|0|135|
|已定位入口、无声明长度|8|49|57|
|仅已定位外部边界|10|11|21|
|总计|154|60|214|

鼠标132个、接收器46个普通地址带原生虚拟回放证据；显式静态标签23/47个。标签可重叠，不能加总为函数总数。新的辅助 IN callback 转发及已知边界不是新证实键盘/媒体 producer 或完整实现。复杂完整函数证明仍为0。

## 2. V4 独立去重来源

同一固定原厂镜像角色、SHA及规范化普通入口只计一次；内部片段按确切地址单列，同一锚地址增证不另加。普通 RAM 数据锚不用 Thumb 地址归一或当作 ROM 代码跨度。

|增量来源|新增独立入口/已知外部边界|既有入口新证据|新非入口锚|旧锚增证|
|---|---:|---:|---:|---:|
|STOCK-WHEEL-IDLE-DETAIL|0|5|5|1|
|STOCK-AUX-PRODUCER-DETAIL|2|0|0|0|
|STOCK-SAMPLE-IDENTITY-DETAIL|0|2|3|0|
|STOCK-IDLE-LIFECYCLE-DETAIL|8|2|8|0|
|STOCK-LOD-SETTINGS-DETAIL|0|0|11|0|
|STOCK-BATTERY-STATUS-DETAIL|0|0|5|0|
|合计（52个新元数据行）|10|9|32|1|

- 原 V3 的普通辅助 IN completion 指针锚现有单条直接转发证明，升级为实际已注册 callback veneer；从 active 非入口表移出，旧证据保留清晰的晋级记录。直接调用目标仅作为 B 级普通 callback 边界（首次未知状态门即止），不分析其后续或视为已确认 producer。
- 普通 sleep/recovery 源8个新增独立普通入口，2旧入口补充；普通 setter branches/mid-body/static fragments 单列。其中静态另一路 one-unit helper prefix 的独立调用/触发未证，保守留非入口锚。
- LOD的11个已知普通配置内部 route/扩展跨度与 battery 的5个内部普通读取/公共回复片段皆不冒充新函数。
- 新的32个非入口地址加入、1旧锚增证、1旧锚升为入口，故当前 active 非入口锚=19+32−1=50（鼠标42，接收器8）；不计入214。
- [WHEEL-IDLE-OWNER-REFERENCE](../WHEEL-IDLE-OWNER-REFERENCE/REPORT.md) 的十项正常源级参考对照，以及之前五项 rate-transition source reference，只是实现方案，增加原厂独立函数数0。

## 3. 本轮普通功能证据实际意义

### 报告正确性与低延迟

- [无 decoded callback 的 wheel 普通依赖](../STOCK-WHEEL-IDLE-DETAIL/REPORT.md)：原合法 mode4 下，轮轴增量已由正常 worker消化为 pending，但没有 decoded motion callback 时，所验证的正常 timer/inactive maintenance/software SOF 和独立按键报告没有消费 wheel pending。第一份有效零XY样本才带出保留轮量；不等于实机已发生真正停帧。独立 owner 参考明确需要真实 ordinary ingress、可撤销 ready、报告和每次尝试身份，不能直接部署第二发送者。
- [上游 pending 与普通采样身份](../STOCK-SAMPLE-IDENTITY-DETAIL/REPORT.md)：普通 source allocator 明确拒绝保留旧位移，后一份真实六字节零XY数据回调即使首flag=0也能完成旧 pending一次；完全无回调或已有零长度拒绝门则不同。两个普通16-bit计数分别为callback-entry和motion-valid分支；它们不等于真实曝光、回报率或已收到报告。W134可保留普通XY/两状态，但两个共享latest raw side状态不是每个采样独立信息，观察时不能为旧 sample 补身份。
- [辅助普通 HID](../STOCK-AUX-PRODUCER-DETAIL/README.md)：现已定位普通已注册 IN completion 的转发并止于直接回调边界；无合法 keyboard/media producer调用链、优先级或独立重试证据。共同 controller mutex 的潜在争用和两个合法端点软件队列的共存性质不变，不能据此删类或改优先级。

### 设置、休眠与恢复

- [普通 idle/休眠](../STOCK-IDLE-LIFECYCLE-DETAIL/REPORT.md)：六种合法睡眠预设独立存储（60～1500秒），显式普通 shutdown work注册与重设、普通线程恢复请求有限软件前缀已证；实际硬件计时/完整 wake、无回调与有效零XY、真实用户输入唤醒来源仍未证明。合法设置 echo 并非 readback，已有原厂普通 rate selector0 fixture 可保持旧存储，当前 W140 实际回读已严格处理，未重复修复或声明实机故障。
- [LOD与普通 feature 应用链](../STOCK-LOD-SETTINGS-DETAIL/REPORT.md)：六类正常配置中，五档LOD及 Motion Sync/Ripple/角度/角度修正等合法存取、活动profile发起既有普通 callback与非活动profile仅存取的区别明确。当前实际物理设置、0.1mm自由细调及曝光相位不由 readback 证明。Tracking active 路线在未知底层模式服务之前停止，不能把其映射为真正 SensorLock。
- [电量与普通状态](../STOCK-BATTERY-STATUS-DETAIL/REPORT.md)：普通 getter 在 opaque 既有 gate 允许时返回缓存两字节；第二字节0～100支持普通电量读数意义，第一字节与缓存新鲜度、充电、低电实际降速效果未证。W140不是实时电量面板。正常休眠预设与普通 cached battery 回复仍是独立数据。

## 4. 未来实际优先事项

[gaps.json](gaps.json) 有15项普通缺口与指向既有证据，避免重复模拟。优先明确真正 accepted/retired/cancel report 与每次尝试同一身份、独立真实 ready 与上游 source retention，区分队列拒绝和采样缺失。普通滚轮在真正没有 callback 的情况下需可靠独立 owner，但不许制造事件或误用旧路径。采样时序需实际 accepted acquisition、worker、该报告与 SOF/USB 时序归属；当前普通 counters 和 latest 状态无法代替这些事件。还需正常合法睡眠/恢复/配置应用同一世代的首报验证及真实物理低延迟量测，避免 software timer/状态、配置读回或虚拟 fixture被误认硬件 SensorLock。

原 factory配置值和实际物理生效、内部算法/真实平滑保持区分；现有 W140 保留完整普通回读与错误提示，不将设备 echo 当成功。CPUAPP 普通职责尚未知（接收器 CPUAPP 可读但0独立普通入口，鼠标CPUAPP 单独镜像未在既有范围）；exact R38可读发布镜像未证。未知、安全排除或保护区不计，绝不凭33个局部锚增加完整函数计数。

## 5. 文件和复核

    python -B merge_v4.py

保留 [V3](../STOCK-FUNCTION-MAP-MASTER-V3/README.md)、[V2](../STOCK-FUNCTION-MAP-MASTER-V2/README.md) 和 [V1](../STOCK-FUNCTION-MAP-MASTER/README.md)。本目录 master.json 为逐入口与非入口证据索引、旧anchor晋级追溯、范围统计；gaps.json 为15项普通待证清单。本轮只核对21项已冻结普通元数据/报告 pin 和三份旧SHA清单，连续两次生成一致，verify.log/SHA256SUMS.txt 可独立核验。没有源码重建、实机动作或固件包。

