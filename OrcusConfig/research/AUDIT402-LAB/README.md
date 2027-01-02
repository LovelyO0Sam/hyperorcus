# AUDIT402 — write_delta 解释器精确差分（纯测试）

5000 组随机表/patch/count 1..70：compact inline
入口（LR-1 位移字节、[LR] count、0xE08 段 u16
表偏移），寄存器号取 registers255 表（count=64
偏移 +66、65 偏移 +1），patch 项（index|0x80 带
寄存器覆盖、否则仅值覆盖）按序应用，传感器写
序列与返回 LR=LR+disp+500 精确。固件不变，
池 33B/8B。
