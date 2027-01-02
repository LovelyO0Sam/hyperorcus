# AUDIT383 — 立即数/位域截断守卫（工具链）

Keystone 静默截断 32 位范围外立即数（movs
r0,#0x100000000 编码为 movs r0,#0，ldr =value 池
字同样回绕），且接受 ubfx/sbfx lsb+width>32
（UNPREDICTABLE）。assemble() 新增守卫（Keystone
调用前，只拒绝不改字节）：#imm/=value 超出
[-2^31,2^32) 拒绝，位域 lsb+width>32 拒绝；边界值
与普通形式放行。AUDIT351/352/360 守卫回归全过，
W293 HEX 哈希不变（20b82069…，池 33B/8B）。
固件不变。
