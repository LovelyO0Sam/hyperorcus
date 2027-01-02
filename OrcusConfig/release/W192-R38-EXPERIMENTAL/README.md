# ORCUS ZERO H20 W192 · GPIO 软件片选 + 硬件定时触发原厂 Bank0 7 字节运动读

基于 W191。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## W191 实机结果与结论

W191 实机（不写传感器配置、纯硬件触发、硬件片选 PSEL.CSN=7）：
`feed a0`、`stats` 稳定 `frames=650→67271 errors=0 last=0x00100707`、`stop` 正常；
但 `RX=C9D9EC10 EF6D75D9 000007FF 0041B094` → `RX[0..6]=10 EC D9 C9 D9 75 6D`，
`RX[2]=0xD9`，仍不是 `B7/BF`。

结论：传感器配置写入不是根因；问题在 **SPIM 硬件片选 PSEL.CSN=7 路径**。
原厂始终使用 `PSEL.CSN=0xFFFFFFFF`（断开）+ GPIO P0.07 软件片选：读前拉低、END 后拉高。
硬件片选下 P0.07 未被正确驱动/时序不同，传感器未正常选中，MISO 采到无效数据。

## W192 改动

- **恢复原厂软件片选**：`arm_a2` 不再把 `PSEL.CSN` 设为 7，保持 `0xFFFFFFFF`；
  GPIO P0.07 由软件控制：
  - `arm_b` 启动 TIMER131 前写 `GPIO OUTCLR P0.07`（片选拉低）；
  - SPIM END 中断入口立即写 `GPIO OUTSET P0.07`（拉高）；
  - 解码/重置完成后延时约 0.5 µs，再写 `GPIO OUTCLR P0.07` 为下一帧做准备；
  - `stop` 恢复 P0.07 高电平。
- 保留 W191 隔离设置：不写传感器同步配置、传感器保持原厂 Bank0、单相硬件触发
  TX=`16 00×6`（`HW+0x40`）/ RX=`HW+0x54` 7 字节、CC0=32 触发 SPIM START、CC2=2000；
  END 校验 `0x0707`、门禁 `RX[2]&0xF7==0xB7`、解码 `0xE07EEE0(RX+1,6)`；
  DF78=1 抑制原厂 poll、TIMER130 暂停并在重放后重启、每帧一次 USB 尾部通知。

## 预期结果

`RX[2]` 应变为 `B7/BF`，移动鼠标光标正常，`stop` 正常恢复。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W192-MOUSE-ONLY.exe`。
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

`test192.py` 通过：普通运动 768、硬恢复 16、bench 忽略 1、硬件页 3、reinit 2、bench 6、
启动初始化 2、随机 RAM 回退 2、feed 3、真实解码+队列+原厂回调+USB 报告投递 4、同步隔离 1；
192 项原厂配置事务与 stock 一致。
`W192.hex` SHA-256：`e2eb89f2677a525438d3e6a320f2e13b9e507b1230e3404fd362bf82b81628e0`；
`ORCUS-H20-W192-MOUSE-ONLY.exe` SHA-256：`9947b886b7f12688db569844790c256acb2f1654ecb664331d07d8c4b3182898`。
