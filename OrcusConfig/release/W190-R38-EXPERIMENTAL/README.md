# ORCUS ZERO H20 W190 · 修复 TX 指针 4 字节对齐 + Bank0 运动读 + stop 顺序

基于 W189。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## W189 实机结果与根因

W189 实机：`probe` CH0/CH1/CH2；`feed` 返回 `a0`，`stats` 稳定 `mode=3 phase=2 mask=0x07 status=0x11
frames=640→61851 errors=0 last=0x00F00909`，但 **光标不动**，且 `stop` 响应超时。
`RX(16B): 350004F0 C9DBFC55 EF6D7519 37DF40D4` → `RX[0..8]=F0 04 00 35 55 FC DB C9 19`，
`RX[2]=0x00`，不满足 `Observation=B7/BF`，因此解码门禁从未通过，样本没有进入运动队列。

根因：

1. **EasyDMA TX 指针未 4 字节对齐**：W189 phase0 把 `TXD.PTR` 设为 `HW+0x42`（仅 2 字节对齐）。
   SPIM EasyDMA 要求 TXD.PTR 字对齐；`C0 40` 第二笔控制写未按预期发出，传感器 `07:40.bit0`
   未被清除，帧同步控制无效。
2. **Bank07 下 0x16 读未返回原厂运动格式**：ORCUS H20 传感器在 Bank07 读 0x16 得到
   `RX[2]=0x00`，而原厂解码只接受 `B7/BF`；原厂运动突发读实际工作在 Bank0（7 字节 `16 00×6`）。
3. **stop 超时**：W188 把 TIMER130 重启放在 `stop_b2`，发生在 `stop_c` 清 `DF78` 和原厂传感器配置
   重放 `0xE07F311` 之前；原厂读线程与重放竞争，导致 stop 卡住。

## W190 改动

逐帧 5 相（全部 TX 指针 4 字节对齐，Bank07 控制写 + Bank0 运动读）：

| phase | 触发 | 发送 | 长度 | 说明 |
|---|---|---|---:|---|
| 0 | CC0=32 (2 µs) | `C0 41` | 2 | 置 `07:40.bit0` |
| 1 | CC1=96 (6 µs) | `C0 40` | 2 | 清 `07:40.bit0` |
| 2 | CC4=752 (47 µs) | `FF 00` | 2 | 切回 Bank0 |
| 3 | CC3=900 (56.25 µs) | `16 00×6` | 7 | 原厂 Bank0 运动突发读；校验 `0x0707`、门禁 `RX[2]&0xF7==0xB7`、解码 `0xE07EEE0(RX+1,6)` |
| 4 | CC5=1400 (87.5 µs) | `FF 07` | 2 | 回到 Bank07 准备下一帧 |

- TX 缓冲布局：`+0x40=C0 41`、`+0x44=C0 40`、`+0x48=FF 00`、`+0x4C=16 00 00 00`、
  `+0x5C=FF 07`；RX 缓冲移至 `+0x54`（7 字节）。
- TIMER131 CC0/CC1/CC3/CC4/CC5 全部发布到 SPIM START 通道（CH0），取消 SUSPEND/RESUME 路由；
  CC2=2000 清计数保持 125 µs 帧周期；`C0 41→C0 40` 间隔保持 4 µs（Nuitfanee 参考）。
- 保留 DF78=1 抑制原厂 poll（stop/reinit 清零）、每帧仅一次 USB 尾部通知、SENSOR_READY 置位、
  TIMER130 暂停、`reinit`/`stop` 恢复。
- **TIMER130 重启移到原厂传感器配置重放完成之后**（`sensor_reinit` 末尾），修复 stop 超时。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W190-MOUSE-ONLY.exe`。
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
   `feed` 返回 `a0` 后移动鼠标，观察光标是否移动、`stats` 中 `frames` 增长、`errors=0`，
   `RX(16B)` 前 7 字节应为 `xx xx B7/BF ...`（`RX[2]` 为 B7/BF）。
4. 测试后运行 `python Tools/w167_diag.py stop`，应正常返回并恢复原厂路径。

## 离线回归

`test190.py` 通过：普通运动 768、硬恢复 16、bench 忽略 1、硬件页 3、reinit 2、bench 6、
启动初始化 2、随机 RAM 回退 2、feed 3、真实解码+队列+原厂回调+USB 报告投递 4、同步失败 1；
所有 phase 的 TXD.PTR 均校验 4 字节对齐；192 项原厂配置事务与 stock 一致。
`W190.hex` SHA-256：`b692c9c8891e2eed6fbf1690cef7d4ff23a1822469c764b96b4e8c4391f03028`；
`ORCUS-H20-W190-MOUSE-ONLY.exe` SHA-256：`9999d001375466a5ce6c74b913eb9b777cfd5f17286322c08b6c19ce523f6fc7`。
