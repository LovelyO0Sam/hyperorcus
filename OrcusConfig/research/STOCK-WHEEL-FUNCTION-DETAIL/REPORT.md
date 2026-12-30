# STOCK-WHEEL-FUNCTION-DETAIL：普通机械编码器识别、方向门与有符号增量

## 本轮新增的重要结论

原厂 0.0.1.9 与历史 W134 的普通编码器扫描函数、普通映射入口及 worker 增量路径，在本轮选定7段均字节相同。真实原普通指令可证明：

1. 原普通编码器不是每次输入边沿都加1：保存三个相邻**变化**的逻辑相位，以6-bit 三状态历史确认方向。完整合法四相循环在内部 selector=0 的普通路径产生两个 mapped event。实际编码器机械每格对应半周期还是整周期未知；不能声称每个物理刻度产生两格。
2. 另外三个已存在的内部模式分支有方向选择性的时效门：selector1 两方向、2 只有映射A方向、3 只有映射B方向。首次受门事件只 arm，后续满足门限才发送。非零 selector 的扫描即使相位静止也可按原年龄值清门；未证年龄标量的实际增量来源或物理时间单位，也未证这些内部模式是用户面板支持的选项或当前实际配置。
3. 原普通 wheel worker 消费合法映射 A/B 的普通队列项后确实分别累加正1/负1。其 pending 累加器是8-bit，增减并截断，无饱和/分母或额外小数 residual；边界 127+1 会成为 signed -128，-128-1 会成为 +127。已用实际普通 worker 的合成临界初值确认，而未证明实际机械滚动与普通报告消费发生足够积压使之可达。不要将它说成线上已测 bug，亦不要贸然调整表示和 owner。
4. 真实普通 scan→映射→RTOS message→wheel worker→合法 mode4 原运动 worker（有效零XY采样）→已知正常有线 source / 无线 type8 软件提交边界：正反两个完整合成周期分别发表 ±2 一次，下一份零XY不重复。没有轮变化则零XY没有普通报告。**有有效零位移采样时，普通滚轮无需移动鼠标。** 这并不证明传感器真正停帧/无回调时的情况，更不等于物理 USB/RF 完成。

只使用虚拟 native CPU 和已明确普通逻辑观察界面，在模拟器中省去原两次外部读取，输入合成相位且保留后续原位提取与普通全部状态代码；没有映射任何真实外设，也不访问真实设备。两个原始镜像各自执行并比较，未改文件或固件、未生成固件、未刷机。

## 1. 普通离散相位算法

三个逻辑变化相位组成 `H=(H<<2)|phase`，保存字节、以 `H&0x3F` 判别以下四种正常三元组：

| 条件（逻辑三相位） | 历史低6-bit | 原普通 mapping |
|---|---:|---|
| 0→1→3 | 7 | A |
| 3→2→0 | 56 | A |
| 0→2→3 | 11 | B |
| 3→1→0 | 52 | B |

映射方向 A/B 由现有 ordinary mapping 表实际动作决定。在本次和 W145 相同的合成普通映射 fixture 中 A 对应 +1、B 对应 −1；真实物理滚轮朝向、反转设置和每机械刻度相位关系均没有实测。

正常 selector0 的高层伪代码：

```text
current = logical_encoder_observation()
if current == last_changed_phase:
    return                         # 静止/重复扫描不追加历史
last_changed_phase = current
history = ((history << 2) | current) & 255
direction = match_triple(history & 63)
if direction is a recognized A or B:
    dispatch_existing_ordinary_mapping(direction)
```

没有额外延迟确认、时间阈值、样本平均、除法或小数回报率补偿出现在这条 selector0 内。历史是变化相位窗口，不是累计物理 detent 的分母/残余。然而这不是完整模拟任意机械反弹：若反转走出完整相反三元组，原逻辑真的会发表反向事件；若扫描漏掉中间状态，无法重构未知相位。

| selector0 合成自然观察 | 实际映射结果 |
|---|---|
| 0,0,0…/3,3,3… | 无 |
| 0,1,3,2,0 | +1,+1 |
| 0,2,3,1,0 | −1,−1 |
| 0,1,0,1,1,3,2,2,0 | +1,+1（重复/短返回未增添额外事件） |
| 0,2,0,2,2,3,1,1,0 | −1,−1 |
| 0,1,0 | 无（未形成有效确认三元组） |
| 0,1,3,1,0 | +1,−1（有效半程反转） |
| 0,3,0 | 无（两位跳过不能补造中间相位） |
| 0,3,2,0 | +1（仅后续有效三元组） |
| 0,1,1,1… | 无 |

本轮另以从3开始的完整正反周期及转向交错验证，14个自然序列/79个观察节点的原 native 每步状态与独立可读 reference 完全一致。

## 2. 三个已存在的内部可选分支

扫描函数直接读取活动 profile 普通内部 selector byte 与16-bit threshold。只为解析已知普通分支将这些值置于虚拟普通 profile fixture；**未证明合法用户写入方式/当前实际值，未发送任何配置指令**。合法 W135 面板暴露普通已验证设置（包括按键 Rapid），本次没有找到它支持这些额外滚轮内部字节的操作，因此不能将它当作用户可直接真正切换的选项。

| 内部 selector | 需要时效门的方向 | 未受门方向 |
|---:|---|---|
| 0 | 无 | A、B |
| 1 | A、B | 无 |
| 2 | A | B |
| 3 | B | A |

高层结构：

