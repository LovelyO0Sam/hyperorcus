# 通宵迭代汇总（2027-01-03，起点 85772d5）

## 找到并修复的 bug

1. CFG178（驱动 1.78）：预设/只读探针被自适应故障
   禁用连带禁用；故障警告补全模式。
2. CFG179（驱动 1.79）：legacy 读回清洗，降级/损坏
   记录不再使配置器读不了设备。
3. **W293（schema 0x0268，驱动 1.80）**：AUDIT300
   发现 sync_enter occupied cbnz 截断，W280–W292
   arm 忽略 SPI BUSY 占用并发写同步表；cmp/bne 修复。
   池 33B/8B。警告已同步全模式。
4. CFG181（1.81）：AutoRecovery 拒绝 W280–W292
   自动恢复。CFG182（1.82）：SensorArm 重试 0x16。
5. AUDIT301：assemble strict cbz 截断守卫防复发。

## 审计覆盖（纯测试代）

AUDIT294 配置字/cfg_set 穷举/采样映射；295 DMA/
发布预算/IRQ/计数宽度；296 冷启动/arm 纪元；
297 自适应漂移闭环；298 队列集成 24000 ops；
299 stall 看门狗；302 deferred；303 ref208
（W269 ref_seed 死代码记录）；304 ack/sof；
305 slew 提交；306 分支普查；307 池回收无收益；
308 字面量；309 栈平衡；310 primask 配对；
311 分发矩阵；312 guard 极端；313 分桶；
314 controller；315 advance DMA；316 ISR 矩阵；
317 arm 门控；318 故障范围一致性；319 历史重建门
（21 代逐字节，W261 既有差异）；320 W261 定位；
321 实机残余清单；322 寄存器破坏普查；323 HW 偏移。

## 残余

见 AUDIT321 清单。驱动 exe 本机无 csc 未编译；
Windows `build_driver.py --v182` + `test_r1_v182.ps1`。
不声称零 bug/实机效果。
