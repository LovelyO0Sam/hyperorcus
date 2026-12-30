# ORCUS ZERO H20 W176 · PERIPHCONF 首个空槽扫描（只读）

基于 W175。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema `0x0166`。
本版在 W175 诊断页基础上新增 `gap` 页（GET magic 0x7f5b），用于扫描前 174 项，找出
**第一个空槽（FF/FF）索引**、最后一个非空条目索引和非空条目数。

## 为什么需要

W175 已确认：原厂 SPU132/134 的 DPPIC FEATURE 也是 `0x00030100` 且正常工作，值本身没问题；
DPPIC133 未授权。当前最大嫌疑：ORCUS 原厂 PERIPHCONF 表的实际条目数少于 HyperDrako 的 174 项，
IronSide 从条目 0 开始读取，遇到第一个 `FF/FF` 空槽就停止，因此写在条目 174..176 的授权条目
位于终止空槽之后被忽略（所以启动无报错、条目却可见且不生效）。

`gap` 输出：
- w0：首个 `FF/FF` 空槽索引（0..173；无则为 0xFFFFFFFF）
- w1：最后一个非空条目索引
- w2：非空条目数

若 w0 < 174，则确认上述原因；下一版将把三条授权条目移动到 `w0..w0+2`，并把旧位置 174..176
整行清回 `FF`。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W176-MOUSE-ONLY.exe`。
2. 运行并回报：
   ```text
   python Tools/w167_diag.py gap
   ```
   其余命令（read/probe/boot/spu/spuregs/nsprobe/spu132/spu134/spu130）与 W175 相同，可留用。

## 离线回归

`test176.py` 通过：普通运动 768、硬恢复 8、diag 10、启动初始化 2；192 项原厂配置事务与 stock 一致。
`W176.hex` SHA-256：`45a1355fbb7f8918e513fe6110febbed44dad962d4f92418ccc99289a1eb3b01`；
`ORCUS-H20-W176-MOUSE-ONLY.exe` SHA-256：`54cd3c0de29221840a4e3bdde74f849868540f182a63ae73cc566aac56b5479c`。
