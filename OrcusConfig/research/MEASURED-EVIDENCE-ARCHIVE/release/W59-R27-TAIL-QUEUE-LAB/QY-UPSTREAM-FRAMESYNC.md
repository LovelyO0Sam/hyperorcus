# W52 复核

两上游 main 再次核验为 0e675500 与 93a6f7ed。V3 的 TIMER4 读起点和边沿分开采集，V4 的 PatchBuilderV7 根据传感器配置选择帧同步参数。ORCUS 的板级资源不能从其他型号的通道号推断。

[Zephyr nRF54H20 owner ID](https://github.com/zephyrproject-rtos/zephyr/blob/main/include/zephyr/dt-bindings/misc/nordic-owner-id-nrf54h20.h) 定义 APPLICATION 为 2、RADIOCORE 为 3。W52 模拟检查将 owner 约束为 RADIOCORE，拒绝授权和导出值同时伪配其他 owner 的情况。真实 SECATTR 和占用仍须由板级证据确认。

# W51 复核

本轮主线 HEAD 为 0e675500 和 93a6f7ed。重新读取 qimosakuyu 的 framesync_v3p.c，参考 PPI_CH8 到 TIMER4 CAPTURE1、CAPTURE2 读时刻参考及 restore_pending 逻辑。该路线仅适用于其硬件，不能直接替代 H20 跨域通道分配。下文的 CC4/CC5 属另一个历史实现。

# W50 复核

本轮 git ls-remote 返回两条默认分支仍分别为 0e675500 和 93a6f7ed。采用恢复期间不累积到下一次调节的原则，保留本机定时器和原厂路由。

# W49 上游复核

2026-12-27 对 Git 和 GitHub API 返回的默认分支做了交叉核对。

- [ViperV4Pro-OpenConfig 主线 PatchBuilderV7](https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig/blob/0e6755004a741f1e99e2afa79c5744ff5e336b67/tools/PatchBuilderV7.cs#L550) 的实际 HEAD 为 0e675500。该版本对帧同步配置检查 bank 24 和 bank 6 的组合。本次主线没有 OpenV3Pro 目录。下文 W48 记录的 f4380df2 源码仍可按提交读取，作为独立实现参考，不称为当前主线。
- [ViperV3ProFirmwareTools 帧同步](https://github.com/qimosakuyu/ViperV3ProFirmwareTools/blob/93a6f7ed17fb177e60e2b2134d048ff30aaf9f48/framesync_v3p.c) 的默认分支为 93a6f7ed。重点复核了恢复债务、未知寄存器状态隔离和有界恢复。W49 保留 ORCUS 原有 SPI 所有权和快照 worker，不移植 Viper 的外设编号、时钟或 U 标定。
- W49 采用单次校正后恢复。正常帧 46/50 微秒两写，校正和恢复帧 46/50/56 微秒三写。跨周期前保留无线互斥，P0.08 仍为离散采样。
# Upstream OpenV3 checkpoint (2026-12-27 01:40 UTC+8)

- [Qiye-Theideamaker / loannes, commit f4380df289fccda963f10ed62cbe590f11d60c1e](https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig/commit/f4380df289fccda963f10ed62cbe590f11d60c1e) is new since 01:10. OpenMouseHub v2.1.02 with OpenV3 v1.20.00. [Firmware source](https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig/blob/f4380df289fccda963f10ed62cbe590f11d60c1e/OpenV3Pro/openv3_stage3.c), [host simulation](https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig/blob/f4380df289fccda963f10ed62cbe590f11d60c1e/OpenV3Pro/sim_stage3_pll.c). V3 alternate upstream remains `93a6f7ed17fb177e60e2b2134d048ff30aaf9f48`. Noncommercial, private research; no upstream vendor binaries redistributed.
- V3 nRF52840 uses GPIOTE7 P1.00 -> PPI12 -> TIMER4 CC4 and immediate CC5 read-start capture. Sensor controls include bank7:40 latch around 07:42 writes, then Bank 0 restore; V3's nominal 16K is 0x14 and ±1, not the ORCUS experimental 0x19. Its fixed-rate mode disables factory Motion Sync and sensor rest. ORCUS already uses C041/C040 with a held Bank 7 and mode-specific 0x19; no new unverified register or MMIO port.
- Its controller makes a one-report period change and returns to nominal, then cools down. Different deadbands by report rate. The host model's nominal-period function ignores requested rate and FPS mode (all tests are nominal 16K), and its simulated SPI writes always return success. Ten scenario checks are not hardware exposure evidence. In hardware source the bounded polling helper issues STOP without waiting for STOPPED and combines five writes even on failure; do not copy its recovery pattern. ORCUS retains bounded DMA ownership and Bank 0 recovery.
- Transferable correctness: count a phase adjustment only after the sequence succeeds. W36 previously increased Track count before starting the U transfer; actual Thumb short END showed count=1 and fault=1. W37 counts only after valid U and subsequent gate-close ENDs (not proof of optical exposure); budget remains charged for attempts, and RF mutual exclusion survives 128/129/130 claim states until wrap. Probe counters remain suggestions. No hardware sampling or automatic flash.

