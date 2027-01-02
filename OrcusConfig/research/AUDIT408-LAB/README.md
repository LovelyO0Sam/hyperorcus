# AUDIT408 — post-index 偏移截断守卫（工具链）

Keystone 静默把 post-index load/store 偏移按
256 取模（`ldr r0,[r1],#256` 编码为 #0、`#-256`
为 #-0）。`assemble()` 现拒绝 -255..255 外偏移；
范围内形式照常汇编，W293 HEX 哈希不变，
AUDIT351/352/360/383 守卫回归全过。固件不变，
池 33B/8B。
