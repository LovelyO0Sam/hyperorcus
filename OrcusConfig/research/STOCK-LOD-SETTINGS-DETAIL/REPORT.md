# ORCUS 原厂 LOD、Motion Sync、Ripple、Tracking 普通配置链路

## 结论

本研究把 W135/W140 已验证的合法设置读写，延伸到原厂 CPURAD 与 W134 的**普通配置到驱动请求边界**。两镜像对应代码段一致，虚拟 CPU 原始指令回放一致。没有访问设备，没有执行底层 sensor 服务、未知硬件或安全权限路径，没有生成固件。用户运行时配置、实际抬升距离和实际传感器算法仍须物理验收。

### 1. LOD 是五个原厂预设，不是已证连续物理数值

W140 控制面板从上至下的五个已支持选项：

| 界面显示（不是实测高度） | 原厂普通 profile 存储值 | 模拟普通 setter 请求 | 副状态 RAM marker 选择值（用途未定） |
|---|---:|---|---:|
| 0.7 mm | 135 | 同值参数 | 1 |
| 1.0 mm | 1 | 同值参数 | 2 |
| 1.3 mm | 19 | 同值参数 | 4 |
| 1.5 mm | 21 | 同值参数 | 5 |
| 1.7 mm | 23 | 同值参数 | 3 |

原厂 mode4 ordinary setter 将选定合法值存入指定 profile，若它是当前 profile 且存在普通描述符 callback，调用这一已有普通边界，随后请求保存；读回读取指定 profile 存储值。inactive profile 同样可存取，但不立即调用该驱动边界。两者都会更改一个普通辅助 RAM marker，数值顺序与界面列表不完全相同；未证明此 marker 的消费者/用途，**不能当成另一份 LOD 标定表、相位时序或物理应用结果**。两个 profile 的五档回放均通过；另有 active 同值重复设置，普通 callback fixture 返回0，存储与合法读回仍一致。0 的实际物理语义未知，不能称驱动失败；只能证明成功读回不包含底层 callback 成败确认。

既有 `phase_orcus_native_lod_bank_audit.py` 已审计过底层有限 LOD preset 映射；本次只 pin 其来源，不重跑、扩大字节范围、移植代码或提供 sensor register 写法。**五档的 UI 标签和普通存储/请求语义已证，不等于五个物理毫米已校准。没有证据可以支持0.1 mm任意细调，或将其他值插入其间。**

### 2. 原厂 Motion Sync/Ripple/Angle 是独立普通设置

| 项目 | 原厂普通 profile 字段 | 活动 profile 合法设置 | 非活动 profile 合法设置 |
|---|---|---|---|
| Motion Sync | +0x56 | 保存值，调用独立 feature callback，再请求保存 | 保存、请求保存，不调用 feature callback |
| LOD | +0x5b | 同上；另有普通辅助 marker | 同上，无 driver callback |
| Ripple control | +0x58 | 独立 feature callback | 无 driver callback |
| Angle value | +0x5c | 保存 signed 值并请求保存，**之后**才调用 feature callback | 同一存储/保存，不调用 callback |
| Angle snap | +0x57 | 独立 feature callback | 无 driver callback |
| Tracking | +0x5d | 进入不同普通 mode-selection/service 路线；本研究在边界前停止 | 已知 2K、Hyper off fixture 合法存储/保存；不调用 mode service |

每个已完成设置测试都核对另一 profile 全字节不变、mode4 普通描述符不变、指定 profile 合法 GET 同值。Angle 的 -30、0、30 三档均通过（-30 普通字节的 signed 值为226）。这些路径与 `STOCK-MOTION-QUALITY-DETAIL` 的**后端 decoded motion**结果互补：独立 flag 不等于 MCU 增加物理曝光锁定或证明 sensor 内部没有延迟/滤波。Motion Sync 不等于 SensorLock，Ripple off 不等于所有动态平滑完全为零。

### 3. 合法 profile 切换与 mode4 重新初始化不同于 partial rebind

