# AUDIT377 — motion_watch 精确差分（纯测试）

AUDIT350 仅笔记审计；本代把 watchdog 状态机转写为
模型，30000 组随机门控输入（大多通过偏置）× miss
计数，逐次比对尾部（exit/stock/release）、failure
字节、SPIM 写、stock 状态字节与 stock 调用：
armed（magic 对、mode≠0）立即 exit；bench 门
（stock 状态 6,1、DMA 描述符、命令字节 0x16、
回调指针）失败走 stock 且清 failure；miss<32 存
failure exit；inspect 门（SPIM 寄存器、NVIC
enable/pending）；END 在场走 pend（failure=192 或
208 上限、NVIC pend 写）；miss=32 启动 STOP
握手、33..192 等 STOPPED（48/192 retry、64 hard
reset、stopped 恢复调用+release）、miss>192
failure=31。motion_hard 与 stock 调用为记录桩，
尾部钩子停。全部一致。固件不变，池 33B/8B。
