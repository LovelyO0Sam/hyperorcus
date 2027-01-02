# ORCUS ZERO H20 W181 · 已授权 + 硬件 feed（诊断页不再受 active 标志影响）

基于 W178 v2（含 RD 指针、SP 8 字节对齐、GPIO 片选极性、同步写检查全部修复）。仅修改
37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。

## 前置状态（实机已确认）

- W180 `grant4` 已写入 PERIPHCONF 条目 161 `{0x5F9A050C, 0x00030110}`（TIMER131 -> radio core）；
  重启后 `tpeek` 显示 TIMER131 读取故障=否（PRESCALER=4 等可读）。
- DPPIC133 `probe` 显示可置位通道 `CH0 CH1 CH2`。
- W178 v2 首次 `feed` 已返回 `a0`（硬件接管成功），但随后 stats 读取超时：原因是固件的 GET
  诊断页仍要求原厂 `active` 标志（`0x2300e1f3/0x2300f382`），接管硬件后原厂传感器线程会
  把这些标志清掉，固件返回 `a3`，而旧诊断工具不解析 `a3` 导致显示“响应超时”。

## W181 改动

- 移除 GET 诊断页（snapshot/probe/stats）的 active 标志门禁，接管硬件后仍可读取探测与 stats。
- 诊断工具支持解析 `a3` 拒绝响应；`feed`/`stop` 返回 `a3` 时会自动查询 `probe` 显示最近状态码
  （`0x12`=同步配置写入失败，未接管硬件；`1/2/3`=门禁失败；`0x10/0x11`=阶段成功）。
- 固件功能与 W178 v2 相同：同步配置握手（Bank07）+ TIMER131/DPPIC133/SPIM130 8MHz 硬件触发
  （`C0 41 → C0 40 → 16+FF×8`）+ `feed` 调用 `0xE07EEE1(rx+1,8)` + `stop` 恢复快照/Bank00。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W181-MOUSE-ONLY.exe`。
2. 运行：
   ```text
   python Tools/w167_diag.py probe --yes
   python Tools/w167_diag.py feed --yes
   ```
   - `feed` 返回 `a0` 时会自动打印 stats（不再受 active 影响）：
     - `mode=3`、`frames` 持续增长、`errors=0`：硬件读正在运行并投递样本。
     - `mode=3` 但 `frames=0` 或 `errors>0`：硬件触发/SPI 时序问题，请回报 stats。
   - 若返回 `a3`：工具会自动运行 `probe` 显示最近状态码；`0x12` 表示同步写失败（SPI 忙），
     可直接重试 `feed`；其它码请回报。
3. 移动鼠标观察光标是否正常；随后可随时运行 `stats` 查看计数：
   ```text
   python Tools/w167_diag.py stats
   ```
4. 测试后恢复原厂：
   ```text
   python Tools/w167_diag.py stop
   ```
   若 `stop` 异常，直接拔掉 USB 重新插上（断电重启）。

## 离线回归

`test181.py` 通过：普通运动 768、硬恢复 16、bench 忽略 1、硬件页 5、bench 6、启动初始化 2、
随机 RAM 回退 2、feed 3、同步写失败拒绝 1；192 项原厂配置事务与 stock 一致。
`W181.hex` SHA-256：`d12d94b1f5903986ad485f39be419ac2f67d352ea1a2d35f447ecf02d86540bf`；
`ORCUS-H20-W181-MOUSE-ONLY.exe` SHA-256：`ffc4780eddc3702146c4ce4c556194138ea4d5840dd010718ff1d64318f3536d`。
