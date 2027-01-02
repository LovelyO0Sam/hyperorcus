# AUDIT472 — 混合游走新组合（升档抢占）

AUDIT465 叠加组合换新组合：300×350、种子 472、
cfg 抢占 hw_advance 改为升档（period -8、自适应
置位，465 为降档）、cfg 分支降档加深（+12）、
producer 抬放偏置抢占于饱和计数、漂移/迟到/
模式/抬放/饱和全程叠加。每 op 与子系统模型
逐项精确（pre_prod 6039、pre_cfg/down_pre
3460、pre_adv 995、stacked 1682）。固件不变，
W293/池 33B/8B。**W273/W274/W276 不要刷**。
