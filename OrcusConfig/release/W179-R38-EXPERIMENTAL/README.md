# ORCUS ZERO H20 W179 · TIMER131 访问权限诊断（只读）

基于 W176。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。
新增 `tpeek` 页（GET magic 0x7f5c）：经 `hw_peek` 容错读取 TIMER131 与 TIMER130 的关键寄存器，
返回数值与读取故障标志。

## 为什么需要

W178 两次实机 `feed` 都导致 `HidD_GetFeature 失败`（固件崩溃/掉线）。除已修复的 RD 调用约定、
栈对齐、GPIO 片选极性外，审计发现：**TIMER131 是 APB133 的 slot 3（0x5F9A3000），而原厂
PERIPHCONF 只授予了 slot 2/4/5（TIMER130/PWM130/SPIM130），没有授予 TIMER131**。
`arm_a` 会直接读取 TIMER131 寄存器，如果 SPU133 判定其属于 app core，访问将触发总线故障。
`tpeek` 用 `hw_peek` 容错读取验证这一点。

预期结果：
- 若 `TIMER131 ... 读取故障=是`、`TIMER130 ... 读取故障=否`：确认 TIMER131 未授权，
  下一版将追加 PERIPHCONF 条目 161 `{0x5F9A050C, 0x00030110}`（SPU133 PERIPH[3] TIMER131 -> radio），
  重启后再验证 `tpeek` 并重试 W178 v2 的 `feed`。
- 若两者均“否”：TIMER131 可访问，则崩溃点另有原因，继续用分步命令定位。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W179-MOUSE-ONLY.exe`。
2. 运行并回报：
   ```text
   python Tools/w167_diag.py tpeek
   ```
   也可顺带运行 `read`、`gap`、`probe --yes` 确认条目 158..160 与 CH0 CH1 CH2 仍在。

## 离线回归

`test179.py` 通过：普通运动 768、硬恢复 8、diag 10、启动初始化 2；192 项原厂配置事务与 stock 一致。
`W179.hex` SHA-256：`22bec206e1ae45c6ca6b563a344a432aece5909976b59be3ddcdd815b40d2cd9`；
`ORCUS-H20-W179-MOUSE-ONLY.exe` SHA-256：`49eacbfe78a72220a997314245e996f66e9cfe20bfb92bb9457e4b987ee128af`。
