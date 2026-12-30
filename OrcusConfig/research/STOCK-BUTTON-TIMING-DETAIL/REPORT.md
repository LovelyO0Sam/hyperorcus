# STOCK-BUTTON-TIMING-DETAIL：原厂普通机械按键与 Rapid 时序

## 结论与证据等级

本次在原厂 0.0.1.9 CPURAD 与历史 W134 的**正常机械按键**代码中确认了四种延时、两个 Rapid 按钮槽的实际条件和普通 deferred-work 的时间单位。只走已确认 ordinary input 和 W135 合法用户设置的虚拟 CPU；实际按键、外设、GPIO、设备通信、刷机、固件生成及安全资源均未接触。下文的 button slot 2/3/4 是**合成 descriptor fixture 的编号**，不是实际机械键针脚，也不能据此说 slot1/2 必定是左/右键。当前设备 Rapid 实际设置、各 delay 当前值及实际延迟未知。

- Rapid 1/2 分别对应两个原厂被比较的普通按钮 descriptor。活动 profile 中相应标志精确为 1 时，该按钮在普通新边沿上**同时跳过按下及释放的前确认等待**。不是两个 slot 分别代表按下和释放。未匹配的普通按钮不因二者开启而变快。
- Rapid **不会删除按下或释放确认后各自的 pending/rearm 窗口**。已映射一次普通按键后，原状态锁仍置位，pending 时进入状态机的后续边沿不再映射，直到原 continuation clears pending。它不是可宣称的 0 防抖、0 延迟或物理 Rapid Trigger。
- 对这条普通状态路径，profile 有四个独立时间参数。它们共享对六个 normal work descriptor 的 timeout 转换：零走正常立即 submit work 的分支；正值使用整数 `ceil(value * 31250 / 1000)`，传给原厂 RTOS 普通 timeout 工作调度。该数是内部 **timeout tick**，而不是 CPU cycles、SPI 时间或实测按键微秒。两个更早的特殊 descriptor 分支直接转发到既有 callback，此处无法证明相同的时间换算，未执行。
- 原合法 profile 选择先切 index，再 deferred apply；Rapid 判断直接读活动 profile 的标志，而四种 delay 经独立 cache。已在 native fixture 中证明一个普通软件可达中间状态：新的 Rapid flags 已生效判断，而 post-accept delay 仍来自旧 cache。是否正好有机械边沿通过、真实设备如何串行化以及时长未知，不能声称真实丢键或给此频率。

## 1. 参数来源、时间与四个独立阶段

原 `ordinary_delay_cache_copy e06c108` 从活动普通 profile 的六个字节拷贝成缓存索引 1..6。前四个有明确普通边沿调用关系：

| 参数 | 普通 native getter | 作用 | Rapid 匹配槽启用的影响 |
|---|---|---|---|
| profile+7 / cached+1 | e06c138 | press 前确认 | 普通新按下边沿可直接映射，跳过此等待 |
| profile+8 / cached+2 | e06c150 | release 前确认 | 普通新释放边沿可直接映射，跳过此等待 |
| profile+9 / cached+3 | e06c15c | press 映射后 pending/rearm | 原期限保留 |
| profile+10 / cached+4 | e06c168 | release 映射后 pending/rearm | 原期限保留 |

其余两字节不由已证明的这条 ordinary 主状态路径使用；含义留 unknown。已有 W135 factory panel 只暴露普通 Rapid 两项的受支持读回及写入；没有在本次证明四个 delay 的合法用户写入协议，因此**不建议绕过面板写这些值**。旧面板 generic Debounce transfer 也不等于已证合法配置接口。为分辨不同 getter 用途，native fixture 仅放入普通 profile 合成数据，不是原厂默认值。

同一普通 `button_continuation_schedule` 对六个明确的 normal descriptor 工作项分别执行相同整数转换。例：

| 输入 byte（合成） | 提交 timeout tick |
|---:|---:|
| 0 | 0 |
| 1 | 32 |
| 2 | 63 |
| 5 | 157 |
| 7 | 219 |
| 10 | 313 |
| 255 | 7969 |

`ordinary_work_timeout_submit e07db68` 的正常软件分支对 zero timeout 调用原 work submission 路径；非零调用原 timeout insert `e07e670`。正值插入前缀还有 `ticks + 1 + elapsed` 的整数处理，属于既有 RTOS 调度，不应将整数直接当微秒。若内部实际 tick rate 恰为换算中 31250 Hz，则 1 tick 的数学值为 32 µs、157 tick 的名义值为 5.024 ms；但真实 tickless elapsed、额外 tick 处理、ready/dispatch 延迟与物理 IRQ/机械输入均未测量。不能据此给出真实按键总延迟。两个直接 callback descriptor 未证明使用此换算。六个定时路线 × 6 个合成值的 36 个 native 参数观察均一致。

## 2. 可读普通逻辑还原（仅正常机械输入）

每个普通 button identifier 对应已有的 12B record。record[0] 是边沿相关 latch，不总是当前物理电平；record[1] 是已经映射的 accepted press state；record[10] 是映射后的 pending/rearm 标志。沿正常状态入口证实 raw event argument 0 是候选 press，1 是候选 release，**不是实机 pin 电平或接线证明**。原 native ordinary map 的 state=1 表示 press，0 表示 release。

