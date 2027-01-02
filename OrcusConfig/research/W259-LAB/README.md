# ORCUS H20 8K · W259 有线与无线自适应同步实验版

> **已被 W260 取代（2027-01-01）**：W259 实机卡顿恶化（110→555、送达 8.7/10、启动卡顿簇）——出口缺调度 poke 所致。请使用 [W260](../W260-LAB/README.md)（驱动 1.42）；本页保留作对照。

[驱动 1.41](../../h20-driver/OrcusH20Config-W259.exe) · [仅鼠标更新器](../../release/W259-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W259-EDGE-LAB-MOUSE-ONLY.exe) · [离线结果与限制](RESULTS.md) · [哈希与统计](summary.json)

协议 `0x0247`。基于 [W258](../W258-LAB/README.md)（SPI END 恢复原厂射频泵 + 恒 0x20 IPR + deadline 守卫 + SOF/Crystal ACK + 三次帧标记自适应）。

## 实测驱动的一处修正：泵从 ISR 入口移到出口

W258 实机数据（无线 8K，与 Kunai 对照）显示残余问题：99.8% 间隔规律但仍有 110 次卡顿（最大间隙 0.712 ms ≈ 5–6 个 slot），MousePlotter 每报 counts 散布带远宽于 Kunai（合并 delta 未消除）。反汇编逐指令核对发现顺序偏差：**原厂专用处理器是在末尾运行泵对**（SPI END `0x0e06d810 bl 0xe075880`、`0x0e06d814 bl 0xe0753c0` 然后 pop；TIMER130 `0x0e06dd74/78` 相同），而 W258 把这对放进了 ISR **入口**。入口泵意味着每次 SPI END 先把 RF 回调清单跑完才轮到相位机编程下一个 DMA 发布器——射频繁忙时泵长达数百条指令，传感器读样被拖过 TIMER130 比较点，该拍无 decode，运动量并入下一报。这正是实测里规律性 0.25 ms 尖刺 + 宽 counts 带的来源。

W259 把全部接管出口（state2 停止、无事务返回、phase advance 两处、recovery failed）汇入一个 6 字节尾块 `bl 0xe075880; pop {r0-r6,pc}`——与原厂专用处理器"先处理后泵"的顺序逐指令一致。泵的节奏不变（每次 SPI END 恰好一次），只是排在读样之后。

**调度 poke 的取舍**：出口尾块只保留泵，不含 `FUN_0e0753c0`（PendSV poke）——已验证的代码池在为 `rf_sum253` 保留 18 字节后放不下 10 字节的完整泵对。poke 仍按原厂节奏执行：TIMER130 原厂尾部（`0x0e06dd74/78`，每拍一次）+ 465 个共享桩向量，PendSV 公平性不受影响；`test_kick259` 校验了这些原厂字节完好且 `hw_deferred` 仍尾跳 `0xe06dd0c`。

其余全部继承 W258：deadline 守卫、自适应三次帧标记、SOF/Crystal ACK、SPI END 恒 0x20（有线/无线一致）、驱动选项不变。
