# ORCUS ZERO H20 W187 · 7 字节原厂运动突发读 + 数据有效性门禁

基于 W186。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## W186 原始读结果

- W186（禁用解码）稳定运行：`feed a0`、`frames` 持续增长、`errors=0`；证明硬件触发/ISR/SPI 链路稳定。
- 原始 RX 9 字节：`F0 44 C4 31 10 EC D3 C9 D9` → 解码数据 `data[1]=0xC4`，而原厂运动处理要求
  `data[1]&0xF7 == 0xB7`（即 0xB7/0xBF）；说明 9 字节读（`16+FF×8`）与 ORCUS 原厂运动突发格式不一致。

## W187 改动

- 按原厂 `spiw_xfer(0x16, 6)` 改为 **7 字节突发读**：TX `16 00×6`，TX/RX MAXCNT=7，完成校验
  `RX.AMOUNT|TX.AMOUNT<<8 == 0x0707`，解码调用参数 `r1=6`。
- 在 `hw_isr` 调用 `0xE07EEE1` 前增加数据门禁：仅当 `RX[2] & 0xF7 == 0xB7`（即解码的 `data[1]` 为
  0xB7/0xBF）才调用原厂解码；无效数据只计数不调用，避免 W185 那样在数据非法时进入运动处理链崩溃。
- 保留 `dbg` 调试页/解码计数、USB 通知调用、`SENSOR_READY` 置位、`reinit`/`stop` 传感器恢复。
- 两写 `C0 41 → C0 40` 仍保留（Nuitfanee 逐帧控制）。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W187-MOUSE-ONLY.exe`。
2. 若光标未恢复，先 `python Tools/w167_diag.py reinit --yes`。
3. 运行：
   ```text
   python Tools/w167_diag.py probe --yes
   python Tools/w167_diag.py feed --yes
   python Tools/w167_diag.py dbg
   python Tools/w167_diag.py stats
   ```
   移动鼠标，观察光标是否移动；`dbg` 中 `解码调用计数` 若增长说明新读法数据有效并已送入解码，
   `stats` 的 `RX:` 应显示 7 字节响应（含 `data[1]` = B7/BF）。
4. 运行 `python Tools/w167_diag.py stop` 恢复。

## 离线回归

`test187.py` 通过：768/16/1/3/2/6/2/2/3/1；192 项原厂配置事务与 stock 一致。
`W187.hex` SHA-256：`98f617ce8ae1e1ffc6625894c162aec205c161e9b292162c24faf9b960781e8a`；
`ORCUS-H20-W187-MOUSE-ONLY.exe` SHA-256：`8475b32ec0692836bd132718311b69175bb53607f81b320c26ebfaf71040eb83`。
