# AUDIT428 — swp/lower16/数据 label 守卫（工具链）

汇编器探针第 5 轮：swp/swpb（仅 ARM 态）编码
成无关 Thumb 字节，.byte/.hword/.short label
操作数发零，#:lower16:/#:upper16: 立即数发
零。assemble() 拒绝三类；.word label 精确
地址、数值数据伪指令（含十六进制）、it/ite、
DSP 形式、ldrexb/h、ldm/stm 列表不受影响。
W293 哈希不变，池 33B/8B。固件不变。
