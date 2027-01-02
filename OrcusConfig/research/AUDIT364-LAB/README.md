# AUDIT364 — hw_isr 全事件随机交错（纯测试）

AUDIT316 只查单次调用路由；本代把 HW 与 SPIM 事件/
长度寄存器跨 600 条 × 30 次 ISR 调用携带，拍间模拟
硬件注入（END/STOPPED/长度）与其他代码改写（mode/
phase/forced/配置字 adaptive 位），逐次与 hw167
isr_ops（gen>=289 END/LENGTH）转写的路由模型比对：
坏 magic/mode0→stock 且寄存器不动、mode2→kick、
forced 时 END 被清且忽略、STOPPED 清 forced/STOPPED/
0x100 后 wrap+recovery、END 时 phase0 先 stamp、清
三寄存器、wrap 后按期望长度（phase0:7、自适应
phase2/3:1、其余 2）双长度寄存器校验，不符或
phase>5→recovery、phase0→p3、其余 NEXT+advance。

18000 次调用 6 条路由全覆盖（kick 7290、stock 3109、
wrap→recovery 5374、wrap→advance 1614、stamp→wrap→
recovery 371、stamp→wrap→p3 242），事件寄存器清零
语义逐次一致。wrap/stamp 为记录桩（AUDIT328/316 已
建模），recovery/advance/p3/stock 为钩子尾停，kick
与 NEXT 真实执行。固件不变，池 33B/8B。
