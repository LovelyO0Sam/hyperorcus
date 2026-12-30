# ORCUS ZERO H20 W173 · PERIPHCONF 读回页 + 关中断整行写入（诊断/重试）

基于 W172。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema 保持 `0x0166`。
本版仍是**授权专用固件**：提供 `read`、`probe`、`grant1/grant2/grant3`，不运行硬件 FrameSync/feed。

## 为什么出 W173

W172 实机结果：`grant1/grant2/grant3` 都返回成功状态码（0x21/0x22/0x23，写后回读匹配），
鼠标也能正常枚举；但每次断电重启后 `probe` 仍显示可置位通道“无”、CHEN 0x00。
W172 没有重启后的 PERIPHCONF 读回页，无法判断是：

1. MRAM 行写入未真正持久化（W172 在 4 个字写入之间允许中断/取字面量，且未 `isb`）；
2. 或条目已持久化且 IronSide 接受（否则启动错误、鼠标不枚举），但 DPPIC133 CH0 仍未授权。

W173 增加 `read` 读回页，并按 HyperDrako `plan/65` 实机验证过的写法重做写入：

- 4 个行值先预装到 `r0..r3`；
- `cpsid i` 关中断；
- 4 个 `str` 连续写满 16 字节行（控制器在第 4 个字整体提交）；
- `dsb sy` + `isb`，再 `cpsie i`；
- 之后回读校验；失败时同样关中断整行回滚：
  - `grant1` 回滚为 `FF,FF,FF,FF`；
  - `grant2` 回滚为 `CH0,VAL,FF,FF`（保留已有 CH0 条目，不再清空整行）；
  - `grant3` 回滚为 `FF,FF,FF,FF`。

## 读回页 `read`（GET magic 0x7f51）

返回 12 个字：

- w0 UICR `0x0FFF8068`（enable）
- w1 UICR `0x0FFF806C`（表基址，预期 `0x0E1FF800`）
- w2 UICR `0x0FFF8070`（max，预期 `0x100`）
- w3 启动报告 magic（预期 `0x4D69546F`）
- w4 IronSide 版本（预期 `0x1602000E`）
- w5 前 174 项 FNV-1a（预期 `0xB6C86AD5`）
- w6..w11：`0x0E1FFD70..0x0E1FFD84` 六个字，即条目 174/175/176 的（寄存器，值）
  - 条目 174 应为 `0x5F9A0680 / 0x00030100`
  - 条目 175 应为 `0x5F9A0684 / 0x00030100`
  - 条目 176 应为 `0x5F9A0688 / 0x00030100`

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W173-MOUSE-ONLY.exe`（仅鼠标），**不要先写**。
2. 先运行：
   ```text
   python Tools/w167_diag.py read
   ```
   这是判断 W172 是否真正写入的关键：
   - 若条目 174..176 已是 `0x5F9A0680/0x00030100` 等 → W172 已持久化，**停止，不要重复写**，
     把 `read` 与 `probe` 输出发回；说明问题在 IronSide/授权语义，而不是写入。
   - 若条目 174..176 仍为 `FFFFFFFF/FFFFFFFF` → W172 未持久化，继续下一步用 W173 重写。
3. `grant1 --yes` → 断电重启 → `read`（条目 174 应为 `0x5F9A0680/0x00030100`）→
   `probe --yes`（可置位通道应出现 `CH0`，状态码应为 0x00 因重启清空，或写入后未重启前为 0x21）。
4. `grant2 --yes` → 断电重启 → `read`（条目 175 为 `0x5F9A0684/0x00030100`）→ `probe --yes`（应出现 `CH0 CH1`）。
5. `grant3 --yes` → 断电重启 → `read`（条目 176 为 `0x5F9A0688/0x00030100`）→ `probe --yes`（应出现 `CH0 CH1 CH2`）。

如果某一步 `read` 显示条目已写入但重启后 `probe` 仍无对应通道：停止并回报 `read` + `probe`
输出；不要继续写下一阶段。

## 风险

与 W172 相同：写入被 IronSide 拒绝会导致启动错误、鼠标不枚举，恢复需 SWD（AP0 + DEBUGWAIT，
把 `0x0E1FFD70..0x0E1FFD8F` 整行写回 `FF` 后复位），发布包不含 SWD 自动恢复工具。
若条目已持久化且鼠标正常枚举，说明 IronSide 未拒绝；此时不要用旧固件反复重写同一行。

## 离线回归

`test173.py` 通过：普通运动 768、硬恢复 8、grant 10（含读回页初始/每阶段后校验、乱序拒绝、
门禁失败、整行 16 字节覆盖断言）、启动初始化 2；192 项原厂配置事务与 stock 一致。
`W173.hex` SHA-256：`9b339dbb6dd4ded7117ac17a424507187f6793cf6e81a9b7b8f42b098870fc68`；
`ORCUS-H20-W173-MOUSE-ONLY.exe` SHA-256：`3f9027b7c90312a8d14fcabd58287c01d6cd9048c994fc80028778a97226359a`。
