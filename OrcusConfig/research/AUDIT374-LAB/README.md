# AUDIT374 — putXY 序贯生产者差分（纯测试）

此前无 putXY 功能测试（AUDIT309/323 为静态扫描）。
本代 3000 个随机环（read 槽、初始深度/token/XY）
经真实 putXY 随机 put（无 waiter 直环路径），共
22936 次逐次与模型比对槽 XY、token nibble 字、
计数、read/write 槽、rc：有空位存 write 槽；
满环仅当新 token=5、末槽 nibble=5 且双轴和恰好
fit s16 时合并进末槽（不饱和），否则回收最旧槽
存新项、计数保持 8；畸形队列字段（capacity≠8、
count>8、满但 read≠write）为 no-op。确认 token
字节整体移位写入 nibble 字，255 会溢入高 nibble
（真实 token 仅 4..7/128，不受影响）。waiter 在场
的直接交付（stock 尾）未测。固件不变，池 33B/8B。
