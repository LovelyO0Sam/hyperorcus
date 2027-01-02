# ORCUS ZERO H20 W182 · 恢复光标 + 修复 feed 样本投递（SENSOR_READY 门禁 + 传感器重放）

基于 W181。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## 实机结果（W181）

- `feed` 返回 `a0`，stats 显示 `mode=3, phase=1, mask=0x07, errors=0, frames` 持续增长
  （89k+），`last=0x00F00909`（TX/RX AMOUNT 均为 9，RX byte0=0xF0）→ 8MHz 硬件触发 SPI 读取已工作。
- 但光标不动，且 `stop` + 断电重启后光标仍不动。根因：
  1. 原厂运动解码函数 `0xE07EEE0` 开头检查 `SENSOR_READY`（`0x2300f382`），接管 SPI 后原厂
     传感器线程将该标志清 0，解码直接返回，样本从未进入运动队列。
  2. `stop` 的同步快照恢复若遇 SPI 忙会失败；传感器停在 Bank07 时，原厂初始化/断电（电池供电）
     不会先切回 Bank0，导致 `WR(0x3A,0x5A)` 复位命令写到错误 Bank，鼠标光标一直不恢复。

## W182 改动

- `hw_isr` 在调用原厂运动解码 `0xE07EEE1` 前把 `0x2300f382` 置 1，使解码正常执行并把 8 字节
  样本推入原厂运动队列（USB 报告线程随即可发送）。
- 新增 `reinit` 命令（SET magic 0x7f5f）：停止硬件 → 清除 SPI 占用 → 重试 `WR(0x7F,0)` 强制
  切回传感器 Bank0 → 调用原厂传感器配置重放 `0xE07F310`（内部会 `WR(0x3A,0x5A)` 复位并按
  原厂 RAM 设置完整重配，置 `SENSOR_READY=1`）。
- `stop` 现在在停止硬件后也执行同一套传感器重放，确保每次 `feed` 后传感器都回到原厂 Bank0/配置。
- 为腾出代码空间移除 `snapshot` 页/命令；保留 `probe`、`stats`、`feed`、`stop`、`reinit`。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W182-MOUSE-ONLY.exe`。
2. **先恢复光标**：
   ```text
   python Tools/w167_diag.py reinit --yes
   ```
   等待返回 `a0` 后移动鼠标，确认光标恢复（若仍不动可再运行一次 `reinit`；必要时插拔 USB 后再运行）。
3. 运行：
   ```text
   python Tools/w167_diag.py probe --yes
   python Tools/w167_diag.py feed --yes
   ```
   - `feed` 返回 `a0` 后会自动打印 stats：应看到 `mode=3`、`frames` 持续增长、`errors=0`。
   - 同时移动鼠标，观察光标是否正常移动（这是关键验证）。
4. 测试中可随时 `python Tools/w167_diag.py stats` 查看计数。
5. 测试后运行：
   ```text
   python Tools/w167_diag.py stop
   ```
   `stop` 会停止硬件并自动重放原厂传感器配置，光标应恢复原厂行为；若异常再运行 `reinit --yes`。

## 风险

若 `feed` 期间硬件读取异常，`stop`/`reinit` 会重放原厂配置恢复；仍异常可插拔 USB 或重新刷写。
PERIPHCONF 条目 158..161（DPPIC133 CH0/1/2 与 TIMER131 权限）已持久化，不受影响。

## 离线回归

`test182.py` 通过：普通运动 768、硬恢复 16、bench 忽略 1、硬件页 3、reinit 2、bench 6、启动初始化 2、
随机 RAM 回退 2、feed 3、同步写失败拒绝 1；192 项原厂配置事务与 stock 一致。
`W182.hex` SHA-256：`ff75b0a70a06eb0cc54c2315c80b6b5a83fe8b14b159d22b7ac3c8768e74a6a1`；
`ORCUS-H20-W182-MOUSE-ONLY.exe` SHA-256：`2a23ee604a93a9c985f23e9fa286599e5c117a6de5067538764726eba6501f49`。