原厂普通 profile select 先切换当前 profile index 并请求保存，实际 feature apply 通过既有后继普通路径；两套不同合法值，均在 3200 DPI fixture 原始指令回放证明：

```
ordinary_profile_select(new_profile):
    change_selected_profile_index()
    request_deferred_apply_and_save()   # 调度为 fixture

ordinary_profile_apply_prefix():
    refresh_stage_and_request_effective_DPI()
    request_selected_motion_sync()
    request_selected_lod()
    request_selected_ripple()
    request_selected_angle()
    request_selected_angle_snap()
    # 此处测试止步；完整后续全 profile 应用未验证

ordinary_mode4_init():
    ordinary_init_boundary()           # fixture，不执行内部硬件
    request_effective_DPI()
    request_motion_sync_lod_ripple_angle_snap_in_same_order()
    ordinary_init_tail_boundary()      # fixture
```

两个 selected profile 的普通 callback 顺序与参数完全匹配，切换时不误用上一 profile。原厂同 mode4 的 partial rebind wrapper 只请求已知普通 rebind 边界（opaque fixture），该前缀中不主动重复上述五项。**不能推导 rebind 的内部硬件服务不重设它们，也不能推导全 resume 中真正生效的配置以及旧 report epoch。** 这是原厂配置“读回已存储”和“后继真实生效”的又一层边界，而非确认了真实切换 bug。此前 W146 已给出普通数据生命周期问题，这里不重复。

### 4. Tracking 与五项常规 feature 不是同一调用链

合法 Tracking on/off 在 inactive profile（2K、Hyper off）测试中均完成普通设置与保存，并更新另一个独立辅助 RAM marker，未调用实际 mode 服务。在 active profile 8K、已确认普通 mode4 fixture：

- Tracking on：原始普通代码先写入 profile flag=1 与辅助 marker，然后即将进入另一原厂 mode service；止于 callback 调用前。
- Tracking off：原始普通代码先写入 profile flag=0 与辅助 marker，再进入 rate-dependent mode-selection 分派；止于分派前。

两个 active prefix 均**未完成 handler、未确认保存或 GET 或实际模式切换**；不会把还保存在虚拟请求缓冲区的数据当作成功 reply。记录 `stored_before_stop` 只证明普通软件更新先发生。未运行该未知内部路径，没有更改模式服务、寄存器、特权资源或任何真实配置。

因此 UI Tracking checkbox 不能直接视为原厂硬件 FrameSync/真正曝光锁定，也不同于普通 Motion Sync/Ripple 的单个独立 callback。没有证据将其内部模式映射到其他型号。LOD 辅助 marker 与 Tracking 辅助 marker 是不同普通 RAM 记录；消费者未知，不能因标志写入相似就指派物理意义。

### 5. 实际结果与验证边界

- pin 8 个已有普通证据；原厂/W134 两个已固定镜像；11 个 scoped 普通片段逐字节一致、6 个已知 ordinary dispatch route、7 个普通 profile 存储点、10 个 ordinary feature callback 位点。片段数不是11个完整独立函数，更不是全固件反编译率。
- 每镜像 33 个合法 feature store/readback（含5个 outcome=0 fixture），2 个 selected profile apply prefix，2 个 normal mode4 init/rebind 对照（每组2个入口），2 个 inactive Tracking 完成，2 个 active Tracking **停止于未验证 mode 边界**。两镜像全部一致。
- `verify_lod_settings.py` 是用户项目的独立只读证据入口；只读 pin 与原厂/W134，虚拟普通配置，标准 CPU 回放，无真实 HID/USB/无线、未知 MMIO 或设备。
- 无新增可部署固件修复：应继续让面板区分已读回的配置与尚未证明的物理生效，维持既有五档而不增加0.1mm实验值、不把 Tracking 命名为 SensorLock。实际 LOD 需真实设备校准垫面/抬升距离，Motion Sync/Ripple/Tracking 效果需合法物理时序/跟踪测量，不能凭配置 readback 或 mock 宣称最低延迟。
