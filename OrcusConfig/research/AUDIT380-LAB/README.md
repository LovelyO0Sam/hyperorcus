# AUDIT380 — producer/consumer 抢占普查（纯测试）

standalone dequeue276 与 idle282 在每个指令边界
互相抢占（pair.preempt），depth 1/2 双向普查：
producer 被 consumer 抢占的全部结果都是合法串行化
（先消费后生产/先生产后消费），无样本丢失/重复；
consumer 被 producer 抢占 standalone 存在两个异常
结果（depth 读改写覆盖 producer 的 depth 存储使
spare 样本孤儿化；consumer 提升 spare 后 merge 进
spare 使合并增量丢失）。但唯一 consumer 调用点
hw_deferred 以 primask 保存/cpsid/恢复包裹
dequeue276，异常方向不可达：反汇编顺序验证 +
preempt 在 masked 边界被拒绝实证。固件不变，
池 33B/8B。
