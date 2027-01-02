# AUDIT359 — 冷启动垃圾 RAM 随机扫描（纯测试）

400 组随机垃圾图案 × 选择器：仅 selector 2 初始化
（208B 清零、magic、INIT 配置 phase20/U90/gain1），
其余选择器 HW 逐字节不动，208B 外不触碰。400 组
arm_a 随机 mode/magic：非 mode0 或 magic 不符一律
拒绝且仅写状态字节 HW+3。固件不变，池 33B/8B。
暖复位跳过 selector2 的残余项仍在（实机方法见
AUDIT296）。
