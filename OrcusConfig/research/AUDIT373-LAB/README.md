# AUDIT373 — getXY 序贯排空差分（纯测试）

AUDIT291 只扫单次 pop；本代 3000 个随机环（read
槽、深度 1..8、token nibble 0..15、XY 极值、armed
模式、latch 字节含 128 blocked、drain 计数预置近
回绕）经真实 getXY 反复 pop 至空，逐次与模型比对：
目标 XY（armed mode3 才 ssat 合并连续同 token
backlog）、剩余计数、read 槽越过最后合并槽（stock
尾推进）、latch token 更新（SAMPLE=128 时抑制）、
drain 计数 HW+140 按合并数 u16 回绕、rc 0。共
12757 次 pop 全一致。空队列 get 不测：stock 前缀
走 wait-list 等待（worker 超时路径）。固件不变，
池 33B/8B。
