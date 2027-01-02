# AUDIT363 — edge281 精确差分（纯测试）

AUDIT342/343 只查自适应闭环与 gate 桶的不变量；本代把
recipe281 gate 路径（r2<128）与 recipe264 自适应控制器
（clamp=3/clamp_hi=5/carryover/keep_center，r2>=128）
逐指令转写为独立 Python 模型，对真实 W293 镜像逐拍
比对整块 256B HW 与外部定时器/U 写：

- 20000 组单拍垃圾状态：相关字段取边值（center/U/
  积分/ streak 超出正常范围、gain0、run0/248、stale
  11/12/255、kind 0/1/2/3/255、r2 127/128 分发边界）；
  仅 HW+143 reason 限于其不变量范围 0..3。
- 400 条 × 50 拍序列：状态跨拍携带，拍间模拟其他
  写者（探针三元组、carryover、HW+106、配置字、
  guard pending/reason），含 gate↔自适应中途切换。

40000 拍全部逐字节一致，无模型外外部写。转写中确认
一处语义：stall（HW+144）与 stale（HW+122）是
`adds` 后用寄存器值比较，垃圾值 255+1=256 仍触发
恢复/丢弃阈值，不会字节回绕绕过。固件不变，池
33B/8B，未刷机、未声称实机效果。
