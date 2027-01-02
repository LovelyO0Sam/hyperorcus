# AUDIT304 — ack208/sof208 入口模型（纯测试）

- E1 ACK（a8/5/e1、seq mod4、phase≤124）→
  ref208(1,seq,phase) → 原厂 A8 尾；
- 格式/序号/相位异常 → plain A8 尾，不调 ref；
- 非 A8 → ordinary 原厂尾；
- sof208 → ref208(0,0,0)。

固件不变，池 33B/8B。
