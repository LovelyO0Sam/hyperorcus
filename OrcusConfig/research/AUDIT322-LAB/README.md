# AUDIT322 — callee-saved 破坏普查（纯测试）

内部约定 r4=HW、r5/r6 多为 scratch；普查钉住每分配未 push 的 r4–r11 写集合，新破坏需评审。固件不变，池 33B/8B。
