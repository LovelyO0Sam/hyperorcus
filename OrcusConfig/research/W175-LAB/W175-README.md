# ORCUS ZERO H20 W175 · SPU 寄存器 / 非安全别名 / 原厂 DPPIC FEATURE 值诊断（只读）

基于 W174。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。
只读诊断：不写 PERIPHCONF；仅 `probe` / `ctrl` / `nsprobe` 会临时写 DPPIC CHENSET 后立即 CHENCLR。

## W174 已确认

- 条目 174/175/176 持久化且格式正确；启动报告 `+0x28 UICR error type=0`（IronSide 未报拒绝）。
- 原厂 SPU133 条目：`0x5F9A0508/0x00030110`、`0x5F9A0510/0x00030130`、`0x5F9A0514/0x00030130`。
- DPPIC 对照探测：DPPIC130/132/134 的 bit0 均可置位并清除，只有 DPPIC133 置位后仍为 0
  → 探测访问方式有效，DPPIC133 确实未授权。

## W175 新增页面

- `spuregs`（page6）：经 `hw_peek` 容错读取 6 个 SPU 寄存器，返回值与故障标志（1=读触发故障被捕获）：
  - w0 `SPU133 PERIPH[2] 0x5F9A0508`
  - w1 `SPU133 PERIPH[4] 0x5F9A0510`
  - w2 `SPU133 PERIPH[5] 0x5F9A0514`
  - w3 `SPU133 FEATURE.DPPIC.CH[0] 0x5F9A0680`
  - w4 `SPU132 FEATURE.DPPIC.CH[0] 0x5F990680`（原厂已授权，作对照）
  - w5 `SPU134 FEATURE.DPPIC.CH[0] 0x5F9B0680`（原厂已授权，作对照）
  - w6..w11 对应故障标志
  若可读：w3 为 `0x00030100` 说明 IronSide 已把条目写入 SPU133 特性寄存器；若为 0 说明未应用；
  同时对比 w4/w5 的 SECATTR/LOCK 位判断 `0x30100` 是否适合 ORCUS。
- `nsprobe`（page7）：先容错读取非安全别名 `0x4F9A1500` / `0x4F991500`；可读时才临时置位
  DPPIC133 NS（`0x4F9A1004/1008`）与 DPPIC132 NS（`0x4F991004/1008`）的 bit0 再清除，返回前后值与故障标志。
  用于验证授权是否作用于非安全别名。
- `spu132`（page8）、`spu134`（page9）、`spu130`（page10）：扫描原厂前 174 项中对应 SPU 的
  `FEATURE.DPPIC` 寄存器条目（`0x5F990600..6FF`、`0x5F9B0600..6FF`、`0x5F920600..6FF`），
  返回数量与前 5 对（寄存器/值），确认 ORCUS 原厂已授权通道的 FEATURE 值是否为 `0x00030100` 还是 `0x30110`。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W175-MOUSE-ONLY.exe`。
2. 运行并回报全部输出：
   ```text
   python Tools/w167_diag.py spuregs
   python Tools/w167_diag.py nsprobe --yes
   python Tools/w167_diag.py spu132
   python Tools/w167_diag.py spu134
   python Tools/w167_diag.py spu130
   ```
   如方便也一并运行 `read` 与 `probe --yes`。

## 离线回归

`test175.py` 通过：普通运动 768、硬恢复 8、diag 9、启动初始化 2；192 项原厂配置事务与 stock 一致。
`W175.hex` SHA-256：`fced6ba92f6f0a8779ad3b31f6a3829398520c606328f98ace900a683e948c7b`；
`ORCUS-H20-W175-MOUSE-ONLY.exe` SHA-256：`8b15ce8e4d4a002a034e6ca782e74c81bc407c14230845bac6c969a2d81a2693`。
