# AUDIT459 — 嵌套 advance 可达性离线再证（纯测试）

全镜像 BL/B.W/B 编码扫描：进入 hw_advance/
hw_realign/hw_isr_p3 的分支恰 6 条，全在 hw_isr/
hw_realign/hw_isr_p3 内，stock/hw_deferred 无一
进入；advance 路径无函数指针，hw_isr 仅在 IRQ421
向量槽、hw_deferred 仅 IRQ418；补丁代码仅写
IPR421（hw_arm_b 置 0x20、hw_stop_b 恢复保存值）。
NVIC 不能自抢占 IRQ421，嵌套 advance 需更高优先级
handler 分支进入该路径——镜像中不存在。残余：
stock 优先级（含 IPR418）与运行时屏蔽状态为实机
记录项，算术计算入口无证据。固件不变，W293/池
33B/8B。**W273/W274/W276 不要刷**。
