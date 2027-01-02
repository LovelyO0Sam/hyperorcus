# ORCUS ZERO H20 W191 · 隔离测试：不写传感器配置，仅硬件触发原厂 Bank0 7 字节运动读

基于 W190。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## W190 实机结果

W190 实机：第一次 `feed` 被拒（状态 0x12 同步写失败），第二次 `feed` 返回 `a0`，
`stats` 稳定 `mode=3 phase=0/1 mask=0x07 status=0x11 frames=605→71754 errors=0 last=0x00000707`，
`stop` 正常返回；但光标仍不动。
`RX(16B): C9D3EC00 EF6D755B 000007FF 4041B080` → `RX[0..6]=00 EC D3 C9 5B 75 6D`，
`RX[2]=0xD3`，仍不是 `B7/BF`，解码门禁仍未通过。

说明：Bank0 读本身已执行（RX[0]=0x00、AMOUNT=0x0707），但写入 Nuitfanee 同步配置后，
传感器 Bank0 的 `0x16` 运动突发返回的仍不是原厂运动格式。需要隔离：
**是同步配置写入改变了传感器输出，还是硬件触发/硬件片选读本身有问题。**

## W191 改动（隔离版）

- **arm_a 跳过 `hw_sync_enter`**：不写传感器 `0D:48/06:53/06:62/06:6D/06:6E/07:42/07:40`，
  不切 Bank07，传感器保持原厂配置与 Bank0。
- **单相硬件读**：`arm_b` 仅配置 TX=`16 00×6`（`HW+0x40`，7 字节）、RX=`HW+0x54`（7 字节），
  只把 TIMER131 CC0=32 发布到 SPIM START（CH0）；CC2=2000 清计数保持 125 µs。
- 每次 END：校验 `RXD/TXD=0x0707`、门禁 `RX[2]&0xF7==0xB7`、调用原厂解码
  `0xE07EEE0(RX+1,6)`；随后重置下一帧 TX/RX，帧计数+1，每帧一次 USB 尾部通知。
- 保留：DF78=1 抑制原厂 poll（stop/reinit 清零）、TIMER130 暂停、
  TIMER130 在原厂配置重放完成后重启（修复 stop 超时）、`reinit`/`stop` 恢复。

## 预期结果

- 若 `RX[2]` 变为 `B7/BF` 且移动鼠标光标正常：说明硬件触发/硬件片选/7 字节 Bank0 读链路正常，
  问题出在同步配置写入；下一步再在 Bank0 读取前后安全加入 07:40/07:42 控制。
- 若 `RX[2]` 仍非 `B7/BF`：说明硬件片选或硬件触发 SPI 时序与原厂软件片选读不一致，
  下一步改用 GPIO 软件片选（与 stock 一致）配合定时器触发。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W191-MOUSE-ONLY.exe`。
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
   移动鼠标，观察光标是否移动、`stats` 的 `frames/errors/RX(16B)`。
4. 测完运行 `python Tools/w167_diag.py stop`。

## 离线回归

`test191.py` 通过：普通运动 768、硬恢复 16、bench 忽略 1、硬件页 3、reinit 2、bench 6、
启动初始化 2、随机 RAM 回退 2、feed 3、真实解码+队列+原厂回调+USB 报告投递 4、同步隔离 1；
192 项原厂配置事务与 stock 一致。
`W191.hex` SHA-256：`4711da4b702b6a4395d813532b74fd6b5f93389b3d4600ba76abc891bce53f59`；
`ORCUS-H20-W191-MOUSE-ONLY.exe` SHA-256：`442d1f09bed2f7b3426d06e925bc198ef0592450e874e263f1c195341de32509`。
