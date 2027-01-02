# AUDIT462 — 阶段汇总 9（AUDIT456–461 + CFG186）

固件保持 **W293**（schema 0x0268）、池 **33B/8B**、
配置器 **1.86**。AUDIT456 工具链守卫（探针第 11
轮：标签前缀/分号/块注释绕过全部行首守卫、0b
回绕、=表达式池字消失、bl label+偏移回绕、符号
重定义、ip/fp/sl 别名、ldrd/strd 写回/strex
UNPREDICTABLE、A-profile/协处理器/VFP 双精度/
NEON 编码但 fault）+ AUDIT457 历史重建 21 代逐
字节一致；AUDIT458 混合游走 150×200 + 中断抢占
注入（advance←生产者 1677、advance←cfg 翻转
971、生产者←advance 295，模型精确）；AUDIT459
嵌套 advance 可达性离线再证（全镜像 6 条入口
分支 ISR 路径内、无指针、hw_isr=IRQ421/
IPR421=0x20、hw_deferred=IRQ418，stock 优先级/
屏蔽状态为实机记录项）；CFG186 配置器真实 bug
修复（R1Name 未来 schema 撞名、自适应分支缺
W273/W274/W276 不要刷警告）；AUDIT460 池/文档
普查；AUDIT461 回归批跑 5/5。驱动 exe 本机无
csc 未编译。安全警告不变：**W273/W274/W276
不要刷**。未声称零 bug/实机效果；实机残余
（曝光锁相、接收器转发空闲探针、点击排序、暖
复位 selector2、W293 loaded 采样、stock NVIC
优先级/屏蔽状态记录）仍待数据/记录。
