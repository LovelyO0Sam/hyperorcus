# STOCK-IDLE-LIFECYCLE-DETAIL：普通 idle 活动、用户休眠值及 resume 软件入口

## 新的普通功能结论

在原厂 0.0.1.9 CPURAD 与历史 W134 中，找到并验证了合法休眠预设的实际存储/读回、活动配置选择与普通 shutdown work 调度、休眠刷新请求和 resume thread 的软件状态。所有测试在已知普通虚拟CPU执行，所有选定18段相同。没有设备、实际外设访问、时钟/权限操作、固件生成、刷入或未知硬件门禁绕过。

1. W135 合法休眠预设是 60/300/600/900/1200/1500 秒（1/5/10/15/20/25分钟）。原普通 handler 将指定 profile 的值存入独立 uint16；它和普通回报率 code 是不同字段。选择器为1的 ordinary fixture，合法写入会调用普通 sleep-refresh 请求，采用**当前活动 profile**的值；即使刚写的是非活动 profile。选择器0的 fixture 仅存储/请求保存，不触发该刷新请求。
2. 普通 sleep 正值不是直接改硬件时钟或 sensor 寄存器，而是转换成 ordinary RTOS timeout tick 并使用**同一个原 shutdown work**。原注册回调为 e06d538 的正常 shutdown。实际 native 初始化、重设及普通 cancellation marker 证明同一 owner；真实 timeout 到期执行、物理 tick 时长和完整 power transition 未实机测量。
3. 在原合法 mode4 普通软件分支，**有效零XY且无轮轴的 decoded callback 不会请求该休眠刷新**；无线正常非零XY时，即使普通 RF submit fixture 拒绝也请求刷新；只有 wheel 的普通 callback 在无线 accepted 情况请求、明确拒绝时单独不请求。有线 fixture 的这组普通输入不经过该无线刷新请求。这不代表实际静止时传感器停止生产者，也不代表无线刷新实际完成。
4. 找到用户唤醒相关的原普通 resume TCB suspend/resume 软件请求：native 同一 TCB 状态标志由初始 0x80→self-suspend 0x10→resume request 清0；重复已解除挂起的请求不再触发 scheduler select。原正常 shutdown 后段有调用该 resume request 的明确分支。实际物理运动/按键 wake event 的来源、外部服务及真实线程切换仍未证明。

## 1. 用户可见休眠与回报率：独立配置与应用代际

已验证的 W135 合法 sleep setter/readback（普通 group0 既有接口）实际将指定 profile+0x10 处的16-bit值写入并发起既有普通保存请求；sleep值以秒表示的依据是现有合法面板选项与原 timeout 换算关系。原 rate setter/readback 的 code 位于 profile+0x55，两者独立。

| 项目 | 已知合法选项 | native普通存储 |
|---|---|---|
| Sleep | 60、300、600、900、1200、1500 秒 | 指定 profile 的独立 uint16 |
| Rate | 500、1000、2000、4000、8000 Hz（W135合法选项，对应 code 2/1/32/64/128） | 指定 profile 的独立 byte |

本轮只通过已有明确合法入口在虚拟普通状态验证，未操作真实设备。16组合法 sleep 写入/读回各自完全一致；每次只有对应半字字段变化，已知普通 divider/count fixture保持，sleep不改rate byte，rate不改sleep halfword。实际 rate apply及硬件时间已有 W159 专门研究（例如 8K用户配置对应内部125请求、原普通115采样节奏），不重复或修改。

原普通 transport selector getter 是既有软件字节读取。0/1基于早期 wired/wireless fixture 的常规解释，不将其当作当前实机物理连接确认。Sleep setter在selector1下，保存后读取当前活动 profile 的 sleep值，再调用普通 refresh request：

| 合法配置操作（native virtual） | 所请求普通 refresh 当前值 |
|---|---|
| profile1活动，selector0写 profile1=60 | 无 refresh请求 |
| profile1活动，selector1写 profile2 各个合法值 | 都读活动 profile1=60 |
| profile1活动，selector1写 profile1=600 | 600 |
| 合法选择 profile2（此前1500），写旧 profile1=900，selector1 | 1500（当前 profile2） |

合法 profile index选择本身在本次已知 deferred apply fixture 未调用 refresh；完整物理应用阶段未执行，不能说实际 timer 何时重新安排一定与 native index同步。

重要的 rate读回细节：已知合法 code128 在selector1存储并读回；将 selector fixture 改为0，合法请求code1时，native写响应回显请求但实际 readback仍是原128，原存储不变；切回selector1写code1才更新。W135现有 readback防止把 echo 当成功。当前真实物理连接的 selector及适用设置未测，不称线上面板 bug，也不推荐绕开该原厂分支。

## 2. 普通休眠 work、tick 换算和重新安排

原 e06d4b4 native 普通初始化把 e06d539（Thumb callback，正常 shutdown routine e06d538）存入既有 work object。此前 W146 已证该 ordinary shutdown 分支停止 timer、清 descriptor/SPI ready；本轮不重复物理 teardown。原 e06d4c4 对正值进入 e06d1a0，将秒参数乘1000，再以原31250/1000整数计算送同一个 ordinary shutdown work；合法整秒值如下。

| 用户合法预设（秒） | 原普通 timeout tick |
|---:|---:|
| 60 | 1,875,000 |
| 300 | 9,375,000 |
| 600 | 18,750,000 |
| 900 | 28,125,000 |
| 1200 | 37,500,000 |
| 1500 | 46,875,000 |

