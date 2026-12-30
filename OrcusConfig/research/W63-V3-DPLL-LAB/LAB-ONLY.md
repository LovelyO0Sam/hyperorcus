# W52 / R27 离线验证报告

## 原厂镜像与归属

factory_evidence.py 直接检查两份 0.0.1.9 原厂自解压包的目录、包内配置与镜像散列。鼠标 PID 0042 仅主固件槽列出 DM198_8K_Mouse_54H20_capurad_code_v0.0.1.9_20261018.hex，另三个槽为空。镜像区间为 [0x0E067000, 0x0E091EA4)。接收器 PID 0036 有独立的 CPUAPP 和 CPURAD。按接收器 APP 堆栈范围搜索向量，接收器命中 0x0E03A800，鼠标无命中。此启发式检查不能排除鼠标上另有出厂预置的固件。

鼠标镜像包含 ipc-3-12、ipc-1-3 和 ipc_to_sysctrl 字串、IPCT130 及 SECDOMBELLBOARD 地址。GPIO0 和 GPIOTE130 的地址出现在 0x0E089B7C 和 0x0E089B88。DPPIC130/132 域表位于 0x0E089DA4 和 0x0E089DBC。局部分配器可选通道 3，GRTC 本地顺序为 15、14、13、7。静态指针不能说明运行时的所有权。原始目录和引用位置保存在 offline.json 的 factory_evidence 节。

依据 [Nordic owner ID 定义](https://github.com/zephyrproject-rtos/zephyr/blob/main/include/zephyr/dt-bindings/misc/nordic-owner-id-nrf54h20.h)，APPLICATION 为 2、RADIOCORE 为 3。W51 模型允许调用者自己提供期望归属，W52 限定为 RADIOCORE，并检查权限属性、锁定、空闲状态和跨域互斥。32 组模拟授权通过，1184 组冲突拒绝。仅支持模拟输入，不能据此推定板上授权。

## MOTION 与 SensorLock

edge_epoch.py 在合成寄存器上同时验证 P0.08、下降沿、事件模式、两端通道使能、发布订阅、同一代资源租约和捕获时间。1440 组中仅 96 组满足所有条件。独立边沿计数、冻结确认和授权仍来自模拟。另有 256 组第二项资源竞争及 1024 组旧输出回滚测试。没有在发布镜像中启用新硬件路由。

进一步确认需要同一鼠标启动周期的实际 SPU 权限和通道占用、跨核资源保留记录，以及 MOTION、SPI CS/SCLK 和时槽参考同步测量。要区分数据就绪与曝光结束。未验证光学 SensorLock 或端到端最低延迟。

## 修复与性能

- W51 在恢复耗尽后可同时返回 status=4、fault=0 和空闲标志。W52 未恢复时报告 fault=2，清理成功的历史故障仍为 fault=0。面板对 W49–W51 的歧义状态限制启动及设置写入。已排队时先读到缓存的空闲回复会继续有限次只读确认，不重发写命令。
- 64 组正常短 SPI 传输跨周期或比较事件注入全部进入快照恢复。保留 32 组扩展短传输检查及 208 组故障快照测试。无线 Track 在投票和提交时检查最新本地时槽误差，14 组提交复核通过。强制恢复不受此条件限制。
- W51 与 W52 八模式各比较 24 帧，模拟运动、SPI 命令和 96 字节状态一致。常规帧新增 18 条 Thumb 指令，校正帧新增 9 条，恢复帧不变。正常 Track 保留两写。没有提前读数，没有实测延迟收益。
- 124 项 Python 单测、110 项面板检查和 36 组 W49–W52 Thumb 回复与 C# 启停联测通过。没有实际 HID 设备或现场报错抓包。R27 两个原始镜像的散列均与 W51 配套版本一致。实验默认关闭，保留 W51 的原厂分配器回滚修复。未运行更新器。

## W53 delta (offline)
- Compare owner predicate is exact (1), not merely nonzero. The return value expresses rejection. 16 combinations replayed against actual W52/W53 Thumb: W52 6 false successes, including 2 unapproved publications; W53 0.
- 192 synthetic frames match W52 SPI commands, motion and all 96 bytes of state. W53 retains +5 instructions per 5-stage frame or +8 per 8-stage frame for the stricter ownership check, while the radio slot hot path removes two redundant comparisons. No physical timing result.
- V4.30 135 GUI/transport checks, 36 dropdown cycles, 45 native packet start/stop sessions, 124 project tests; offline only.
- 132 cases in fresh_edge_model: 12 valid, 120 rejected duplicates, stale, revoked, invalid epoch or uncertain edge events; restoration debt persists. Model not connected to native firmware. For hardware route, see UPSTREAM-W53.md.

## W54 offline
Actual Thumb fault injection at the RF actuator claim: W53 10 stale commits across owner revoked/corrupted, fault, and invalid/provisional feedback with both inherited masks; W54 zero. Two valid corrections retained. This models revocation at an instruction boundary only, not physical ISR priority.

## W55 offline
192 normal synthetic frames on actual Thumb code match W54 in SPI command sequence, all 96 state bytes, and movement output. Capture/delta helper merges two calls; saves 16 normal, 18 Sense, 30 Probe and Track, and 32 on some extended Track frames. No changes to SPU, DPPI, hardware routing or physical validation.

Additional direct native helper test: 98 combinations of compare/captured time, including negative unsigned differences and 32-bit wrap, match MMIO read/write order, output registers r2/r3, preserved r0/r1 and APSR NZCV flags. See capture_delta_equivalence.py.

## W56 offline
192 normal synthetic frames match W55 (same SPI, motion and full 96-byte state); exactly 2 instructions removed at final completion. RX buffer+2 is halfword aligned, +4 word aligned, both loads precede stores. No new hardware route.

## W57 queue experiment
80 backlog scenarios each, 160 duplicate/lost samples on W56, zero on W57 within five-record capacity; 32 waiter cases and failed get protection. Overflow threshold reduced from 8 to 5, stock purge behavior retained. Not physical tracking verification.

## W59 full capacity queue experiment
128 backlog cases, full radio ring2 push/pop, all head slots, 8 phase-lifecycle isolation cases, 16 native waiter cases, worker preemption and failed-get protection passed. 8x6B complete records inside previously reserved ring2 tail; original 9th insertion purge threshold restored. No physical validation.

## W60 ring bounds
240 actual native ring combinations per candidate; all 144 legitimate lengths pass on W60; all 96 zero/oversized requests rejected, W59 6 adjacent-state overwrites reproduced under synthetic abnormal lengths. BASEPRI preserved. No real hardware tests.

## W61 radio length-coded read
96 complete valid cases and 112 synthetic malformed lengths. W60 overreads all 112; W61 rejects all without touching output and advances the malformed head. Valid path 1 fewer executed Thumb instruction; physical timings unmeasured.

## W62
1024 actual Thumb status and observation combinations preserve all six sample bytes. One status load and one instruction removed, no optical timing assertion.
