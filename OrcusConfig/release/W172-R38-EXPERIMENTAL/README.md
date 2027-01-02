# ORCUS ZERO H20 W172 · DPPIC133 三阶段 PERIPHCONF 授权写入器

基于 W171。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema 保持 `0x0166`。
本版是**授权专用实验固件**：不运行硬件 FrameSync/feed，只提供 `probe` 与三阶段
`grant1/grant2/grant3`，用于向本机 MRAM_11 PERIPHCONF 追加 DPPIC133 CH0/CH1/CH2 授权。

## 为什么需要这一版

W171 实机只读结果已确认：

- UICR PERIPHCONF：`enable=0xFFFFFFFF address=0x0E1FF800 max=0x100`
- IronSide `0x1602000E`（22.2.0+14）
- 原厂前 174 项表 FNV-1a = `0xB6C86AD5`
- 槽位 174..177 全为 `0xFFFFFFFF`（空）
- `probe`：CHENSET 置位前后 CHEN 均为 `0x00`，没有任何 DPPIC133 通道授权

HyperDrako 在同版本 IronSide 22.2.0+14 上已实机证明：PERIPHCONF 位于普通 MRAM_11，
追加 `{0x5F9A0680, 0x00030100}` 后重启，DPPIC133 CH0 即可置位；被 IronSide 拒绝的条目
会导致启动错误、鼠标离线，但可通过 SWD（AP0 + DEBUGWAIT）写回整行 `FF` 恢复。
ORCUS 的表在 `0x0E1FF800`（不是 HyperDrako 的 `0x0E1FE000`），但 FNV、槽位、IronSide
版本与条目格式已逐项匹配。

## 本版改动

- 移除 W170/W171 的 `arm/feed/stop`、snapshot/stats 页面，腾出空间给授权写入器。
- `probe` 页（GET magic `0x7f52`）：CHENSET/CHENCLR 自恢复探测，返回可置位通道位图，
  并在 word3 返回最近一次授权状态码（保存在 `0x23024003`）。
- 三阶段写入（SET magic `0x7f5b/0x7f5c/0x7f5d` → page 11/12/13）：
  - 门禁（任何一项不符都拒绝且不写）：活动状态标志、UICR `0x0FFF8068=0xFFFFFFFF`、
    `0x0FFF806C=0x0E1FF800`、`0x0FFF8070=0x100`、启动报告 `0x4D69546F/0x1602000E`、
    前 174 项 FNV-1a = `0xB6C86AD5`。
  - `grant1`：要求槽位 174..177 全 `FF`，写 16 字节整行 `0x0E1FFD70`：
    `{CH0,0x00030100,FF,FF}`，`dsb` 后回读校验，状态码 `0x21`。
  - `grant2`：要求槽位 = `{CH0,VAL,FF,FF,FF,FF}`，重写整行 `0x0E1FFD70`：
    `{CH0,VAL,CH1,VAL}`，回读校验，状态码 `0x22`。
  - `grant3`：要求槽位 = `{CH0,VAL,CH1,VAL,FF,FF}`，写整行 `0x0E1FFD80`：
    `{CH2,VAL,FF,FF}`，回读校验，状态码 `0x23`。
  - 任一回读失败：把对应 16 字节行整行写回 `FF` 回滚，状态码 `6`。
  - 槽位顺序/内容不符：不写，状态码 `5`。
- 保留 W168 启动初始化（`0x23024000` 清状态并写魔数 `0x57313637`）、SPI 硬恢复
  （阈值 64）、普通运动路径与队列补丁。
- 注意 MRAM_11 按 16 字节行整体提交，必须写满一行的 4 个字才生效；本版每次写入/回滚
  都覆盖整行 4 字，离线测试也加入了整行覆盖断言。

## 操作步骤（每阶段之间必须断电重启）

> 刷写前确认唯一目标、稳定供电，不要中途断开。每次 `grant*` 成功后必须**拔线断电再插回**，
> 让 IronSide 在下次启动时应用 PERIPHCONF；重启前 `probe` 仍显示旧通道，属正常。

1. 刷入 `Mouse/ORCUS-H20-W172-MOUSE-ONLY.exe`（仅鼠标）。
2. 初始探测：
   ```text
   python Tools/w167_diag.py probe --yes
   ```
   预期：可置位通道 = 无，最近授权状态码 = 0x00。
3. 授予 CH0：
   ```text
   python Tools/w167_diag.py grant1 --yes
   ```
   预期固件返回 `a0`；若返回 `a3`，再运行 `probe` 读取最近授权状态码：
   - `1` 活动状态不符、`2` UICR 不符、`3` IronSide 版本不符、`4` FNV 不符、`5` 槽位不符 → 停止并回报，不要继续。
   - `6` 回读失败已整行回滚 → 停止并回报。
   成功后**断电重启**，运行 `probe --yes`：预期可置位通道出现 `CH0`，状态码 `0x21`。
4. 授予 CH1：`grant2 --yes` → 断电重启 → `probe --yes`：预期 `CH0 CH1`，状态码 `0x22`。
5. 授予 CH2：`grant3 --yes` → 断电重启 → `probe --yes`：预期 `CH0 CH1 CH2`，状态码 `0x23`。

三阶段都确认后，下一版固件会在此基础上恢复 W170/W171 的同步握手、8 MHz 硬件触发与
`feed` 样本投递，实机验证硬件 SensorLock。

## 风险与回退

- 本版会写芯片启动配置（PERIPHCONF）。若新条目被 IronSide 拒绝，鼠标将不枚举（启动错误）；
  恢复需要 SWD 调试器（AP0 + DEBUGWAIT，把条目所在 16 字节行写回 `FF` 后复位），本固件不含
  自动恢复工具。HyperDrako 已在同版本 IronSide 上完成该回退演练。
- 若写入后鼠标正常枚举但 `probe` 无可置位通道：先回报 `probe` 的状态码，不要重复刷写。
- 授权条目写入后会一直保留；刷回 W171/W168 不会移除授权（对原厂功能无害）。如需移除，
  需通过 SWD 将 `0x0E1FFD70..0x0E1FFD8F` 写回 `FF` 后重启。
- 其它回退见 `Recovery/README.md`。

## 离线回归

`test172.py` 通过：普通运动 768、硬恢复 8、grant 10（三阶段成功、乱序拒绝、门禁失败
UICR/版本/FNV、回滚与整行 16 字节覆盖断言）、启动初始化 2。
`W172.hex` SHA-256：`2680b8a1fffc748582a25a8739e8ae5e2f0e13b2c1f3818ae969991d55788dcb`。
