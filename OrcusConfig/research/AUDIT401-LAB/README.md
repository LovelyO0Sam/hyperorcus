# AUDIT401 — 小桩群精确差分（纯测试）

block（标志 0x80、r3=[r0+9]）、clear（标志 0、
r0=91/r1=64）、boot（r6=r7=0、标志 0）、pend418
（NVIC ISPR=4）3000 组精确；abort263/stock_end/
deadline256 为 bx lr 无操作，寄存器/内存不动；
hw_isr_kick 原厂调用序与 ISR 帧 pop 精确。固件
不变，池 33B/8B。
