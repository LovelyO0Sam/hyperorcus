# AUDIT302 — hw_deferred 解码门控模型（纯测试）

TIMER130 deferred 入口 Unicorn 模型（stock decode/tick/
stall208 桩 + 调用轨迹）：

- magic 不符 / mode≠3：只走 stock tick；
- 接管 depth0：stall208 后 stock tick；
- depth1：pop 一样本、HW+52 decode 计数++、
  0x2300f37d=1、stock decode(sp+1,len6)、stock tick；
- depth2：每 tick 只 pop 一个，depth 2→1（pend418
  NVIC 写正常）。

固件不变，池 33B/8B。
