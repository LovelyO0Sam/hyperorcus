# 原厂普通鼠标功能详情：DPI 设置来源、轴缩放、临时 DPI、普通按键状态机

本目录是 `STOCK-FUNCTION-MAP-MOUSE` 的增量扩展，不改旧地图/原厂/W134/其他工作文件，不生成新固件，不访问设备或物理 MMIO，不分析保护、签名、认证、配对、加密、权限及未知敏感功能。仅原厂明文中已定位的正常用户 DPI、profile、普通按钮及调度代码。使用 W135 已验证的普通合法设置虚拟入口、已知原厂 mode4 结构；实际 sensor callback、普通保存调度/平台边界均为 fixture。

## 1. 新突破：`axis_scale` 是超出原厂普通 sensor CPI 请求上限的**软件补偿**

上一地图仅证实 `axis_scale` 的有符号比例+carry；本轮沿同一组已知普通变量的第二处原厂 literal reference，找到它的配置函数 `axis_coefficient_configure` (`e0730bc`)。同一处原厂普通 DPI apply 调用路径是 `effective_DPI_resolver` → `ordinary_DPI_preparation` → `axis_coefficient_configure` → 已知 mode4 普通 CPI callback。7组已知普通变量 literal 关系完全吻合；23个旧地图调用边之外，新核对26个 scoped direct branch anchor，不追踪未知控制接口。

原厂、W134 两份明文中的这条 ordinary path 检查跨度相同。`mode4` 原 descriptor 能给出40000的普通上限，coef writer 选择与当前 mode4 tag一致的40000。源码另有 mode2 条件30000，但当前工作只复现 mode4，**不说本鼠标当前支持合法 mode2，也不执行它**。

在已知普通 mode4、未启用其他未知前置处理的条件下，原厂等价行为（高层，非可刷源码）：

```text
resolve_effective_DPI(profile):
    if existing normal temporary DPI override is active:
        pair = saved_temporary_pair
    else:
        pair = current cached ordinary profile pair
        # original another cached-pair selector is visible, exact feature name unknown
    if pair is (0,0): return (1600,1600)
    return pair

ordinary_apply_DPI():
    desired = resolve_effective_DPI(active profile)
    # original preparatory branch can select conditional scaling based on a
    # normal profile flag/capability; its UI meaning is not known. Tested flag off.
    if normal configured mode descriptor and CPI callback exist:
        callback_pair = configure_axis_ratios(desired)
        invoke original normal CPI callback(callback_pair)
        # caller does not consume callback R0 as a confirmation of physical apply

configure_axis_ratios(desired):
    cap = ordinary mode4 40000  # current proven mode; mode2 branch static only
    enable = (desired.x > cap or desired.y > cap)
    for each axis independently:
        callback_value = min(desired, cap)
        if desired > cap:
            divisor = gcd(desired, cap)
            numerator = desired / divisor
            denominator = cap / divisor
        else:
            numerator = denominator = 1
        residual = 0
    return callback_values
```

软件 `axis_scale` 上轮已证输出 `(value*numerator+carry)/denominator` 有符号向零截断，范围内 carry余数，超过 signed16 饱和清 carry。本轮终于能将这段算术与普通 DPI 配置本身建立因果关系。**低于/等于40k的用户合法不同 X/Y 不需要这个超限软件比例**：它传原值到下层 CPI callback，仍不能由此证明传感器实际 CPI 准确或没有自己的缩放/平滑。超过40k的用户请求至少在此 ordinary path 明确需要 host report 前的软件比例，不是传感器纯原生同数值输出的证据。

## 2. 原生合法 profile 输入回放：请求、有效 cache、下层 callback、ratio 是四个不同层次

用 W135 已有合法 UI 规则（普通 Separate X/Y、DPI表和当前 stage、profile 选择，范围50–50000）设置虚拟 RAM，使用真实原厂普通 control/descriptor/axis 代码，普通 CPI callback 只记录参数，不接触传感器。每镜像14个关键观察节点，原厂和 W134 完全一致：

