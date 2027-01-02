# AUDIT422 — 长时混合模拟（纯测试）

W293 共享 HW 块上 200 条游走 × 200 步混合：
温度漂移（period/phase 慢游走 + cfg_set8 SET，
mode 非零拒绝、配置字喂 hw_advance adaptive）、
hw_advance 循环描述符、迟到注入（满环 put
合并/回收 + getXY 排空）、队列深度 2 饱和
合并、mode {0,2,3} 步间切换。每步与子系统
模型精确一致。固件不变，池 33B/8B。
