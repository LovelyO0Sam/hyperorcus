# ORCUS ZERO H20 W185 · 修复硬件读 TX 哑字节（0xFF→0x00），使解码数据合法

基于 W184。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## W184 调试结论（实机）

- `dbg`：解码调用计数 17258→28203（每帧都在调用解码）；`df70=0x0E072D65` 非零；
  `f382=1`；运动队列 `0x2300DE70` 的 `+18==+1C`、`+20=0`（消费线程在运行并立即取走消息）；
  `de38(+8 XOR +18)=0`（USB 队列无待发数据）。
- 说明硬件触发/解码调用/队列通路本身正常，问题在**读回的传感器数据不合法**：
  原厂 SPI 读 `spiw_xfer(0x16, 8)` 发送缓冲是 `0x16 + 8 个 0x00`，而 W184 硬件 TX 缓冲写的是
  `0x16 + 8 个 0xFF`。在传感器协议中 `0xFF` 是写 Bank 选择命令（reg 0x7F），连续 8 个 `0xFF`
  会打乱传感器 Bank/状态，返回数据不符合解码预期（`data[1]` 不是 0xB7/0xBF），样本被丢弃。

## W185 改动

- 硬件读 TX 缓冲 `HW+0x48` 改为 `0x00000016`，`HW+0x4C` 改为 `0`（即 `16 00×8`，与原厂一致）；
  两写 `C0 41 → C0 40` 与 9 字节读结构保持不变。
- 保留 W184 调试页 `dbg` 与解码计数、W183 的 USB 通知调用、W182 的 SENSOR_READY/reinit/stop 恢复、
  W181 的诊断无 active 门禁与 a3 解析。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W185-MOUSE-ONLY.exe`。
2. 若光标未恢复，先运行：
   ```text
   python Tools/w167_diag.py reinit --yes
   ```
3. 运行：
   ```text
   python Tools/w167_diag.py probe --yes
   python Tools/w167_diag.py feed --yes
   ```
   `feed` 返回 `a0` 后移动鼠标，观察光标是否正常移动及 stats（`mode=3`、`frames` 增长、`errors=0`）。
   可再运行 `python Tools/w167_diag.py dbg` 查看 `flags`（`f377` 应接近 0xB7/0xBF）与队列计数。
4. 测试后运行 `python Tools/w167_diag.py stop`（会自动重放原厂传感器配置）；若异常再 `reinit --yes`。

## 离线回归

`test185.py` 通过：768/16/1/3/2/6/2/2/3/1；192 项原厂配置事务与 stock 一致。
`W185.hex` SHA-256：`db9d5c21b06d5878c9a3db2f677f8ae2b1e4f9e16eca8aa206b24e8c5ed1810b`；
`ORCUS-H20-W185-MOUSE-ONLY.exe` SHA-256：`ea68dfc7f979c31f903dfe2b89bc81d5d37874ac7d19fa3368a8b65dbe2e2611`。
