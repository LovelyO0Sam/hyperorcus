# ORCUS ZERO H20 W178 · 已授权设备上的硬件 FrameSync feed 实机验证固件

基于 W170，修复了同步配置握手的原厂读寄存器调用约定错误，并移除未使用的 arm 命令以腾出代码空间。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。
schema `0x0166`。

## 前置状态（W177 已实机确认）

- DPPIC133 授权已通过 W177 写入真实空槽条目 158/159/160 并生效：
  - 条目 158：`0x5F9A0680 / 0x00030100`（CH0）
  - 条目 159：`0x5F9A0684 / 0x00030100`（CH1）
  - 条目 160：`0x5F9A0688 / 0x00030100`（CH2）
- `probe` 显示可置位通道 `CH0 CH1 CH2`（CHENSET 后 CHEN=0x07）。
- 旧条目 174..176 已在 `grant3` 清理回 `FF`。
- 因此 W170 的硬件路由前提（>=3 个 DPPIC133 通道）现已满足，本版用于实机验证
  Nuitfanee 同步配置握手、8 MHz 硬件触发读取与样本投递。

## W178 修复（相对 W170）

- **同步配置握手读回崩溃**：原厂读函数 `0x0E06DB2C` 的签名是 `RD(reg, out_ptr)`，会把读到的一字节写入 `r1` 指向的内存并返回 1/0；W170 误把 `r1` 当返回值，`r1` 为非法地址，调用触发总线故障，鼠标重置/掉线，表现为 `feed` 时 `HidD_GetFeature 失败`。W178 改为把快照槽地址 `0x23024000+slot` 作为 `out_ptr` 传入，并检查 WR/RD 返回值；同步配置任一步失败则 `feed` 返回 `a3`、状态码 `0x12`，不接管硬件。
- **栈 8 字节对齐**：调用原厂 WR/RD 时若 SP 仅 4 字节对齐，原厂内核等待函数 `0xE07D7B8` 的 `STRD [sp]` 可能触发对齐故障；W178 把 `arm_a`/`arm_a2`/`arm_b`/`stop_*` 的 push/pop 改为偶数寄存器（`{r3-r7,lr}`），保证调用 WR/RD 时 SP 8 字节对齐，并在离线测试的 WR/RD 桩里加入 `SP%8==0` 断言。
- **GPIO 片选极性**：GPIO `OUTSET` 在 `+0x004`、`OUTCLR` 在 `+0x008`；原代码把 `+0x008` 当高电平，实际把 P0.07 拉低。W178 在接管硬件片选前与 `stop` 断开后都写 `OUTSET(+0x004)=0x80`，保持片选高电平。
- 移除未使用的 `arm` 命令（仅保留 `feed`/`stop`/`probe`/`snapshot`/`stats`），为上述检查腾出空间。

## W178 功能

- `probe`：DPPIC133 CHEN 自恢复探测（应显示 CH0 CH1 CH2）。
- `snapshot`：读取 DPPIC133/TIMER131/SPIM130/PSEL/GPIO 当前状态。
- `feed`：执行同步配置握手（保存并写 `00:40/07:40/07:42/06:53/06:62/06:6D/06:6E/0D:48`，
  写 `0D:48=FC`、`06:53=03`、`06:62=03`、`06:6D=8F`、`06:6E=70`、`07:42=19`，切 Bank07），
  然后接管 TIMER131+DPPIC133+SPIM130 硬件片选 P0.07，执行逐帧
  `C0 41 → C0 40 → 16+FF×8` 9 字节读；每次读完成校验 TX/RX AMOUNT=9 后调用原厂运动解码
  `0xE07EEE1(rx+1,8)` 进入运动队列。`arm` 只记录样本不投递。
- `stop`：停止 TIMER131、清 DPPI、恢复 SPIM130 原厂配置与 `PSEL.CSN=0xFFFFFFFF`，
  恢复传感器同步配置快照并回到 Bank00。
- 保留 W168 启动状态初始化（魔数 `0x57313637`）与 SPI 硬恢复（64 次失败机会）。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W178-MOUSE-ONLY.exe`。
2. 确认授权仍在：
   ```text
   python Tools/w167_diag.py probe --yes
   ```
   预期：`可置位通道: CH0 CH1 CH2`。
3. 记录基线（可选）：
   ```text
   python Tools/w167_diag.py snapshot
   ```
4. 启动硬件 feed（会写传感器同步配置并接管 SPI/定时器）：
   ```text
   python Tools/w167_diag.py feed --yes
   ```
   命令会打印返回结果与 stats（mode=3、frames/errors、endpoints 等）。随后移动鼠标并观察光标：
   - 若光标正常移动且 stats.frames 持续增长：硬件读样本已成功进入运动队列。
   - 若光标不动、停帧或异常：运行 `stop`；若仍不恢复则拔掉 USB 重新插上（断电重启）。
5. 结束测试并恢复原厂：
   ```text
   python Tools/w167_diag.py stop
   ```
   再运行 `snapshot` 或正常使用鼠标确认已回到原厂行为。

## 风险与限制

- `feed` 会写传感器寄存器 `0D:48/06:53/06:62/06:6D/06:6E/07:42` 并保持 Bank07；`stop` 会按快照恢复并回 Bank00。
  若固件异常或断电，重新上电后传感器恢复原厂默认配置（Bank00）。
- 硬件读取期间可能停帧；本固件含 SPI 硬恢复（64 次失败机会），必要时 `stop` 或断电恢复。
- 本版尚未做逻辑分析仪/光学曝光相位验证；它验证的是硬件触发读能否驱动运动报告与同步配置握手是否被传感器接受，
  仍不等同于已证明的逐帧曝光锁定。
- 接收器硬件 SOF/RF 共时基闭环仍未生成刷写包（见 RECEIVER-HW-SENSORLOCK.md）。

## 离线回归

`test178.py` 通过：普通运动 768、硬恢复 16、bench 忽略 1、硬件页 5、bench 6、启动初始化 2、
随机 RAM 回退 2、feed 3、同步写失败拒绝 1；含同步配置写入/恢复断言（RD 桩按真实指针语义实现，
并校验 WR/RD 调用时 SP 8 字节对齐、GPIO 片选使用 OUTSET +0x004）。
`W178.hex` SHA-256：`474fb6a57ba71042da2989791bc840dfe155f1fc8f7d9cd0d8610c675519bf62`；
`ORCUS-H20-W178-MOUSE-ONLY.exe` SHA-256：`__EXE_SHA__`。
