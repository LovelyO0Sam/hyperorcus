# AUDIT410 — 汇编器探针第二轮（纯测试）

偏移/移位/立即数形式再探：寄存器偏移移位 >3、
modified-immediate 图案、imm12 边界、exclusive/
table-branch 形式。有效形式 capstone 回环精确，
无效形式全部报错，无新静默截断，不加守卫。
固件不变，池 33B/8B。
