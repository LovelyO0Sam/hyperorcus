# ORCUS ZERO H20 W186 · 原始硬件读隔离测试（暂不调用原厂解码）

基于 W185（TX 已改为 `16 00×8`）。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## 背景

W185 把 TX 哑字节改为 0x00 后，首次 `feed` 出现 `HidD_GetFeature 失败`（固件疑似在样本进入原厂解码/
运动处理链后崩溃）。W186 在 `hw_isr` 中**跳过 `0xE07EEE1` 解码调用**（保留完整硬件触发、SPI 读、
计数与 USB 通知调用），用于判断：
- 若 W186 `feed` 能正常返回 `a0`、stats 稳定增长、鼠标在线：说明硬件/SPI/ISR 正常，崩溃在
  原厂解码/运动处理链，需要改用安全的样本投递方式。
- 若 W186 仍掉线：说明问题在硬件触发/ISR 本身，与解码无关。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W186-MOUSE-ONLY.exe`。
2. 若光标未恢复，先运行 `python Tools/w167_diag.py reinit --yes`。
3. 运行：
   ```text
   python Tools/w167_diag.py probe --yes
   python Tools/w167_diag.py feed --yes
   python Tools/w167_diag.py dbg
   python Tools/w167_diag.py stats
   ```
   把 `feed`/`dbg`/`stats` 全部输出发回（重点看 `RX:` 16 字节，以及 feed 是否还出现
   `HidD_GetFeature 失败`）。
4. 运行 `python Tools/w167_diag.py stop` 恢复。

## 离线回归

`test186.py` 通过（raw 模式不调用解码，feed 计数/阶段/恢复断言通过）；192 项原厂事务一致。
`W186.hex` SHA-256：`a76f9d26e869ee74ad81f4b52b233f1877bfce1e96d6cc59e760ebb29a7e7655`；
`ORCUS-H20-W186-MOUSE-ONLY.exe` SHA-256：`54edce68ca3aaa9293d4ee3ea00605dd05fe9f9e2a68a68347dcdae7937e771f`。
