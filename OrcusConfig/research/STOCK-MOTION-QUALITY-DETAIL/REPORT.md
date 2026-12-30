# 原厂普通运动质量详情：可选速度滤波、增益曲线、3200 DPI、机械按钮延时边界

独立增量 `STOCK-MOTION-QUALITY-DETAIL`，保留此前80+11入口地图、其他研究和固件。只读已有原厂 CPURAD 明文普通运动/按钮源码、实际已确认普通合法设置入口；纯虚拟 CPU/RAM，所有真实 sensor/USB transport/物理按钮外部事件为已注明 fixture。无设备/HID、无物理 MMIO、无固件生成、不改保护、签名、鉴权、配对、加密、权限或未知外设，不轮询上游。

## 1. 实质新算法还原：可选的速度估计 IIR 和非线性 gain，并非生成位移中间帧

上轮 `history_transform` 只定位普通已知边界。本轮把实际原函数分解为三个已证普通数学入口：

| 入口 | 高层行为 | 证据 |
|---|---|---|
| `optional_gain_transform` (原 `e06886c`) | 当前 X/Y 乘当前 gain/normalization，加带符号残余，向零截断并 signed16 clamp，残余跨样本保存 | 原厂/W134纯 native 虚拟算术 |
| `periodic_speed_estimator` (原 `e06875c`) | 将周期累积XY的整数向量长度换算为速度；按已有状态和正常时间参数执行一阶Q16速度滤波，再求 gain | 原厂/W134纯 native 虚拟算术 |
| `curve_interpolate` (原 `e08006a`) | 按给定的 speed/gain knot 及 tangent 做 Q16 三次 Hermite 型增益插值，端点保持、区间夹紧和正数四舍五入 | 原厂/W134纯 native 虚拟算术 |

这是**可选速度相关增益**（可能属于用户曲线/加速相关功能，但没有找到已证的普通UI名称和数据来源）。原普通 `history_transform` (`e069228`) 将当前普通运动加到两轴 signed32 累积、进行 signed32 饱和，并把同一次输入立即传入 gain transform。已知普通 maintenance (`e0692dc`) 取出并清除同一累积，在原指令中 clamp 到 signed16，然后以名义 argument1000调用速度估计。共享的普通 flag、累积XY及 gain-state 引用完全相符。

### 1.1 当前位移转换（高层等价，正常正分母域）

```text
if optional per-profile curve gate is active:
    periodic_sum_x = clamp_signed32(periodic_sum_x + current_x)
    periodic_sum_y = clamp_signed32(periodic_sum_y + current_y)
    g = ordinary current gain   # helper内部有状态flag关闭时的100默认
    denominator = 100 * max(ordinary pre-normalization scale,1)
    for each axis:
        wide = current_axis * g + carry
        output_axis = truncate_toward_zero(wide / denominator)
        if output outside signed16:
            output_axis = clamp_signed16(output_axis)
            carry = 0
        else:
            carry = wide - output_axis * denominator
else:
    do not enter this optional transform
```

原数学在纯虚拟状态下、gain150/scale1（仅合成数值例，不是建议给用户开启/写入）：

| 当前 XY | 原生输出 | signed carry |
|---|---|---|
| (1,-1) | (1,-1) | (50,-50) |
| (0,0) | (0,0) | (50,-50) |
| 再 (1,-1) | (2,-2) | (0,0) |
| (32767,-32768) | (32767,-32768) | (0,0) |

可见**余数保存不等于额外帧插值**：中间零运动仍输出零，前一残余不会自动生成新位移；实际 gain 随速度可能让后续真实位移变化，故若该可选曲线启用，不能说输入完全线性，也不应为“零延迟”盲删 carry。

### 1.2 周期速度估计（只针对已证普通数学路径）

```text
if current optional curve gate disabled:
    clear native periodic XY accumulator; no curve speed calculation
else:
    observed_x,y = signed16_clamp_and_take_periodic_sums()
    magnitude = floor(sqrt(observed_x^2 + observed_y^2))
    instantaneous = floor(magnitude * scaleA * 100000 / (scaleB * dt))
    if initialized and 0 < dt <= 19999:
        alphaQ16 = floor(dt * 65536 / (dt + 1000))
        speed = old_speed + floor((instantaneous-old_speed)*alphaQ16/65536)
    else:
        speed = instantaneous
    gain = min(native gain cap, gain_curve(speed))
```

正常正比例/正 dt 的合成纯算术（scaleA/B=1；期望 gain curve 两点为速度0/1000、增益100/200，端点零 tangent）：

| 给定累积XY / dt | instant speed坐标 | 原生 speed 状态 | 原生 gain |
|---|---:|---:|---:|
| (3,4)/1000 | 500 | 500 | 150 |
| (0,0)/1000 | 0 | 250 | 116 |
| (3,4)/1000 | 500 | 375 | 132 |
| (0,0)/1000 | 0 | 187 | 109 |
| (3,4)/20000 | 25 | 25 | 100 |
| (1,1)/1000 | 100 | 62 | 101 |

