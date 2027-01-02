# AUDIT366 — hw_advance 精确差分（纯测试）

AUDIT315 只查 DMA 描述符边界；本代把 hw_advance
（recipe289 DMA + publish 尾）转写为模型，20000 组
随机 phase 0..7（route 表范围）× adaptive 位 ×
前一 phase 字节 × 发布字，逐次比对全部写：DMA
ptr/len（phase0/6/7 读 7 字节、phase5 bank7 +28、
phase1..4 +4+4*phase、自适应 phase2/3 len1、双
长度寄存器）、描述符提交后 GPIO CS 拉高、phase
0/6 时 subscribe 字 0x80000001、HW+16 发布到
TIMER+0x1c0+route[phase]、phase 字节存储（<5 原样
且前一 phase 为 0 才 slew、5 存 5、>5 存 0 并踢
定时器 TIMER+0xc=TIMER=1）。TIMER/SPIM/GPIO 哨兵
窗口无模型外写，HW 整块一致。guard/slew 为记录桩，
kick 钩子尾停。固件不变，池 33B/8B。