另外现有原内部 scheduling branch 确有1、30参数，二者分别产生31250、937500 tick；它们不是面板合法 sleep 预设。零及未在 W135 合法集合中的 sentinel 分支不作为用户配置执行。本次没有访问任何未知时钟/硬件或推出实际微秒。若实际 RTOS tick恰为31250Hz，数学对应这些秒值；真实 tickless elapsed、RTOS附加tick及调度/物理 shutdown时间未测。和按键计时研究一致，不能把 tick数当 CPURAD cycles或传感器帧。

原 normal work submit 对同一已初始化 shutdown object 的真实普通 software pending marker：执行合法60秒调度、又调度300秒，本轮保留下层 timeout-list-insert 边界作为fixture（未把节点挂入真实 timer list）；native 代码实际出现同节点普通替换取消请求并再次插入，状态 0x108 保持为已计划；调用现有普通 cancellation API 后恢复0x100，callback不变。只证明 native 同一软件 owner 的重设/marker清理，无实际已挂链表取消、定时器到期或 shutdown callback投递。

普通 e06d678 请求入口：
- 已确认且执行的前缀：原普通软件 guard 读数非零时返回，不调度。另有内部 e06d6d4 helper（未证明来源）在原guard=0时将其置1并请求内部一秒调度，重复请求与refresh均被既有guard抑制。**不命名其真实触发或物理睡眠含义**。
- guard=0时，原执行到 e06d682 后续有未确认的外部硬件状态读，本次**在该指令之前停止**。不读、不模拟其值，不跳过去执行该硬件依赖路径。
- 静态的既有后段明确 ordinary status==8 时读取活动 profile+0x10 并使用普通调度，其他分支选择30参数；另有一秒分支及不在合法面板集合的 sentinel。这里只保留已知普通调度/配置事实，不宣称 status的实际含义、当前硬件条件或整个refresh调用必定接受。另一个 e06d6f8 guarded内部调度helper也仅静态标注，触发来源unknown，未执行。
- 有些断连/取消路径还包含原外部硬件操作，未执行。

## 3. 正常 active/idle 普通 callback 与刷新请求

用 W158 已知普通正常 model4 fixture，提供有效 raw 采样并执行实际普通 producer/worker/decoded motion callback。此处只记录 e06d678 已知 ordinary 请求边界；不让其进入未知硬件分支，因此没有假称真实延时work已重设。RF接受/拒绝均是之前已验证普通 boundary的合成返回，非无线实测。

| 普通有效 decoded 输入 | wired fixture ordinary refresh 请求 | wireless fixture ordinary refresh 请求 |
|---|---:|---:|
| XY=0、wheel=0 | 0 | 0（接受/拒绝 fixture 都无普通发送） |
| XY非零、wheel=0 | 0 | 1（普通 type9尝试，成功或拒绝均请求） |
| XY=0、只有wheel | 0 | accepted:1 / rejected:0（type8） |
| XY非零并有wheel | 0 | 1（尝试 type9/type8，RF返回 fixture均如此） |

每个上述12个 native 场景都有一个有效普通 decoded callback；零XY场景不刷新 idle timer request，不表示没有生产者或真正 sensor停帧。结合 STOCK-WHEEL-IDLE-DETAIL：若**完全没有** decoded callback，普通 wheel可先积压到既有pending，后续合法零XY恢复才发表；这和日常静止仍有有效零采样严格不同。

原另一个普通 flash button release 路径有调用 refresh 的明确静态 anchor，但目前没有证据证明该 alternative mapping 是当前实际主普通按钮入口；主 normal button direct/queue path还含原外部报告和条件服务，不执行或推测未验证部分。因此**不能从本轮宣称所有普通按键必然刷新 sleep，亦不能声称物理运动/按键是已确认 wake来源**。refresh（普通活动重新计划）与 resume（请求恢复线程）本身是不同事件，不能混淆。

## 4. 普通 resume 软件状态与物理唤醒边界

原 normal resume thread创建已由 W146 证明 priority10。新确认：e06d28c 普通 self-suspend wrapper 与 e06d4a8 普通 resume-request wrapper使用同一个原 resume TCB；普通 runtime worker尾部调用自挂起包装，原正常 shutdown 后段有 e06d60c 尾调用同一 resume request 的明确 anchor。原 resume worker也保留此前 native mode4 init/rebind普通入口。实际物理正常 wake事件前提仍unknown。

在原正常同一 TCB 的纯虚拟CPU软件前缀回放：
- 初始软件线程状态0x80；原 self-suspend前缀清旧位并置0x10，停在真实 scheduler list 操作之前。
- 同一 original resume request前缀清除0x10为0，停在 scheduler select之前；重复已解除挂起的普通请求不触发 scheduler select。
- 没有执行实际线程切换、真实 wake pin/ISR、外部系统睡眠或恢复以及物理传感器重新启动。无法凭该状态标志给实际 wake微秒数。

W146 已验证 ordinary explicit shutdown 停止收集/清 descriptor，后继模式 reapply fixture恢复正常生产者；本轮只连接 ordinary timeout回调/恢复入口证据，不扩大到未知物理触发。若实际鼠标静止只是不报告XY但 sensor worker仍处理有效零采样，依然是 active普通软件路径。真正停帧/休眠后的 first report拖尾需同版同连接观察实际 producer、timer/worker ready及首USB/RF/host report，不能只以普通 idle计时值推测。

## 5. 复现与文件

python -B verify_idle_lifecycle.py 两次完整确定性复现。每幅镜像18个 scoped 段（独立 ordinary entry、静态部分和 call anchor混合，不虚称18个全新完整函数）、16次合法sleep write/readback、8个普通timeout参数（6合法、2内部）、actual same-object native rearm/cancel marker、普通resume state前缀、12个 valid decoded activity observations 完全一致。8份已有来源SHA固定。范围不包括未明确普通外部硬件/安全功能，也无实际物理睡眠、唤醒、回报延迟的测量。没有修改固件、配置或任何设备，不生成新版本。
