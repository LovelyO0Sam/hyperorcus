# 分阶段实验方案（须用户逐阶段明确授权，不自动刷写）

目标：把 `HARDWARE-CAPTURE-REPORT.md` 中的 U 项逐条变成实机证据或明确的否定结论。
原则：只读优先；一次只验证一件事；任何异常立即停止并走恢复包；不修改 SPU/UICR/PPIB/安全域；不把模拟或单次软件读数宣称为曝光证实。

## Stage 0 — 离线证据（已完成）
- `verify_all.py`：5 个生成器 + 5 项单元测试全部通过；证据 JSON 在 `evidence/`。
- 结论：唯一候选 DPPI channel 3；GRTC CC7/13/14 为原厂集合；SPIM130 END 无 DPPI 路径，仅 IRQ 421 软件锚点；板级 SPU/PPIB 授权与 P0.08 曝光语义仍为 U。

## Stage 1 — 只读板级授权与资源快照（需用户许可手动安装一次性审计包）
仅通过项目既有已核实的只读 GET 扩展（与 E2/E3 同 ABI 约束，默认关闭、一次性、无资源分配），读取：
1. `0x230074D0` GPIOTE130 软件可用通道掩码、`0x2300DBBC` initialized 字节、`0x230074D4` GPPI handle 掩码；
2. `0x230074E4/E0/DC`（DPPIC130/132/134 软件分配位图）复核 E2 的 `0xFB/0x0D/0x09`；
3. `0x23006BEC` GRTC free 复核 `0x6080`；
4. `0x2300DB30` 处 P0.08 pin descriptor 半字（期望 callback/TE 位为 0）；
5. 仅当存在**已文档化且地址已证实**的 IronSide boot report 时，只读前 8 字节 magic+version 识别 IronSide SE 版本（W54 `boot_report_model.py`）；**禁止**扫描 RAM20 或猜测 boot report 地址；若版本 < 23.3.0+26 或地址未证实，则 PERIPHCONF 读服务不可用，STOP 并报告 U 未解。

判据：GPIOTE 可用通道为 0 或 P0.08 已有 TE/handler → 停止。位图通过只代表 CPURAD 软件视图，不代表 SPU/PPIB 授权。

## Stage 2 — 外部物理测量（示波器/光电探头，不依赖任何新固件）
在用户手动许可的实验环境，用示波器同时观测：
- P0.08（MOTION，active-low）与 SPI CS/SCLK；
- 若条件允许，光电探头/光电二极管观测传感器曝光窗口。
测量并报告：
1. P0.08 下降沿是否每曝光帧恰好 1 次（连续移动 10k+ 帧统计，记录低电平缺失/合并/毛刺比例）；
2. 下降沿→曝光结束→SPI 读→SPIM130 END 的固定偏移与抖动；
3. 静止和微动时 P0.08 是否保持高（若非逐帧脉冲，则 SensorLock 反馈源不成立）。
判据：没有 1:1 与可标定传递函数，则不进入 Stage 3/4，也不宣称 SensorLock。

## Stage 3 — 门控被动单路捕获（仅在 Stage 1+2 通过后）
只使用原厂函数与 channel 3，不写 U、不改 SPI 时序、不改 RF/USB：
1. 在关中断临界区内申请 GPIOTE 通道、GRTC CC（7/13/14）与 GPPI handle；读回所有端点寄存器的既有值。
2. 在禁用状态下用 `0x0E07AA98`（p_pull=NULL, p_handler=NULL, HITOLO）配置单路 Event；用 `0x0E07AF00`（int_enable=0）确认不写 INTENSET；绑定 `PUBLISH_IN[ch]=0x80000003`、`SUBSCRIBE_CAPTURE[cc]=0x80000003`，使能 DPPIC130/132 CHEN bit3 与 CCEN。
3. 仅在已确认读权限下读取 channel 3 的 SPU/CHEN/CCEN、P0.08 配置；任一读故障立即停止（不重试）。
4. 有界短窗口：以 SPIM130 END（IRQ 421）为锚点，至多 N 个报告周期；记录 CC 52 bit 高-低-高一致性、EVENTS_IN 计数、SYSCOUNTER 包络。
5. 先禁 Event、再禁 route、等待有界在途脉冲 drain、读回端点清除；全部确认后才归还软件掩码，否则隔离并要求断电恢复。
判据：捕获时戳落在窗口内、事件计数=1、与 Stage 2 的 P0.08 物理波形一致；否则只报告否定结果，不启用任何校正。

## Stage 4 — 完整 SensorLock（当前不可交付）
仅在 Stage 1–3 全部通过，且找到并验证 PAW NEXT I 的逐帧相位控制接口（不猜测 PAW3955 地址）后，才可由 Dot 评估闭环：
- 使用 `capture_contract.py` 的新鲜度/epoch/恢复债务契约，owner=1 且 RF idle 才允许预约 U；
- 与 USB SOF / RF 时隙建立共同基准，并对 P0.08 边沿→曝光传递做标定；
- 不得将 SPI START/END 或单次 GRTC 读数当成曝光时刻。

## 恢复与禁止事项
- 恢复：使用项目内已核对 SHA256 的对应版本恢复包；先确认基本输入再继续；隔离状态必须断电恢复，不把可疑资源交回原厂 allocator。
- 禁止：自动刷机；写 SPU/UICR/PPIB/安全服务；扫描未知 RAM/MMIO；强开 TIMER131/133；放宽容错继续投票；把离线模拟或 P0.08 运动相关性写成实机 SensorLock 证实。
