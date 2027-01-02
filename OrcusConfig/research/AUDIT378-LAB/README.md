# AUDIT378 — motion_completion 精确差分（纯测试）

END 完成门：30000 组随机 magic × suppress 字节
HW+32 × 回调指针 r3 × 命令字节 × SPIM 长度寄存器，
逐次比对尾部（deliver/skip）、suppress 字节、exit
r2 与 discard 调用参数：magic 对且 suppress 置位
则清 suppress 并 discard（stock 调用后 skip）；
r3 空直接 skip；r3 非 native motion 回调直接
deliver（r2=0x2300bb78）；native 回调时命令字节
6/8 校验双 DMA 长度=cmd+1，不符 discard，其他
命令字节不校验 deliver。全部一致。固件不变，
池 33B/8B。