| 合法操作/观察 | 有效软件 pair | ordinary CPI callback arguments | 软件 ratio X / Y，carry |
|---|---|---|---|
| 普通 Separate X/Y toggle（有效初始空fixture pair） | 1600/1600 | 未发出新调用 | off，1/1、1/1 |
| active table 初始 stage | 3200/1600 | 3200/1600 | off，1/1、1/1 |
| active stage 两轴超限 | 45000/50000 | 40000/40000 | on，9/8、5/4，0/0 |
| 产生 `(1,-1)` 后再次显式选择**同一** stage | 45000/50000 | 40000/40000 | 保持比例，carry由(1,-1)清0/0 |
| stage X等上限/Y超限 | 40000/41000 | 40000/40000 | on，1/1、41/40 |
| 非当前 profile2 写合法 table/stage | 当前仍40000/41000 | 无 | 保留当前比例且 carry(0,-1)不变 |
| 选择 profile2，deferred apply尚未发生 | 新选 index，原测试中 cache空的1600/1600 | 无 | **旧配置 ratio 与 carry 仍有效** |
| 原 native profile apply prefix 正常更新 cache 后 | 2000/45000 | 2000/40000 | on，1/1、9/8，0/0 |
| 普通 temporary override helper 调用 | 45000/20000 | 40000/20000 | on，9/8、1/1，0/0 |
| 已有 carry(1,0) 后 mode4 rebind prefix（opaque callback stub） | 45000/20000 | 无 | 原比例、carry(1,0)保留 |
| 普通 mode4 initial apply（已有 override未清） | 45000/20000 | 40000/20000 | 原比例但 carry重置 |
| 普通 temporary override clear helper | 恢复2000/45000 | 2000/40000 | 1/1、9/8，carry 0/0 |
| profile1 返回并完成原 profile apply prefix | 保持原选 stage 40000/41000 | 40000/40000 | 1/1、41/40，carry 0/0 |
| 下层回调 R0=0 的普通软件 fixture | 45000/50000 | 40000/40000 | 9/8、5/4，原 caller 同样更新软件状态 |

最后一行仅说明**caller 未把 R0 用作物理 applied 成功确认**，不是将0强定为设备失败。原厂配置 `axis_coefficient_configure` 本体没有包围全部系数写入的显式 interrupt-mask 语句；原 native apply、调度优先级及实际采集交错仍应分开确认。测试证明 active table/stage 的正常普通路径实际执行了该软件更新和下层 callback 参数生成；inactive profile 不立即清当前 carry。Profile index 在 deferred apply 之前更新，而 cached effective value 仍可能旧（1600 仅本次空fixture，不代表用户实际 profile2）。没有证明实际采样与新旧物理配置的 generation 原子性；不能因此断言一定发生被错误缩放或持久 bug。

对于用户日常 3200 DPI 这条 ordinary axis over-cap scaling 路径名义关闭，无需为了避免它将 DPI 减到低于3200。不能用该事实证明其他 motion transform/传感器内部 smoothing 或输入延迟。上轮新算术还原的 carry 对高 DPI 特别重要，未来纯 CPU 优化不能随意清/省略已生效 carry。

### 恢复/临时 DPI 明确边界

`temporary_DPI_override_set/clear` (`e068c98`,`e068cb8`) 确实来自已知普通 wheel/button worker 分支：正常 press 分支取映射中的两轴值调用 set，另一 release 分支调用 clear；对这两个已知 helper 做直接纯虚拟回放，没有伪造或注入物理按键，没有假定具体原厂UI名称（可能是临时 DPI/shift，真正名称未确认）。覆盖了临时值不经 profile stage 选择、release 恢复当前有效 profile，重新 coefficient apply 清 carry。原 `mode4_reapply` 本体只经已知 opaque mode callback，测试 stub 中本体并不重算 DPI；`mode4_init` 的明确普通调用重算且仍尊重已存在 override。真实 stop/wake callback 内部会不会重算、临时 override held 时物理 release 是否丢失/何时恢复，仍不声称。

