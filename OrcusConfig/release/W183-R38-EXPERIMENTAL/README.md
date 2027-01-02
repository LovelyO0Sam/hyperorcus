# ORCUS ZERO H20 W183 · 补齐 hw_isr 的 USB 报告通知（修复 feed 样本入队但光标不动）

基于 W182。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## 实机结果（W182）

- `reinit --yes` 可恢复光标；`stop`/`reinit` 后光标正常。
- `feed` 返回 `a0`，stats `mode=3 errors=0 frames` 持续增长（125k→209k），`last=0x00B00909`
  → 硬件触发 SPI 读取正常、样本解码前的 SENSOR_READY 门禁已修复；但光标仍不动。

## 根因（本次）

原厂 IRQ421 处理在返回前会调用：
- `0xE075858`：清理/通知辅助；
- `0xE075398`：比较运动队列指针（`0x2300DE38+0x18` 与 `+0x08`），有数据时置位 USB IN 事件位
  `0x10000000`，通知 USB 端点发送报告。

W182 的 `hw_isr` 绕过了原厂 IRQ421 处理，未调用这两个函数，导致解码后的运动样本虽然进入队列，
但 USB 从未被通知取走 → 光标不动。

## W183 改动

- `hw_isr` 返回前（`hw_isr_ret`）补上 `bl 0xE075858` 与 `bl 0xE075398`，与原厂 IRQ421 末尾一致。
- 保留 W182 全部修复：解码前置 `SENSOR_READY=1`；`reinit`（强制 Bank0 + 原厂 `0xE07F310`
  传感器配置重放）；`stop` 自动执行该恢复；GET 诊断页无 active 门禁；诊断工具解析 `a3`。
- 功能命令：`probe`、`stats`、`feed`、`stop`、`reinit`。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W183-MOUSE-ONLY.exe`。
2. 若当前光标仍未恢复，先运行：
   ```text
   python Tools/w167_diag.py reinit --yes
   ```
   移动鼠标确认光标正常。
3. 运行：
   ```text
   python Tools/w167_diag.py probe --yes
   python Tools/w167_diag.py feed --yes
   ```
   `feed` 返回 `a0` 后查看自动打印的 stats（应 `mode=3`、`frames` 增长、`errors=0`），
   同时移动鼠标，确认光标是否随硬件读取移动。
4. 测试中可运行 `python Tools/w167_diag.py stats` 查看计数。
5. 结束后运行：
   ```text
   python Tools/w167_diag.py stop
   ```
   `stop` 会停硬件并自动重放原厂传感器配置，光标应恢复；若异常再运行 `reinit --yes`。

## 离线回归

`test183.py` 通过：普通运动 768、硬恢复 16、bench 忽略 1、硬件页 3、reinit 2、bench 6、启动初始化 2、
随机 RAM 回退 2、feed 3、同步写失败拒绝 1；192 项原厂配置事务与 stock 一致。
`W183.hex` SHA-256：`612db09bda392fd2e3787d2d886696710f3e2fa7dcaddc8f8899fd39cd06a6e0`；
`ORCUS-H20-W183-MOUSE-ONLY.exe` SHA-256：`da9deba97f9e8e4152f8a6ef48c6766df3e2dbbee7251b7f4a3c79b3b9eada6a`。
