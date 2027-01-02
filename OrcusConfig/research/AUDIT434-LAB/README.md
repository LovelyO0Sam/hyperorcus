# AUDIT434 — 中断交错 × DMA 边界（纯测试）

hw_advance 在每个指令边界被抢占（phase
{0,2,3,5,7}×adaptive，386 命中/类）：队列
producer 中断时 DMA 描述符与队列状态逐边界精确
（合法串行化）；cfg_set8 翻 adaptive 位中断时
ptr 精确、长度为旧或新值不撕裂、双长度寄存器
一致、cfg 终值为新配置。嵌套 hw_advance 普查：
描述符可撕裂（200 例 ptr/len 跨 phase、长度
寄存器不一致），但调用点仅 ISR 侧尾分支
hw_realign/hw_isr_p3/hw_isr，同路径重入需更高
优先级中断重入 ISR 路径；结果有界记录，不硬改。
固件不变，池 33B/8B。**W273/W274/W276 不要刷**。
