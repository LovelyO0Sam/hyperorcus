# W250 — 门控/自适应停滞看门狗（gate stall watchdog）

[上一版 W248](../W248-LAB/RESULTS.md) · [配置器](../../h20-driver/OrcusH20Config-W250.exe) · [鼠标 1.10 更新器](../../release/W250-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W250-ADAPTIVE-LAB-MOUSE-ONLY.exe) · [校验清单](../../release/W250-MOUSE-1.10-CUSTOM-UPDATER/SHA256SUMS.txt)

## 修复的问题

现场反馈：开启**逐拍门控**或**自适应**后，有时光标完全不动（必须重新插拔/重启）；偶发的"光标不动"也出现于连续模式。根因定位为逐拍轮询的 07:40 暂停/释放写序列在特定时序下使传感器停止追踪——之后即使移动鼠标也没有任何 motion 样本，只有断电才能恢复。

## 方案：stall208 内联停滞看门狗（+20 字节，无 veneer）

- `stall208`（TIMER130 服务，中断屏蔽）在 DMA 恢复路径（pend/late→record）前内联 `GATE_FALLBACK`（18 字节）：
  - HW+116（32 位字）为**停滞事件计数器**：每 16 个连续无 p3 END 的 TIMER130 tick（HW+120 饱和后每 tick 走恢复路径，每 16 tick 一个事件）加 1。
  - **p3 的 END 处理路径清零该计数器**（`slot_free` 采样构建后，`movs r0,#0; str r0,[r4,#116]`）——任何真实传感器 END（运动 0xB7 或空闲 0x36 状态）都证明传感器活着，streak 归零。
  - 计数达 **1024 事件 ≈ 16384 tick ≈ 2 秒总静默**（`lsls r0,r1,#21` 检测 bit10）时触发回退：`ldr r0,[r4,#124]; bic r0,#0x8000; str` 一次 RMW 清除 word124 bit15 = HW+125 bit7（门控武装位），deadzone 低 7 位原样保留。
  - 回退后门控暂停写停止，连续反馈重新接管轮询，**光标无需断电即可恢复**。驱动重新 APPLY 会再次武装门控（stop→SET8→arm，SET8 要求空闲态）。
- APPLY 时 `arm_b` 的既有 `str r0,[r4,#116]` 字清零复位计数器。
- HW+116 停滞深度经 `cfg_get8` 暴露：回复表第 4 项从 HW word 16（busy 计数器，驱动不使用）重指向 word 29，**回复保持 12 词 / 58 字节**——HID 65 字节报告装不下 13 词（62 字节回复会越界且 `ok_get` 长度不匹配导致诊断超时，均已在仿真中复现并修复）。`snapshot_words` 同时改为从表首字节读字数（对 12 词表无行为差异）。
- W250 专用裁剪：p3 的 HW+121 重试诊断计数器退役（`b status` 直跳，腾出代码池空间）；驱动不再显示该诊断。

## 已知边界

- 门控/自适应**正常空闲**（传感器每拍仍有空闲状态 END）会计入 progress 并清零 streak，不会误触发；触发条件是**完全没有 END** 的总静默。
- 回退后调度保持门控武装时编程的 TIMER 计划，直到下一次 APPLY；不自动重连门控。
- 不宣称曝光锁定（exposure lock）——见 W248 RESULTS 的同项声明。

## 回归

- [test250](test250.py)：192 项原厂行为对照（factory_check 镜像比对）+ feed/恢复/路由/边界，全绿；HW+121 断言已按 W250 裁剪放宽。
- [test_watch250](test_watch250.py) 新增 7 项：有线/无线 × 门控/自适应 触发（16384 tick 静默 → bit7 清除、deadzone 保留、streak≥1024、首个 END 清零、重 APPLY 重新武装）、实时轮询不误触（64 轮交错 12 tick）、连续模式看门狗惰性 + stop/re-arm 恢复交付。
- [test_gate250](test_gate250.py) 26 组、[test_adaptive250](test_adaptive250.py) 104 组、[test_recovery250](test_recovery250.py) 180 组、[test_lift250](test_lift250.py) 抬鼠全链路、[budget250](budget250.py) 时序预算全部通过。
- 驱动 [test_r1_w250.ps1](../../h20-driver/test_r1_w250.ps1)：schema 560–574（含 W250）UI 用例、w4 看门狗字解析、180 轮 UI 往返，通过。
- 已知（先于 W250 存在）：`test_wireless248/250` 的 rf237.parse 一处断言失败，与本版改动无关（见 W248 基线）。

## 交付物

| 文件 | SHA256 |
|---|---|
| `research/W250-LAB/W250.hex` | `52bb8067b679962d57fa10d1e7b6ed01b3e6682938591e8b15709b1c31678d4c` |
| `release/W250-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W250-ADAPTIVE-LAB-MOUSE-ONLY.exe` | `cf124ab69ac98760b242091d2c3accd263f99966ae23db30cf7fd46e6f41c26b` |
| `h20-driver/OrcusH20Config-W250.exe` | 见 `h20-driver` 构建输出（`build_driver.py --w250`） |

配置器 1.32 · 更新器内嵌明文校验 `52bb8067…`（Lab 模式不自动刷写）。真机验证待机器回手后进行：逐拍/自适应长时间开启 + 待机/移动交替，确认无冻结且看门狗计数显示正常。