第三次往返确认 Q16 递归速度历史；负差右移向负无穷（250→375→187）。长 dt 路径重置而非继续 IIR。原厂正常 maintenance 代码传1000，但 W159 的同一共享 timer 理论名义为8×115，实际物理时间未测，不能把名义参数换算成实际鼠标平滑毫秒。上述**是 gain/speed state 的滤波**，不是对 X/Y 直接做低通平均；对实际短往返、加速度曲线体感的影响必须先确认独立可选状态有没有启用。

### 1.3 Gain 曲线插值（正常单调双点合成验证）

以 Q16 的区间参数 t、t²、t³ 计算常见 Hermite 权重 `h00=2t³-3t²+1, h10=t³-2t²+t, h01=-2t³+3t², h11=t³-t²`，乘端点 gain 和经区间跨度缩放的切线，保留 Q16 整数截断，再限制在两端点 gain 之间、`+0.5`取整。输入 speed 在端点外直接取端点。原码的固定点实现与下面三个合成曲线逐点一致：

| 两点 speed坐标1000/3000，gain100/200 | 1000 | 1500 | 2000 | 2500 | 3000 |
|---|---:|---:|---:|---:|---:|
| 端点 slope 0 | 100 | 116 | 150 | 184 | 200 |
| slope 5（按原点尺度的Q16值） | 100 | 125 | 150 | 175 | 200 |
| slope 50（故意构造数学超调） | 100 | 200 | 150 | 100 | 200 |

第三行验证局部 gain clamp 确实起作用，不是实际合法用户曲线参数。没有设置任何未证用户曲线、没有寻找其私有配置接口。Hermite 在这里填充的是**速度到增益的函数值，不是传感器位移帧**。未推广至所有非法/非单调表、未知校准/归一化状态或任意数据域。

## 2. 3200 DPI 正常 mode4 软件路径：真实普通软件 replay（不是物理传感器）

历史 W134 `installed.log` 只证明当时 3200 / mode4 / 8k 的版本配置快照，没有独立可选曲线状态、X-only adjustment 值或实际 ADC/SPI/曝光。下面使用普通合法 factory 设置、原厂 normal mode4 descriptor、真实普通 motion producer/worker、普通 source heap/FIFO、USB report ring、ordinary endpoint/class/driver 软件完成链，沿用原有 W158 软件 fixture；移除 `motion_flag` 与普通 DPI apply 的旧 stub，让原 gate/axis 算法实际执行。Sensor setup/真实物理 USB 外边界仍是 fixture。

在已确认的**普通初始独立 curve-state flag=0**、额外 X tune字段0、3200/3200 合法普通有效 pair（上一详情证实 overcap scale disabled）的两组情况下：

1. 初始普通 factory settings。
2. 合法 ordinary Angle snap、Motion Sync、Ripple 开，Angle+30；已知普通 sensor callback 由 fixture 接收，同一 decoded input 回放，只检验后段 MCU软件，不判断物理 sensor 原始数据。

对每个镜像/每组7个 decoded motion callbacks（共28次），真实 ordinary source 及模拟 endpoint completion 结果完全相同：

| 依次 decoded XY | 新 ordinary report |
|---|---|
| (1,-1) | (1,-1) |
| (0,0) | 无 |
| (17,-9) | (17,-9) |
| (0,0) | 无 |
| (-17,9) | (-17,9) |
| (32767,-32768) | (32767,-32768) |
| (0,0) | 无 |

7次真实普通 gate/axis_scale（flag off直通）均执行，0次 optional history/gain 和 0次 optional periodic speed estimator（普通 inactive maintenance也走过），没有多出的位移报告和滞后的运动尾巴。在这个**无积压、每次正常可提交的单份普通样本 fixture**中，MCU 的已知普通算法没有位移重采样、分帧插值或低通平均。真实 sensor raw 变化、ordered transport、物理回报率和端到端延迟没有测量。不能据此声称任意实际配置或所有历史输入都“零平滑”。

另用 W135 已知 ordinary setting storage fixture（无 sensor descriptor，合法写入而不是运行其他模式）核对6个 feature toggle、角度+30/-30/0，共9次。它们实际改动的是：Angle snap普通字段+57、Motion Sync+56、Ripple+58、Hyper+59、Separate X/Y+5a、Tracking+5d、Angle为+5c；均未改变独立每profile28B曲线表、被 motion gate 读取的单独 curve-enable 或 X-only adjustment 字段+5f。**Hyper 完整活动模式不在这组 native same-mode raw replay**：普通 Hyper enable 探索在另一个 mode/service fixture 边界停止，没有映射缺失硬件或继续执行，未判定 Hyper 实际 motion质量。Separate/Tracking也仅已证 storage 和已有普通 mode4路径范围，不将所有模式合并。

`motion_callback` 另有基于 signed profile 字段+5f 的单轴整数修正：字段变化重置 carry，非零时以 `(字段+10)/10` 在 X 上进行带符号整数累积、余数和限幅（静态 source 支持），不是 Angle +30 的同一字段。用户常规上述设置在本 fixture 没有打开它。其合法用户配置入口和确切名称尚未确认；不猜写字段、不试未知控制。

