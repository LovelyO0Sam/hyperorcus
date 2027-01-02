# AUDIT371 — control242 精确差分（纯测试）

probe 尾控制器按 kind 把 gate/自适应轮询路由到
edge281，其余走 legacy continuous 控制器。本代
40000 组随机 HW/DMA 样本逐次比对整块 HW、U 输出
字节、edge 路由 kind/period 与 exit r3：token 坏或
lift→reset kind0；motion 先 HW+72++ 再 kind1 路由，
plain 路径强/弱 XY 判定（任一轴 (u16+1)&0xffff>2
为强）、弱→reset、强→HW+81 饱和计数与 HW+83 rearm
窗口（HW+82=14/0、窗口内 period 减 gain 下限 80）；
empty→kind2 路由，plain 仅 HW+81 非零时 HW+68++、
HW+83 锁存；reset plain 把 HW+80..83 折叠为 U 字节
后 choose（period 变化才写 U 且 r3=1）。确认一处
语义：HW+83 rearm 时 movs r0,#0 清掉计数基数，
HW+81 重启为 1 而非续增。edge281 为记录桩。
固件不变，池 33B/8B。
