# AUDIT493 — 混合游走新组合（降档抢占 2）

AUDIT486 升档组合再反转新组合：450×500、
种子 493、cfg 抢占 hw_advance 改为深降档
（period +13、自适应清零）、cfg 分支浅升档
（-4、自适应置位）、producer 抢占 barrier/lift
偏置（0x00/0x88/0x81/0x08/0x7F）于饱和
计数、漂移/迟到/模式/抬放/饱和全程叠加。
每 op 与子系统模型逐项精确（pre_prod 12751、
pre_cfg/down_pre 7413、pre_adv 2077、stacked
3023）。固件不变，W293/池 33B/8B。
**W273/W274/W276 不要刷**。
