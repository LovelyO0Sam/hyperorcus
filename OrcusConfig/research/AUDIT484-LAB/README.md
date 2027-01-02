# AUDIT484 — 分支标签/ldrsb-pld-vldr/quad/value 守卫（工具链）

汇编器探针第 15 轮：普通分支到远标签/符号
静默回绕（bl/b/beq/blx 经 .rept+.space 远跳、
bl/b 符号远目标；此前仅验证绝对 # 与
label+offset，cbz 跳下一条指令编码 +4）、
ldrsb/ldrsh/pld/pli/vldr/ldrd 远标签错
寄存器/偏移（vldr 远形式甚至解码为 ldc）、
strd/vstr 标签存入回绕 PC 偏移、.quad/.8byte
数值 ≥2^64 使 Keystone 挂死、<-2^63 回绕、
.value 标签发零、rfeia/srsia/srsdb 后缀与
legacy f* 双精度形式（fldmiax {d0}、faddd、
fmdrr）绕过 A-profile/VFP-double 守卫、
cbz/cbnz . 编码 +128、ldrd Rt==Rt2、移位/
除法立即数表达式回绕（#1<<-1/#1<<64 编码
#0/#1、(0xffffffff+1)/2 编码 0x40000000、
-5%3 编码 -2）、macro/if/rept 内分支标签
 绕过目标验证、零字节输出源（.if 0、
.ifdef、空 macro/rept）静默丢代码。修复：
分支目标逐项验证（.word 哨兵取标签地址，
bcc/bcs 同义规范化）、adr 验证扩展到
ldrsb/sh/pld/pli/vldr/ldrd（含 ldc 解码）、
其余拒绝。assemble() 拒绝全部 45 形式；
23 精确形式（含已发布 strd r0,r0、flds/
fadds 单精度、b/bl/beq .、范围内 .quad、
#(1<<32)-1）字节不变。W293 哈希不变，
池 33B/8B。固件不变。
安全警告不变：**W273/W274/W276 不要刷**。
