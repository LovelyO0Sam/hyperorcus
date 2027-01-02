# ORCUS H20 8K 有线 W194 实验固件 · 恢复同步配置写入（第 1 步）

适用于 37B0:0042，原厂 0.0.1.9。只改鼠标 CPURAD。基于 W193：保留原厂 DMA 缓冲
TX `0x2FC0E800` / RX `0x2FC0E814`、TIMER131→DPPIC133→SPIM130 硬件触发、GPIO P0.07 软件片选、
7 字节 Bank0 运动读、DF78 抑制原厂 poll 和当前诊断页（page 4/5/6、snapshot/compare）。

## W194 改动（逐步恢复 SensorLock 的第 1 步）

- `arm_a` 在接管硬件前通过原厂 `WR 0xE06DABC` 写入同步配置表（`hw_sync_enter`）：
  - `FF 0D → 0D:48=FC`（关闭 MotionSync）
  - `FF 06 → 06:53=03、06:62=03、06:6D=8F、06:6E=70`
  - `FF 07 → 07:42=19`
  - `FF 00 → FF 07 → C0 40`（首帧准备，写 `07:40=0x40`）
  - `FF 00`（切回 Bank0，供原厂运动突发读使用）
  - 任一笔 WR 失败则 `feed` 返回 `a3`、状态码 `0x12`，不接管硬件。
- **逐帧仍只做原厂 Bank0 7 字节读**：TX `16 00×6`（`0x2FC0E800`）、RX `0x2FC0E814`；
  暂不发送逐帧 `C0 41 → C0 40`，也不在逐帧读前后切 Bank。
- `stop`/`reinit` 通过原厂 `0xE07F311` 配置重放恢复原厂传感器配置（与 W193 相同），
  TIMER130 在重放完成后重启。
- 诊断功能保留：`snapshot`/`compare`、GET page 4（原厂 END 快照）、page 5/6（SPIM/GPIO 寄存器）、
  `stats` 的 `frames/errors/decoded/feed_rx`。

## 预期结果

- `feed` 返回 `a0`，`feed_rx` 仍为 `RX[2]=B7/BF`（如 `FF A4 BF ...`），`decoded` 与 `frames` 同步增长。
- 移动鼠标光标应正常移动（若光标不动或 `feed_rx` 的 X/Y 恒为 0，请反馈实际 `feed_rx`）。
- `stop` 应正常返回 `mode=0`；若第一次 `feed` 因原厂 SPI 忙被拒（`a3`/`0x12`），重试一次或先 `reinit`。

## 实机采集

刷写有风险，请先准备备用鼠标和 Recovery。在发布目录运行（采集期间持续移动鼠标）：

~~~powershell
python.exe Tools/w167_diag.py snapshot
python.exe Tools/w167_diag.py compare --yes > W194-compare.json
~~~

若异常：

~~~powershell
python.exe Tools/w167_diag.py stop
python.exe Tools/w167_diag.py reinit --yes
~~~

## 下一步（W195）

在确认 W194 的 `decoded==frames` 且光标正常后，再加入逐帧 `C0 41 → C0 40`（Bank07 控制写）
及读前后的 `FF 00`/`FF 07` 切换，完成逐帧帧同步控制。

## 离线回归

`test194.py` 通过：diagnostics 5、factory_equal 192、`768/16/1/3/2/6/2/2/3/4/1`；
验证了同步配置写入内容、Bank0 读路径、真实解码/队列/回调/USB 报告投递、stop 触发原厂重放。

更新器 SHA-256 为 `798f63af84ba2ecdfebcdb15252c5eadc84a1a4bf13252ad9891daa98c1d3a6c`；`W194.hex` SHA-256：
`3c5a9134cd5bd15ad12d1c904ea6dd53ad8f9f11613013d1ae9969edc5dcdef3`。
完整文件哈希见 SHA256SUMS.txt。
