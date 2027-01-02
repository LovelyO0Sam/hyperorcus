# AUDIT425 — adr/ldr label 截断守卫（工具链）

汇编器探针第 4 轮（label 形式）：cbz label 已有
strict 守卫、beq/b/bl label 精确加宽，但 adr
label 超 imm12 mod 4096 回绕（+6000→addw
#1904、-4092→subw #0），ldr/ldrb label 超 PC
范围返回错寄存器/偏移字节。assemble() 现
拒绝 store label 形式，并以 bl-label 变体重
汇编逐个核对 adr/ldr label 目标与 ldr 寄存器
（对齐填充位移按总长度差修正）。范围内
label 形式不受影响。W293 哈希不变，池
33B/8B。固件不变。
