# ORCUS ZERO H20 W180 · 授予 TIMER131 访问权限（PERIPHCONF 条目161）

基于 W177/W176。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## 根因

W178 `feed` 导致 `HidD_GetFeature 失败`（固件崩溃/掉线）。审计确认：
- TIMER131（`0x5F9A3000`）是 APB133 的 **slot 3**；原厂 SPU133 PERIPHCONF 只授予了
  slot 2/4/5（`0x5F9A0508` TIMER130、`0x5F9A0510` PWM130、`0x5F9A0514` SPIM130），
  **没有授予 TIMER131**。
- `arm_a` 会直接读取 TIMER131 寄存器（`0x5F9A3304/3200/31C0/...`），从 radio core 访问
  未授权外设触发 SPU 总线故障，固件崩溃 → USB 控制传输失败。
- W178 v2 已同时修复：原厂 `RD(reg,out_ptr)` 调用约定、WR/RD 调用栈 8 字节对齐、
  GPIO 片选极性（OUTSET `+0x004`）。

## W180 功能

- `grant4`（SET magic 0x7f5e）：在门禁通过后，将条目 161 写入：
  - 行 `0x0E1FFD00` 整行 = `{CH2,0x00030100, 0x5F9A050C, 0x00030110}`
    （条目 160 CH2 保持不变；条目 161 = `SPU133 PERIPH[3] TIMER131 -> radio core`，
    值 `0x00030110` 与原厂 TIMER130 PERIPH[2] 相同）。
  - 门禁：活动标志、UICR `0x0FFF8068/6C/70`、IronSide `0x4D69546F/0x1602000E`；
    要求条目 158..160 已是 `{CH0,VAL,CH1,VAL,CH2,VAL}`、条目 161 为 `FF/FF`。
  - 关中断整行写入 + `dsb sy; isb` + 回读校验；失败整行回滚为 `{CH2,VAL,FF,FF}`，状态码 `6`；
    成功状态码 `0x34`。
- `tpeek`（GET magic 0x7f54）：经 `hw_peek` 容错读取 TIMER131（PRESCALER/BITMODE/SHORTS/CC0）
  与 TIMER130（PRESCALER/BITMODE），返回数值与读取故障标志。
- 保留 `read`（条目158..160）、`gap`（首个空槽/非空数）、`probe`（DPPIC133 CHEN）。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W180-MOUSE-ONLY.exe`。
2. 先运行：
   ```text
   python Tools/w167_diag.py tpeek
   ```
   - 若 TIMER131 读取故障=是、TIMER130 读取故障=否 → 确认根因，继续第 3 步。
   - 若 TIMER131 读取故障=否 → 无需 grant4，停止并回报输出。
3. 写入 TIMER131 权限：
   ```text
   python Tools/w167_diag.py grant4 --yes
   ```
   预期返回 `a0`、状态码 `0x34`；若返回 `a3` 再运行 `probe` 看状态码（`5` 槽位不符、`6` 回滚、`2/3` 门禁失败）。
4. **断电重启鼠标**。
5. 验证权限生效：
   ```text
   python Tools/w167_diag.py tpeek
   ```
   预期 TIMER131 读取故障=否，且能读到值（如 BITMODE=3、CC0=4000 等）。
6. 刷入 W178 v2（`release/W178-R38-EXPERIMENTAL-v2/Mouse/ORCUS-H20-W178-MOUSE-ONLY.exe`），
   运行 `probe --yes`（应显示 CH0 CH1 CH2）→ `feed --yes` → 观察光标与 stats；测试后 `stop`。

## 风险

写入条目 161 若被 IronSide 拒绝会导致启动错误、鼠标不枚举；恢复需 SWD（AP0+DEBUGWAIT）把
`0x0E1FFD00..0x0E1FFD0F` 整行写回 `{CH2,VAL,FF,FF}`（或全 FF 后重刷 W177 流程）后复位。
本发布包不含 SWD 自动恢复工具。该条目模式与原厂 TIMER130 权限相同，风险与 DPPIC 授权条目相当。

## 离线回归

`test180.py` 通过：普通运动 768、硬恢复 8、grant 10（条目161 写入/乱序拒绝/门禁/整行覆盖）、
启动初始化 2；192 项原厂配置事务与 stock 一致。
`W180.hex` SHA-256：`3a8dffc6059b19bc1cac0b4c1989d9b6c9347da669700b7fb70d927b981e7232`；
`ORCUS-H20-W180-MOUSE-ONLY.exe` SHA-256：`__EXE_SHA__`。
