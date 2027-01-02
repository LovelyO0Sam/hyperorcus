# ORCUS ZERO H20 W188 · feed 期间暂停原厂 TIMER130 读定时器

基于 W187。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## 背景

W187 改为原厂 7 字节运动突发读并加数据有效性门禁后，实机 `feed` 超时、`dbg`/`stats` 也无响应：
说明 7 字节读返回了有效数据（通过 `RX[2]&0xF7==0xB7` 门禁），调用原厂解码后设备进入异常/卡死。
最可能原因是：接管 SPIM 后原厂传感器读线程仍在运行（TIMER130 读定时器持续触发），与原厂运动
处理共享状态/队列产生竞争，导致运动处理崩溃后队列满、解码在 ISR 中重试死循环。

## W188 改动

- `arm_b` 启动 TIMER131 前先停止原厂读定时器 TIMER130（`0x5F9A2000 TASKS_STOP=1`），避免原厂
  传感器读线程在硬件接管期间并发访问运动处理状态。
- `stop_b2` 恢复原厂 SPIM 配置后重新启动 TIMER130（`TASKS_START=1`），恢复原厂读节奏。
- 保留 W187 的 7 字节运动突发读、数据有效性门禁、`dbg` 页、USB 通知、`SENSOR_READY`、`reinit`/`stop` 恢复。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W188-MOUSE-ONLY.exe`。
2. 若光标未恢复，先 `python Tools/w167_diag.py reinit --yes`。
3. 运行：
   ```text
   python Tools/w167_diag.py probe --yes
   python Tools/w167_diag.py feed --yes
   python Tools/w167_diag.py dbg
   python Tools/w167_diag.py stats
   ```
   观察 feed 是否返回 `a0`、光标是否移动、`dbg` 解码计数是否增长。
4. 测试后 `python Tools/w167_diag.py stop` 恢复（会重启 TIMER130 并重放原厂传感器配置）。

## 离线回归

`test188.py` 通过：768/16/1/3/2/6/2/2/3/1；192 项原厂配置事务与 stock 一致。
`W188.hex` SHA-256：`c90045d23aee2359a3499b3ba5dee70dce9383236b4215623e8b2a3e15097bed`；
`ORCUS-H20-W188-MOUSE-ONLY.exe` SHA-256：`ae110530edc6db55943dc1b5a5098e0bef8e902846ce5d72496780ac316c4783`。
