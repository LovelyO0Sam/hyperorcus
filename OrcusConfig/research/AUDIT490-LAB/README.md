# AUDIT490 — 阶段汇总 13（AUDIT484–489 + CFG190）

固件保持 **W293**（schema 0x0268）、池 **33B/8B**、
配置器 **1.90**。AUDIT484 工具链守卫（探针第 15
轮：分支标签/符号远目标验证、ldrsb/ldrsh/pld/
pli/vldr/ldrd 远标签、strd/vstr 标签、.quad/
.8byte 挂死/回绕、.value 标签、rfe/srs 后缀、
legacy f* 双精度、cbz . 与下一条、移位/除法
表达式回绕、macro/if/rept 内分支、零字节输出）
+ AUDIT485 历史重建 21 代逐字节一致（cbz/cbnz
目标验证 strict 门控，W280–W292 已发布截断
重建不变）；AUDIT486 混合游走 400×450 升档
抢占组合（stacked 2361）；AUDIT487 长时
40×45000（180 万 op，stacked 24225）；CFG190
配置器纵深防御（SensorArm 本身拒绝
W261/W273–W276，全部写表面普查，补 v190
ps1）；AUDIT488 池/文档普查；AUDIT489 回归
批跑 5/5。驱动 exe 本机无 csc 未编译。
安全警告不变：**W273/W274/W276 不要刷**，
W261 死机警告保留。未声称零 bug/实机效果；
实机残余（曝光锁相、接收器转发空闲探针、
点击排序、暖复位 selector2、W293 loaded
采样、stock NVIC 优先级/屏蔽状态记录）
仍待数据/记录。
