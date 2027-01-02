# AUDIT469 — 阶段汇总 10（AUDIT463–468 + CFG187）

固件保持 **W293**（schema 0x0268）、池 **33B/8B**、
配置器 **1.87**。AUDIT463 工具链守卫（探针第 12
轮：.L/$ 标签绕过、.n/IT 条件后缀、空格/加号/
括号立即数、带参宏/.irp、.equiv、.inst 消失、
.p2alignw/l、三参 .align、.cpu/.arch/.fpu 切状态、
pop sp/长乘 UNPREDICTABLE）+ AUDIT464 历史重建
21 代逐字节一致；AUDIT465 混合游走 250×300 全叠
（抢占+抬放+饱和+降档，stacked 1159）；AUDIT466
长时 16×25000（40 万 op）；CFG187 配置器真实 bug
修复（W261 警告只在自适应分支、AutoRecovery 无
拒绝会重新 arm 挂死）；AUDIT467 池/文档普查；
AUDIT468 回归批跑 5/5。驱动 exe 本机无 csc 未
编译。安全警告不变：**W273/W274/W276 不要刷**。
未声称零 bug/实机效果；实机残余（曝光锁相、
接收器转发空闲探针、点击排序、暖复位
selector2、W293 loaded 采样、stock NVIC 优先级/
屏蔽状态记录）仍待数据/记录。
