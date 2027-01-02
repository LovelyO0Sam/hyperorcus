# AUDIT486 — 混合游走新组合（升档抢占 2）

AUDIT479 降档组合再反转新组合：400×450、
种子 486、cfg 抢占 hw_advance 改为浅升档
（period -11、自适应置位）、cfg 分支深降档
（+9、自适应清零）、producer 抢占 merge/lift
偏置（0x80/0x81/0x88/0xFF/0x89）于饱和
计数、漂移/迟到/模式/抬放/饱和全程叠加。
每 op 与子系统模型逐项精确（pre_prod 10356、
pre_cfg/down_pre 5757、pre_adv 1739、stacked
2361）。固件不变，W293/池 33B/8B。
**W273/W274/W276 不要刷**。
