# ORCUS ZERO H20 W189 · 修复逐帧控制写/9字节突发读 + 抑制原厂读线程竞争

基于 W188。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## W188 实机问题与根因

W188 `feed` 后仍出现 `HidD_GetFeature 失败`。逐项审计 W187/W188 的 `hw_isr` 发现：

1. **第二笔控制写地址写错**：TX 缓冲 `C0 41 C0 40` 放在 `HW+0x40..0x43`，
   但 phase0 把 TX 指针切到 `HW+0x44`，实际发出的是 `00 00` 而不是 `C0 40`。
   逐帧只发 `C0 41` 而从未清 `07:40.bit0`，传感器帧同步状态异常，返回数据不可靠。
2. **读突发与 Nuitfanee 参考不一致**：W187 把 9 字节 `16 FF×8` 改成了 7 字节 `16 00×6`，
   且 W185/W186 的 9 字节用的是 `16 00×8`；参考序列要求 Bank07 常驻下的
   `C0 41 → C0 40 → 16 FF×8` 9 字节全双工读。
3. **原厂读线程在有效数据出现后每帧竞争**：`0xE07EFBC` 只检查 `0x2300DF78`、`0x2300DF80`、
   `F377&0xF7==0xB7`、`F378!=1`；有效样本出现后它每帧进入 `spiw_xfer`，在硬件接管期间
   反复触发失败计数与硬恢复检查（`0xE086E10`），并与硬件 SPIM 状态机竞争。
4. **USB 尾部通知每帧调用 3 次**：`0xE075858/0xE075398` 位于所有 phase 共用的返回路径，
   每帧 3 个 END 都会调用，而原厂每帧只调用 1 次；有效运动开始真正产生 USB 报告后，
   额外的 PendSV 通知会放大调度压力。

## W189 改动

- **逐帧事务修正为**：`C0 41`（2B）→ `C0 40`（2B）→ `16 FF×8`（9B 全双工读）。
  - phase0 END：TX 指针 `HW+0x42`、长度 2；
  - phase1 END：TX 指针 `HW+0x44`、长度 9，RX 指针 `HW+0x50`、长度 9；
  - 完成校验 RXD/TXD AMOUNT = `0x0909`；数据门禁 `RX[2] & 0xF7 == 0xB7`；
  - 调用原厂解码 `0xE07EEE0(RX+1, 8)`。
- **抑制原厂读线程**：`arm_b` 置 `0x2300DF78=1`（原厂 poll 入口门禁），`stop`/`reinit`
  清零恢复；原厂读线程在 feed 期间直接跳过，不再调用 `spiw_xfer`/硬恢复。
- **USB 尾部通知只在一帧完成时调用一次**（phase2 完成后），phase0/phase1 不再调用。
- 保留 W188 的 TIMER130 暂停/恢复、SENSOR_READY 置位、`reinit`/`stop` 传感器恢复、
  DPPIC133/TIMER131 授权门禁与 `a3` 拒绝路径。
- 为腾出代码空间移除 `dbg` 调试页（page4）；`stats` 页保留（`frames/errors/last/RX`）。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W189-MOUSE-ONLY.exe`。
2. 若光标未恢复，先运行：
   ```text
   python Tools/w167_diag.py reinit --yes
   ```
3. 运行：
   ```text
   python Tools/w167_diag.py probe --yes
   python Tools/w167_diag.py feed --yes
   python Tools/w167_diag.py stats
   ```
   `feed` 返回 `a0` 后移动鼠标，观察光标是否正常移动、`stats` 中 `frames` 是否增长、
   `errors` 是否为 0、`RX(16B)` 前 9 字节是否以 `00 xx B7/BF ...` 形式出现。
4. 测试后运行 `python Tools/w167_diag.py stop` 恢复（停止硬件、清 DF78、重放原厂传感器配置）。

## 离线回归

`test189.py` 通过：普通运动 768、硬恢复 16、bench 忽略 1、硬件页 3、reinit 2、bench 6、
启动初始化 2、随机 RAM 回退 2、feed 3、真实解码+队列+原厂回调+USB 报告投递 4、同步失败 1；
192 项原厂配置事务与 stock 一致。
`W189.hex` SHA-256：`840283ef3bd0f7014e64e413863f0b78087f34a138423302afb9381ca95a9c10`；
`ORCUS-H20-W189-MOUSE-ONLY.exe` SHA-256：`34d80fee1f66de41906d496754d983a7a9635974240a49beea2f8aae12ef603d`。
