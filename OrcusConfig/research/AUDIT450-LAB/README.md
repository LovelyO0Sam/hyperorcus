# AUDIT450 — 中断交错全 phase + 嵌套 advance 可达性再证（纯测试）

hw_advance 在每个指令边界被 producer/cfg 中断
抢占，phase 扩大到 0..15 × adaptive：DMA 描述符
精确、cfg 翻转长度不撕裂。嵌套 advance
（phase+5 mod 16）撕裂结果普查 400/1240，有界于
两 phase 的 ptr/len/stored。调用者普查两级：
hw_advance 仅 hw_realign/hw_isr_p3/hw_isr 尾跳，
后两者仅 hw_isr 调用，hw_isr 无分配内调用者
（向量/stock 入口）；补丁代码不写 NVIC 优先级
寄存器，stock 优先级为实机记录项（读
0xE000E400+ IPR 区记录），不硬改。固件不变，
池 33B/8B。**W273/W274/W276 不要刷**。
