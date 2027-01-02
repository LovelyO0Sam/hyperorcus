# ORCUS ZERO H20 W184 · feed 运行态调试页（定位光标不动）

基于 W183。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。
新增 `dbg` 页（GET magic 0x7f54）与解码调用计数，用于在 `feed` 运行期间直接读取运动队列/门禁变量。

## 背景

W183 实机：`feed` 返回 `a0`，stats `mode=3 errors=0 frames` 持续增长、`last=0x00B00202/0x00B00909`，
但光标仍不动。已确认硬件 SPI 读取与 `SENSOR_READY` 置位、USB 通知调用均已执行，需要直接查看
原厂解码函数 `0xE07EEE0` 的入口条件与队列状态。

## W184 新增 `dbg` 页（GET magic 0x7f54）

返回 12 个字：
- w0..w6：`0x2300DE70` 队列/工作项偏移 `+08,+0C,+10,+14,+18,+1C,+20`
- w7：解码调用计数（`0x23024034`，每次 `hw_isr` 调用 `0xE07EEE1` 前 +1）
- w8：`0x2300DF70`（解码入口门禁，0 则直接返回）
- w9：`0x2300DF7C`
- w10：`0x2300F382` / `F377` / `F378` / `F380` 四个字节打包
- w11：`0x2300DE38` 的 `(+8) XOR (+18)`（非 0 表示 USB 队列有待发数据）

## 操作步骤（关键：feed 后不要 stop，直接运行 dbg）

1. 刷入 `Mouse/ORCUS-H20-W184-MOUSE-ONLY.exe`。
2. 若光标未恢复，先 `python Tools/w167_diag.py reinit --yes`。
3. 运行：
   ```text
   python Tools/w167_diag.py probe --yes
   python Tools/w167_diag.py feed --yes
   python Tools/w167_diag.py dbg
   python Tools/w167_diag.py dbg
   ```
   把两次 `dbg` 输出和 `stats` 发回（`dbg` 可在 feed 运行期间多次读取，看计数/队列是否变化）。
4. 再运行 `python Tools/w167_diag.py stop` 恢复。

## 离线回归

`test184.py` 通过：768/16/1/3/2/6/2/2/3/1；192 项原厂配置事务与 stock 一致。
`W184.hex` SHA-256：`0dcee29d1905adb3cfb13bf10720f5864efd65b5476eb0c0b6105e556500719f`；
`ORCUS-H20-W184-MOUSE-ONLY.exe` SHA-256：`c5b3693f9bf82000767db936310c865d3f278f350c93d9dfb989782fa6f4caf6`。