```text
normal_new_edge(id, observed):
    r = existing record for id
    if r.post_accept_pending:
        return existing pending status (no new mapping)

    if normal new press while accepted released:
        remember candidate press
        if pre_press_delay == 0 or matching_active_Rapid_slot_enabled:
            map original press exactly once
            accepted = pressed; post_accept_pending = true
            schedule original post_press_delay
        else:
            schedule original pre_press_delay
            # no mapping until continuation confirms

    if normal new release while accepted pressed:
        remember candidate release
        if pre_release_delay == 0 or matching_active_Rapid_slot_enabled:
            map original release exactly once
            accepted = released; post_accept_pending = true
            schedule original post_release_delay
        else:
            schedule original pre_release_delay
            # no mapping until continuation confirms

ordinary_continuation(id, caller_observed):
    if post_accept_pending:
        clear pending; return original rearm state
        # no fresh mapping in this expiry branch
    else:
        apply the original valid-state/candidate checks
        if matching normal confirmation:
            map retained press/release once; update accepted/pending
            schedule original post-accept delay
        elif observation disagrees with candidate or already accepted state:
            return native result/status without inventing a new event
```

以上为普通新有效边沿与同态/反弹边界的高层简化；原入口保留更多返回码（0..6）和 rearm 调用，不意图替换完整 ISR。尤其 pending 时的续处理不会宣称实际 release 被永久丢失，因为外层正常 callback 的物理重读/rearm 行为和执行顺序都未实机验证。

## 3. Native 轻量离线验证

对两幅 pin 住的原始镜像分开执行，再断言完整输出相同。profile delay 的合成值为前按 5、前放 7、后按 2、后放 3（也测试 independently 全0），非物理默认。slot 2/3 分别由两种虚拟 descriptor 匹配；slot4 是正常不匹配参照。ordinary W135 合法设置/读回在实际虚拟 CPU 完成；只 stub 普通 mapped-dispatch/RTOS work submit 边界，保留 profile 读回、cache copy、getter、状态机、转换及实际控制分支。

| 正常独立组 | 在首次 raw press/release callback 映射 | 前确认 delay | 后确认 delay |
|---|---|---|---|
| 两个 Rapid 均关，非零前等待 | 否；随后匹配 continuation 才映射 | 157 / 219 tick | 63 / 94 tick |
| 仅 Rapid1，匹配槽1 | 是/是 | 跳过 | 保持 63 / 94 tick |
| 仅 Rapid2，匹配槽2 | 是/是 | 跳过 | 保持 63 / 94 tick |
| 两项开，普通不匹配的按钮 | 否 | 仍 157 / 219 tick | 63 / 94 tick |
| 前延时合成0，Rapid关 | 是/是 | zero 上游 gate 直接映射 | 原后延时不变 |
| 后延时合成0 | 依旧有一次 pending 标志及后续原 continuation | 由前 gate 决定 | zero work submit，不等于同步USB report |

每幅镜像：48 组完整 press/release 名义序列（320 个 native 边沿/continuation）、36 个正常 timeout 参数、12 个合成反弹步骤、3 个配置世代观察全部一致。反弹序列分别先取消一个候选 press、再取消一个候选 release、重试有效边沿，实际 ordinary mapped output 恰为 press1/release0 各一次。这里的 callback 是虚拟序列，绝非物理反弹波形。

此外，native 的合法 profile 2 选择后 index 已切换，但 delay cache 仍为 profile1；同一匹配槽（每节点重设一致的普通初始状态）三组观察：

| 观察 | 映射 press | 提交普通 timeout tick（合成） |
|---|---|---:|
| profile1：Rapid关、前 press5、后 press2 | 否 | 157 |
| 合法选择 profile2：Rapid1开、cache尚未换 | 是 | 63（旧后 press2） |
| 执行原普通 cache apply 后 | 是 | 125（新后 press4） |

这是真实原厂普通状态结构，不是臆造新的 profile 命令。未实测实际线程/IRQ 恰好落在 deferred 窗内，亦未确认整条 profile apply/rearm 的原子性。不能称为线上确证 bug。后续若需要评估时序一致性，应保留 normal delay+Rapid 同一应用世代，优先以真实只读正常事件路径证明窗口和所有权，**本次没有做任何 firmware patch**。

## 4. 目录扩展与尚未验证

`FUNCTION-BUTTON-TIMING-INDEX.md` 将 12 个普通地址加入本次证据索引；其中 7 个先前已知入口升级状态用途与 native 证据，5 个此前未单列的普通入口（第一个 delay getter、原 work timeout submit、其 timeout insert 前缀及两个普通 atomics）补充索引。我没有声称这就是全部原厂固件/全部 RTOS。所有 12 段 stock/W134 比较相同，范围是记录的子段而非函数完整证明。

未证：真实左右键槽映射、当前设备四个 delay 值/默认、合法 delay 编辑接口、物理电平及机械抖动波形、RTOS 计时基准实测及真实 click→HID 时延、无线链路时延。Rapid 开启可以减少正常前确认**软件等待**，但无法证明物理延迟已达到 XBAB，也不影响或证明 SensorLock。未生成固件、未刷机，未操作任何设备。

复现：`python -B verify_button_timing.py`。项目旧文件、研究与已安装状态保持不变。
