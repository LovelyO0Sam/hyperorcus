# AUDIT479 — 混合游走新组合（降档抢占）

AUDIT472 升档组合反转新组合：350×400、种子
479、cfg 抢占 hw_advance 改为深降档（period
+16、自适应清零）、cfg 分支浅升档（-6、
自适应置位）、producer 抢占 barrier 偏置
（0x00/0x7F/0x81 + 抬放 0x88/0x08）于饱和
计数、漂移/迟到/模式/抬放/饱和全程叠加。
每 op 与子系统模型逐项精确（pre_prod 8050、
pre_cfg/down_pre 4599、pre_adv 1243、stacked
1899）。固件不变，W293/池 33B/8B。
**W273/W274/W276 不要刷**。
