# AUDIT381 — hw_deferred 精确差分（纯测试）

TIMER130 deferred 解码器：20000 组随机 magic/mode/
队列深度/首样本/计数，逐次比对尾部、HW 状态、栈
样本与 stall/decode 调用：magic 坏或 mode≠3 直接
stock_tick 无写；depth0 调 stall208 后 stock_tick；
depth>0 在 primask 下 dequeue276（样本弹到栈、lift
位清零）、HW+52 解码计数++、标志 0x2300f37d=1、
stock decode 0xe07ef18(stack+1,6)、stock_tick。
全部一致。固件不变，池 33B/8B。
