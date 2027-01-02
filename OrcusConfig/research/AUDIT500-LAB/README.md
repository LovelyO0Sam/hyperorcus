# AUDIT500 — 混合游走新组合（升档抢占 3）

AUDIT493 降档组合再反转新组合：500×550、
种子 500、cfg 抢占 hw_advance 改为升档
（period -7、自适应置位）、cfg 分支降档
（+6、自适应清零）、producer 抢占 merge/barrier
偏置（0x80/0x00/0x88/0x81/0xFF）于饱和
计数、漂移/迟到/模式/抬放/饱和全程叠加。
每 op 与子系统模型逐项精确（pre_prod 15878、
pre_cfg/down_pre 9022、pre_adv 2479、stacked
2800）。固件不变，W293/池 33B/8B。
**W273/W274/W276 不要刷**。
