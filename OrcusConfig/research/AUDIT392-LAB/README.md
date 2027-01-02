# AUDIT392 — snapshot_words + stamp210 精确差分（纯测试）

snapshot_words：10000 组随机索引表（count 1..12、
索引 0..63）与随机 HW 字，目标 r4+16 按序收到
HW[index]，count 外字节不动。stamp210：5000 组，
TIMER+0xD4 清零、HW+56=TIMER+0x554 捕获值，
HW/TIMER 窗口其余不变。全部一致。固件不变，
池 33B/8B。