## 3. 普通机械按键：Rapid flags 和延时参数的真实来源（不虚构去抖时间）

上一详情定位两个普通按键 edge/continuation 状态机。现在把 W135 普通 Rapid slot1/2 的合法0/1界面设置与这两个状态机分支建立实际联系：普通 storage native 回放 `(0,0),(1,0),(0,1),(1,1)` 两个 flag 各自写普通 profile+17/+18，原 `ordinary_button_edge_state` 已核对的 mapped press/release eligibility 读取确实比较这两个字段。它们是正常分支控制，不是已经测得的去抖微秒值，不能据此保证 physical zero debounce。

另外新定位 `ordinary_button_delay_profile_cache`（原 e06c108）把当前 profile 六个普通字节(+7..+c)复制到 native delay/state cache；三个已知 mapped button state machine 使用的获取 helper（e06c150/e06c15c/e06c168）确实读取 cache 中对应三个普通 byte。原 `ordinary_button_continuation_schedule` 有已证普通分支将该类 byte 转为延时参数 `(value*31250+999)/1000` 取整（value=0单独处理）。纯数学示例0/1/2/5/10得到0/32/63/157/313的内部 delay 参数。**参数真实时基/完整 UI 对应和实际机械去抖等待尚未得到证明；这些不是设备µs或ms实测。**只核对原指令结构和已知普通 getter 引用，没有运行真实 timing/peripheral 函数或写未知 delay 字节，没有猜用户按钮映射/物理针脚。后续需已授权普通 UI 的确切 delay setting 和同一个单调时基的正常事件证据才能评价某项 Rapid 是否减少实际 click latency。

## 4. 用户日常3200的普通软件证据矩阵

| 候选机制 | 3200 普通 mode4 当前已知 | 仍未知 |
|---|---|---|
| 超40k software axis scaling | 3200/3200合法 apply关闭（上轮已证，本轮重核） | 物理CPI精度、sensor内算法 |
| 可选动态速度增益/速度 IIR | 原普通 gate独立曲线表控制；普通初始 flag0 fixture关闭；上述正常UI storage toggles未开启；正常 raw report未运行这条可选路径 | 用户实际运行 dev flag/config未读取；其合法用户曲线来源与实际速度和 gain 不明 |
| X-only extra correction | 普通 profile特定字段与Angle不同；上述 fixture为0，未执行非零 correction | 真实用户该字段、合法 UI 名称未知 |
| 常规 signed16 累积与整数截断/余数 | signed16 保护是实际 normal code；3200、无积压、无可选 gain 的正负极值/小运动实测**虚拟普通软件**精确直通；无零样本插值 | 真实连续积压/溢出作用见以前报告；无物理输入延迟证据 |
| Motion Sync/Ripple/Angle snap/Angle | 合法普通字段存在；同 decoded raw 的 downstream 普通 MCU样本在启用这些条件的 fixture不变 | 传感器内部读出、曝光/缓冲/平滑和物理位移效果未测 |
| Hyper/Tracking等其他模式 | 已知合法普通配置可存储 | 不同 active 模式和真实 raw sensor算法没有当前证明；完整Hyper模拟止于未知 mode service boundary |
| 按键Rapid、延时 / debounce | 普通Rapid两旗标与真实普通按键状态机连接；三已知普通 delay getter和内部整数参数转换可复核 | 真实delay参数配置/单位、物理 switch状态及IRQ+worker尾部时间未知 |
| 普通队列等待 | W134独立八motion记录、原满槽purge，普通USB report ring与已证旧 owner/merge缺陷；本组只测空/单份健康路径 | W149/154以前证据不能外推真实频率；需要同版同epoch队深/物理服务。这里不重复旧模型 |

因此可说：**在 3200 DPI、当前已证 ordinary mode4、独立曲线和额外X修正未启用、无积压的条件下，已复核 MCU 普通 motion→普通报告链没有额外位移平滑/插值，普通超限比例也关闭。**不能说当前真实设备传感器内部为“0 smoothing”或延迟已最低。此结论和物理 SensorLock 无关。最实际的下一证据：合法配置读取证明当前 curve flag/X correction 是否非零、普通真实输入时间轴确认 report queue 等候，以及厂家公开 sensor/实际测量确定 Motion Sync/Ripple 的物理作用。没有这些接口时不改固件，不拿软件曲线数学替换传感器算法。

## 5. 复现及新增函数条目

`verify_motion_quality.py`：使用9项固定此前证据SHA及原厂/W134镜像 pin；8个已知普通函数局部跨度（7新增、1历史边界升级）原厂和 W134 相同；两镜像各3个纯 gain curve 序列×7点、6次纯 speed estimator、4次 gain transform、9项合法普通配置 storage、4个Rapid flag组合、2组×7 decoded raw普通软件链。全部相同，重复JSON一致。`evidence.json`保存结构化证据。`FUNCTION-QUALITY-INDEX.md`记录独立普通新增/升级入口和范围。未访问设备、真实时钟、传感器内部、未知资源、真实SPI/USB；不生成 release/固件，无刷机。
