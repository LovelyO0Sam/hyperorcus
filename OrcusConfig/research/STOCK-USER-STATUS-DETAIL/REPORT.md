# 普通 Profile/DPI/回报率辅助状态及延迟任务请求

## 结论

本次从已知 W140 合法 ordinary UI 操作进入原厂 stock/W134 普通函数。新确认：Profile、DPI 档位/表、回报率各自记录独立软件辅助状态，而成功保存回报率还请求同一个普通延迟工作对象。它们与此前 LOD/Tracking 的辅助记录不相同。**没有证明这些记录的消费者是 LED、屏幕提示或 USB 通知；没有执行消费者、任何硬件或未知资源。** 不把软件状态当作物理 LED、相位或实际回报率证据。

### 1. 普通 profile 选择和 DPI 设置不是同一路径

`e0721c4..e0721da` 既有普通选择 route 的末尾：即使重复选择已活动 profile，也重置该独立辅助记录的前6字节，标志7、9为1，selector为当前普通 profile编号。实际切换才走既有 save/deferred-profile-apply 请求，重复同档不走。虚拟原始指令回放 profile 1→1→2→2→1 结果：

| 合法选择 | 普通保存请求 | 既有 profile apply 请求 | 辅助 selector |
|---|---:|---:|---:|
| 重复1 | 0 | 0 | 1 |
| 改2 | 1 | 1 | 2 |
| 重复2 | 0 | 0 | 2 |
| 改回1 | 1 | 1 | 1 |

因此辅助状态更新并不证明处理器已经真正切换传感器或通知发生。它和后续 profile 应用有不同边界，不能用 marker 代替旧 report epoch 的清理证明。

普通 DPI table 与 stage 同样共享另一个辅助记录，但表现不同。独立初始 fixture 写两档原厂合法1600/3200，指定 profile 分别为 active 与 inactive：

| ordinary 操作 | active | inactive |
|---|---|---|
| DPI table 写入 | 合法 GET 同值，已有 DPI callback请求、save 请求、DPI marker armed | 合法 GET 同值；**该 route 没有请求 DPI callback、save 或该 marker** |
| Stage 2（3200） | 合法 GET=2；已有 CPI callback 请求、save；DPI marker armed | 合法 GET=2；没有 CPI callback；仍请求 save、DPI marker armed |
| 重复 Stage 2 | 同上，不因相同值跳过已有普通 callback/保存 | 同上 |

Stage 另置一独立普通 RAM flag，表设置不置此 flag。两者共用的 DPI marker 只更新前6字节与两个 flag；本次未找到其 +6 selector 的写入来源，不将它当成 DPI 档号或 LED 颜色。

**普通配置存储的条件性缺口**：在已确认原厂 table setter，仅当请求 profile 为当前活动 profile，才继续请求保存；inactive 分支在更新其 ordinary profile RAM 后直接返回。直接合法读回不包含任何已完成的非易失存储证明。若某个支持离线编辑闲置 profile 的将来面板只发送该 table 设置，则存在 RAM 已更新但无此 route 保存请求的风险（其他后继保存可能一并保存；物理持久化未测）。当前 W140 从实际读到的 selected profile 编辑，故本研究**没有证实该边界在当前正常 W140 UI 触发持久化故障**，也不建议修改原厂普通持久化机制或额外发送设备命令。

### 2. 回报率新增确认 3 个合法普通 helper 的行为

已知 ordinary rate handler 对五个支持档位：

| UI标称 Hz | 原厂 stored code | 既有 enum 搜索 ordinal |
|---:|---:|---:|
| 500 | 2 | 2 |
| 1000 | 1 | 3 |
| 2000 | 32 | 4 |
| 4000 | 64 | 5 |
| 8000 | 128 | 6 |

`e06ffa8` 执行已有普通枚举表搜索。针对合法请求保存 rate 时，重新映射三 profile 的缓存 ordinal，并请求 save；之后调用原有 `e06ff90(5)` 普通 wrapper。该 wrapper 非零已知路径转入 `e06ff10`，原生算出 `(5 * 31250 + 999) / 1000 = 157` 整数 tick，进入已知普通延迟工作调度接口的**请求边界**。每个已支持的 active/inactive 档位均实跑此转换和原厂 ordinary wrapper，记录同一 work/queue 参数与157 tick；下层调度服务始终 fixture，不执行 worker。rate marker 将被请求 profile 的缓存 ordinal 写入，并置 flag7/9。由此确证保存回报率时会**请求一个额外原厂普通延迟任务**，不是直接同步的硬件 rate commit。

根据之前普通 RTOS timeout 算法证据，若以31250 ticks/s换算，157 ticks 名义为5.024ms；**这只是软件调度请求的量纲换算，不是实测、不是关闭或开启某项时的鼠标输入延迟，不是LED持续时间，也没有证明这个任务的实际回调就是硬件 rate apply。** 之前 W159 已确认普通运行 8K 选择的内部115µs与 maintenance threshold8；本次不更改它们，也没有找到将辅助 marker 与真实115µs源或USB实际发送绑定的证据。

合法 selector0 控制（既有研究已确认可存在只回显不保存）下，inactive profile2 Stored 8000/ordinal6 后再请求500：native response 回显请求，但 GET 仍8000，rate marker selector6；没有新的 save 或延迟工作请求。这显示 marker 绑定已有缓存而非一律绑定 host 请求。该 selector 的实际连接含义仍未证明； W140 已有显式重新读回，不能将此条件夸大为当前已触发的 UI bug。

### 3. 可见与不可见状态

W140 的 `FactoryForm.LoadState` 从普通已读取配置更新 Profile、DPI stage、rate 的选中项；`ReadDevice()` 与明确 `Change` 后的 `FactorySession.Read`/readback 才是现有普通 UI 刷新来源。已有源码确证选项展示的是 ordinary stored 值，并非收到硬件 LED 或实时物理 rate 通知。没有证据证明上述三辅助 marker 与 W140 的实时 UI 订阅关联；也没有证据允许更改它们来优化运动延迟。

本次不查未知 LED/GPIO/物理驱动、颜色/亮度、未知 task 内部、资源授权、保护、鉴权或安全路径。marker 的消费者、优先级和时序、是否造成实际输入拥塞、普通 rate 延迟工作的实际 callback/完成反馈均未知。不能称禁用 marker 可降延迟，不能声称新的真实 sensor sync 或物理状态提醒。若下一步有公开普通接口证据，可核验实际后台提示与输入调度独立性；没有则不部署。

## 复现及交付边界

- 8 个既有普通来源 SHA pin，stock/W134 两个已固定镜像一致；9 个 scoped 既有普通片段一致，其中 enum lookup、延迟 wrapper 和正数 timeout conversion为此次新语义，不计成9个完整独立函数。
- 每镜像4个 profile 选择、2个合法表设置、4个 stage 设置（含重复）、10个合法 rate 设置与1个 selector0 对照。两镜像一致、重复JSON一致；所有实际 lower callback/持久化/工作调度/驱动结果 fixture。
- 文件 `verify_user_status.py`、`evidence.json`、索引、报告与日志独立保存。无设备操作、未知寄存器/安全资源访问、固件修改/输出、刷机或上游轮询；无新可刷候选。
