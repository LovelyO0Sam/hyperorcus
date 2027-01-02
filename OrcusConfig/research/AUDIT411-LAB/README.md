# AUDIT411 — 生产者/消费者队列随机游走（纯测试）

1000 条游走 × 50 步 idle282 生产/dequeue276 消费
对队列模型：depth 0→1 first、1→2 spare、2 合并
进 spare（按钮保留、x/y 饱和加）；消费弹 first
并提升 spare。每步比对 depth 字节、两槽与弹出
样本。全部一致。固件不变，池 33B/8B。
