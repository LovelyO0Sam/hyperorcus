# ORCUS W62 MOTION SNAPSHOT EXPERIMENT / CRYSTAL R27 实验包

仅用于 ORCUS ZERO H20 8K（37B0:0042）及 CRYSTAL 8K（37B0:0036），基线 0.0.1.9。只支持匹配的相对移动协议。实验默认关闭，重启不保留。未刷机，未实测传感器、无线链路或输入延迟。仅供个人非商业研究。

## 手动测试

先备份配置并准备备用输入设备、W52-R27-RECOVERY.zip。核对 SHA256SUMS.txt，关闭旧实验并退出其他控制软件。仅在厂商更新器识别正确目标且允许更新时操作。已安装标准 R27 时无需重刷接收器。否则先手动更新接收器，再有线更新鼠标。保持供电，重新上电后先测普通移动、按键、滚轮。任何异常都应停止实验。

控制面板使用 W52 版。命令行示例为 W62-Control.exe usb status，无线时将 usb 换为 rf。先确认原厂设置为 8000 Hz，无线须确认 R27。依次单独测试 sense、probe、track，每次切换前执行 off 再查 status 确认停止且快照恢复。无线可先用 observe，pll 的默认目标为 64 微秒。不要把目标相位当作实际延迟。故障或停止未完成时不要继续改参数，按回退包 RECOVERY.md 处理。

## W52 变更和限制

Control Studio 4.39 兼容 W49–W52。可先在 W51 使用新版面板。每次启停只发一次写请求，最多三次只读确认。若旧版状态为 4，即使活动位已清零，仍不能判断 Bank 0 是否恢复，面板会禁用启动和设置写入。先关闭实验，重新读取，若仍未恢复则重新上电并检查。W52 在状态 4 且仍需恢复时额外报告 fault=2。未确认恢复前不要重启实验或更改设置。

W52 把短 SPI 完成时的周期及比较事件检查扩展到常规帧。在无线 Track 投票及实际提交两处检查最近的本地时槽误差，超出 ±1 微秒则取消这次校正。已欠的 U25 恢复仍优先。R27 固件不变。

鼠标 0.0.1.9 原厂升级包只有 CPURAD 镜像。GPIOTE130 到 GRTC 的候选通道 3 已在模拟器重放，未取得实机 SPU 配置、跨核授权或光学曝光证据。未在固件中启用新路由。保留 W51 原厂 GPPI 分配失败回滚修复，该修复在实验关闭时也存在。详见 offline.json 的 factory_evidence 和 owner_gate。

## Track 时序

- 正常帧在 46、50 微秒发 C041、C040。56、74、84 微秒采样 P0.08，91 微秒读地址前和 106 微秒收尾时再采样，96 微秒启动数据段。每帧保留运动发布和质量检查。Probe 只观察。
- 仅合格的连续方向票可预约一次 U24 或 U26。校正和下一帧强制恢复均在 50 微秒写 U，56 微秒关门。两类帧的门宽约为 10 微秒，不能作为 4 微秒常规帧参加投票。每轮最多四次尝试，两次连续居中可续额。
- 读回 U_state 的 24/26 表示预约，25 表示常规。128/129/130 表示校正已认领、U 完成、关门完成。131 表示欠恢复。132/133/134 表示恢复已认领、U25 完成、关门完成。完成依据是 SPI 长度与 END，不代表光学曝光或寄存器实际生效。仅成功跨帧后释放恢复状态。
- 无线失锁取消未提交的预约，保留已认领状态和恢复义务。欠恢复期间禁止无线相位校正。传输、时限或所有权异常仍触发停止和原始快照恢复，不能把 U25 当作原厂值。
- R27 继续使用无线 ADDRESS 清零计时器及合格 ACK 捕获，SOF 仍从中断时间估计。未更改 CPUAPP，未分配新硬件通道。P0.08 的电平采样不等同于独立硬件边沿时间戳。无完整 SensorLock 或最低延迟的实测结论。

常规 Track 与 W49–W51 相同，比 W48 少一条两字节写命令，8 Mbit/s 下对应 2 微秒纯串行占用。读数时刻未提前。实际性能须通过同面、同速、同回报率的 SPI/MOTION/RF/USB 联合测量确认。离线结果见 offline.json，镜像哈希见 manifest.json。

## W53
Only exact owner=1 can publish a compare. A revoked owner returns an explicit failure; radio slot checks combine compare/branch without changing predicates. No new peripheral routes, no physical validation.

## W54
Revalidate timer ownership, fault and confirmed RF reference inside the existing IRQ-protected actuator claim. No stale phase actuation after loss; no hardware route change.

## W55
Combine timer CAPTURE2, compare read and signed-free delta predicate into one native helper. The exact MMIO sequence and guards remain unchanged; synthetic normal-path proof shows 16–32 fewer executed Thumb instructions per frame compared to W54. No physical latency claim.

## W56
One aligned halfword store replaces two byte stores in overlapping SPI RX buffer copy; both source words are loaded before any writes. Same 8-byte content, no added unaligned accesses. Exactly two fewer Thumb instructions on normal final data completion, not measured physical latency.

## W57 QUEUE EXPERIMENT
Native motion queue now carries 5 complete 6-byte samples, not 8 notifications. Correct motion samples within capacity; purge can occur earlier. This variant is experimental and is NOT an unconditional daily-use recommendation. W56 is the rollback and recommended comparison. See QUEUE-EXPERIMENT.md.

## W59 FULL-CAPACITY QUEUE EXPERIMENT
Eight complete 6-byte motion records restored within the existing radio ring2 reserved tail. No compression, no earlier purge. W56 is the comparison/rollback. See TAIL-QUEUE.md. Strong offline memory fences, not hardware verification.

## W60
Native radio ring memcpy accepts only 1..12 bytes. W59 could overwrite adjacent state on abnormal oversized internal length in synthetic replay. W60 rejects all oversized lengths before taking the existing BASEPRI copy lock. No claim that stock callers pass such lengths in practice.

## W61
Length-coded dequeue snapshots the slot address/header once, accepts 0..11 payload bytes, and discards a malformed head with false return and untouched output. 96 valid, 112 malformed synthetic native entries; zero overread after patch, one fewer instruction in valid path.

## W62
Both motion flags use one completed status-byte snapshot; 1024 native cases match W61, one SRAM read and one executed instruction saved. Full-capacity queue, bounds protection and timing guards retained. See SENSOR-EVIDENCE-SUMMARY.md for cross-agent physical-evidence limitations.