```text
current = existing logical observation
if selector != 0 and gate_armed and age >= threshold:
    gate_armed = false
    age = 0
if current == last_changed_phase:
    return
append current to ordinary phase history

# Nonzero selector only considers the two endpoint phases.
if current not in (0, 3):
    return
direction = match_triple(history)
if recognized and direction_is_gated:
    if not gate_armed:
        gate_armed = true
        age = 0
        return                     # first candidate arms only; no mapping
    age = 0                        # subsequent gated mapping refreshes age
if recognized:
    dispatch_existing_ordinary_mapping(direction)
history = current                  # endpoint continuation state
```

每次实际 native 分支用两个完整合成周期、初始门未 arm 且没有外部年龄增长的 fixture 观察：受门方向4个候选只发表3次，未受门方向4次全发表。模式2/3 的未受门反方向直接映射时，仍未过期的原门及年龄值不刷新。静止时的门检查位于变化检测之前。合成 threshold4、旧门已 arm，静止样本的既有 age=3 时不 clear；age=4/5 则 clear/reset。后一个合适候选需重新 arm，不可声称真实防抖时长是多少。

年龄标量是扫描读取及归零的原普通状态；本次只沿已明确定义的普通 scan/worker/timer/profile 代码核对，没有定位其可靠真实增量来源或具体单位。非零分支的阈值是整数比较而非可直接当微秒或毫秒。W159 已证明普通扫描节奏受已存在 motion/maintenance timer 共享控制（8K 125 配置的内部115等）；本轮没有重复模拟它，也不能把该 timer 的名义周期直接当年龄标量单位。

## 3. 合法 profile index 切换与静止

实际 W135 已知合法 profile select 更新活动 index。选择前后，轮轴 last/current/history/gate/age 五个普通状态在 native fixture 完全相同；用已知普通模式分支的合成内部值分辨：
- profile1/selector0 已有半程相位历史时，合法选择 profile2/selector1。下一 endpoint 继续使用旧普通历史，满足新分支后 arm 而非立即映射。
- 再选择回 selector0，原已 arm gate 在静止且 age=4 的合成扫描中不被该分支处理；随后选择回 selector1，正常门检查才按阈值清除。
- 这是 **legal profile index 切换即刻的普通软件状态**，不证明完整 deferred physical apply、mode/transport 切换或真实 shutdown/resume 会如何重置普通轮轴历史。没有实机物理 encoder mode 或用户支持的 mode setter 测试。

## 4. 真实普通软件映射/累加与有效零位移采样

不同于只 stub mapping 输出，本轮额外保留原普通映射、真实 native 消息队列 put/get 和 wheel worker。两个 transport fixture 逐个完成扫描序列（5种每方向场景的代表共10组），每个映射消息按真实原普通队列数字消费一次；最终 signed pending 与映射和完全相同。此层只有正常动作 ±1、无XY处理。数值 worker 的两个关键原指令分支对8-bit pending 分别 add/sub1、store byte，随后设置原普通 wheel flag。没有饱和 clamp 或小数残余。

| 合成 pending 初值 | 正常 worker 新事件 | 实际 signed pending |
|---:|---:|---:|
| 126 | +1 | 127 |
| 127 | +1 | −128 |
| −127 | −1 | −128 |
| −128 | −1 | +127 |
| 127 | −1 | 126 |
| −128 | +1 | −127 |

两 transport fixture 各8个临界值及零值实际 native case，原厂/W134 一致。这个不是 W149 USB 满环合并丢滚轮：发生在上游普通 pending 8-bit 表示，仍需现实 spinner、消费失败/停帧实测才能确认正常可达的极值。没有修复候选；盲改累加器宽度或饱和会改变已知 ABI/普通消费及所有权合同。可先以现有可靠普通事件测试查证从真实轮轴输入到报告成功的积压保真。

另有一组真正连到前述合法 mode4 普通有效零位移采样路径的6个 native case（两 transport × 正向完整周期、反向完整周期、静止相位）：
- XY=0 的有效原运动 callback 读到实际由普通 wheel worker 产生的 signed pending +2/−2，有线普通 source 到已存在软件提交/完成边界，RF 则到既有普通 type8 dispatch 边界。不是独立注入 wheel 字节。
- 正反各输出1份，后续另一份有效零XY无重复。静止逻辑相位+有效零XY均无报告。
- 无线普通报告 signed wheel 字节为 +2/−2，原 payload 其余字段全部保留作为证据；不推测未命名部分或无线协议。真实 RF/USB 物理结果仍为 fixture。

关键限定：**“有效零位移运动采样”不等于“没有任何传感器回调”**。真正 sensor停帧后是否存在独立可靠的滚轮发送机会，尚需其他已知普通路径证据；本轮不重启 W145–160 那些已经分析的调度 owner / SOF 重试模型，也不建议偷偷加独立无主发送。

## 5. 文件及可复现范围

`python -B verify_wheel_detail.py`；两次完整确定性比较均一致。每幅镜像 14自然/79观察节点、11门限/82观察节点、1个合法profile index保留普通状态的4节点、10实际scan/map/worker、16 worker signed临界、6有效零XY native报告。7个 scoped source 段（一个完整普通扫描函数、一个数据表和多个既有 normal branch/entry 比较范围），这是已知普通算法的实质扩展而非虚构独立函数数量。

未证实际机械每格对应的四相状态、物理信号采样/反弹波形、普通选择器用户合法设置入口及当前值、年龄更新来源及单位、真实 mode apply/恢复时所有轮轴状态、真实USB/RF接收、极值正常可达或真实延迟。没有进出设备、生成固件或刷机。原上游保护及安全边界未触及。