## 3. 普通机械按钮处理逐层扩展（静态源码事实，不是实际去抖计时）

上一份地图从 `button_wheel_map` 开始，本轮只沿**已证的五个普通 direct 调用**往上追一层，定位两个新的普通状态机入口 `0x23001e20`、`0x23001fe0` 和一个普通 continuation scheduler 边界 `0x23001c60`。原始及 W134 检查跨度一致。原普通代码从 indexed button id/edge-state 计算每按钮12字节状态记录，使用 native record 状态、活动 profile 条件及 continuation result；两个 verified callsite传 ordinary press 常量、两个 release 常量、一个保存的动态状态；调用原普通 `button_wheel_map` 后更新 logical/state/pending 标记并走原 continuation scheduling。

```text
ordinary_button_event(identifier, existing_edge_state):
    record = existing per-button state record
    if native transition/deferral state is eligible:
        check original ordinary active-profile conditions
        dispatch normal mapped press or release when valid
        update corresponding ordinary state and pending continuation flag
        schedule original ordinary continuation boundary
    else:
        original state-result path / rearm boundary

ordinary_button_continuation(identifier, state):
    use existing ordinary state record and continuation flag
    clear/update native pending indication according to original conditions
    if state/path qualifies:
        dispatch original mapped event (press/release or retained dynamic value)
        update native record and schedule next ordinary continuation
```

另静态核验已有普通 wrapper 对这些入口的调用与8组配对 callback code references，仅作为索引。普通输入 wrapper 根据 descriptor/事件状态调用 edge state，再根据返回分支进入原 rearm；这说明有状态化的机械按钮 edge/延时 continuation，而不是简单“每次直接发报告”。**还未证明**每一个物理 GPIO/左右键对应关系、各 profile条件具体含义、真实 debounce 时间单位/设备实测、全部 timer wake 和中断生命周期。不要从这段推导可以关闭检测或直接修改资源。普通轮编码器沿用 W145 已证默认正常转换路径与 W159 共享 cadence；不重复其旧四个方向模拟，不把可变的历史 profile 分支猜成具体用户 UI 选项。

新增独立入口11个（DPI相关8，按钮上游3）及两个普通 wrapper 中途 anchor（不计为新函数），共13个 scoped比较跨度；原厂/W134全部相同。在既有80入口目录之外扩展这些确定普通子路径，不能据此称原固件共91个函数或完成某个百分比。

## 4. 可核验文件/范围

- `verify_detail.py`：固定旧地图、W135/W145/W146等8项 evidence/source SHA、原厂和 W134 源镜像 SHA。核对13入口/anchor比较跨度、26 ordinary direct branch anchor、7个系数引用对、8个普通 callback pointer 对。两个镜像各14个关键普通虚拟配置状态与 sensor callback 记录相同，纯普通数值 carry验证；未重复大规模回放。
- `evidence.json`：结构化新入口、输入输出、证据/未知、每项比较摘要、所有案例；`FUNCTION-DETAIL-INDEX.md`：可读目录；`verify.log`：两次相同输出结果。
- 后续普通未知：实际轴 coefficient 前置可选准备 flag/另一缓存 pair 的**合法用户设置语义**，实际 profile/config applied generation；普通 button 状态机上游的合法 input event 和 debounce 时间语义；物理普通 resume/late completion/真实时基。若普通入口无法确认则继续保留 unknown，不探索保护和敏感接口、不猜写硬件。

复现：`python -B verify_detail.py`（单进程、纯虚拟普通路径）。无固件/设备输出。所有虚拟 ordinary callback 参数不是 physical sensor CPI、真实按键延迟或完整 SensorLock。
