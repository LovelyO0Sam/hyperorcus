# ORCUS ZERO H20 W177 · 在真实首个空槽（条目158）写入 DPPIC133 授权

基于 W176。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## 背景（W176 实机确认）

`gap` 扫描确认 ORCUS 原厂 PERIPHCONF 表只有 **158 项（条目 0..157）**，首个空槽（FF/FF）在
**条目 158（0x0E1FFCF0）**。此前 W172/W173 写在条目 174..176 的授权位于终止空槽之后，
IronSide 扫描到条目 158 就停止，所以条目虽已持久化却从未被应用。

## 本版改动

- 授权位置改为真实空槽：条目 158/159/160（`0x0E1FFCF0`、`0x0E1FFCF8`、`0x0E1FFD00`），
  值仍为 `0x00030100`，寄存器 `0x5F9A0680/684/688`。
- 三阶段（SET magic `0x7f5b/0x7f5c/0x7f5d`，均关中断整行 16 字节写入 + `dsb sy; isb` + 回读校验）：
  - `grant1`：要求条目 158..161 全 FF；写行 `0x0E1FFCF0` = `{CH0,VAL,FF,FF}`（条目 158=CH0，159=FF），状态码 `0x31`。
  - `grant2`：要求条目 158=CH0、159=FF、160..161=FF；整行重写 `0x0E1FFCF0` = `{CH0,VAL,CH1,VAL}`，状态码 `0x32`。
  - `grant3`：要求条目 158=CH0、159=CH1、160..161=FF；写行 `0x0E1FFD00` = `{CH2,VAL,FF,FF}`（条目 160=CH2，161=FF），状态码 `0x33`；
    随后把旧条目所在行 `0x0E1FFD70`、`0x0E1FFD80` 整行清回 `FF`（清理 W172/W173 遗留的 174..176 条目）。
  - 任一回读失败：整行回滚（grant1 回滚 FF；grant2 回滚 `{CH0,VAL,FF,FF}`；grant3 回滚 FF），状态码 `6`。
- 门禁：活动标志、UICR `0x0FFF8068/6C/70`、IronSide `0x4D69546F/0x1602000E`；当条目 158 仍为 FF（首阶段）时
  额外校验前 174 字 FNV = `0xB6C86AD5`；后续阶段由精确槽位校验保护。
- 读回页 `read` 现在显示条目 158..160；新增 `gap` 页显示首个空槽索引/最后非空索引/非空数，
  可用于验证进度（应依次变为 159 → 160 → 161）。
- `probe` 页保留，状态码 `0x31/0x32/0x33`。

## 操作步骤（每阶段之间必须断电重启）

1. 刷入 `Mouse/ORCUS-H20-W177-MOUSE-ONLY.exe`。
2. 先运行确认初始状态：
   ```text
   python Tools/w167_diag.py read
   python Tools/w167_diag.py gap
   python Tools/w167_diag.py probe --yes
   ```
   预期：read 条目 158..160 全 `FFFFFFFF/FFFFFFFF`；gap 首个空槽=158、非空条目数=158；
   probe 可置位通道=无。
3. `grant1 --yes` → 断电重启 → `read`（条目 158 应为 `0x5F9A0680/0x00030100`）→ `probe --yes`
   （预期出现 `CH0`；若仍无通道，停止并回报输出）。
4. `grant2 --yes` → 断电重启 → `read`（条目 159 应为 `0x5F9A0684/0x00030100`）→ `probe --yes`
   （预期 `CH0 CH1`）。
5. `grant3 --yes` → 断电重启 → `read`（条目 160 应为 `0x5F9A0688/0x00030100`）→ `probe --yes`
   （预期 `CH0 CH1 CH2`）；`gap` 首个空槽应变为 161（旧条目 174..176 已清回 FF）。

## 风险

写入被 IronSide 拒绝会导致启动错误、鼠标不枚举，恢复需 SWD（AP0 + DEBUGWAIT，把
`0x0E1FFCF0..0x0E1FFD0F` 与 `0x0E1FFD70..0x0E1FFD8F` 整行写回 `FF` 后复位），发布包不含 SWD 自动恢复工具。
若 grant1 后 read 显示条目已写入但 probe 仍无 CH0，请停止并回报，不要继续写 grant2/3。

## 离线回归

`test177.py` 通过：普通运动 768、硬恢复 8、grant 11（三阶段、乱序拒绝、门禁失败、整行覆盖、旧条目清理）、
启动初始化 2；192 项原厂配置事务与 stock 一致。
`W177.hex` SHA-256：`432f557b5e4693daae1a2e1c5473d1a0b0feb2ab9ba9ad1a8e89d5f20e9cdcc8`；
`ORCUS-H20-W177-MOUSE-ONLY.exe` SHA-256：`51905870c2f6102c3173641cd7f2dfbd12bdd152f32b7dac1d41281b02575f1a`。
