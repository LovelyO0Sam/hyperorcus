# AUDIT437 — text/incbin/leb128/八进制/align-fill 守卫

汇编器探针第 7 轮：.text 使 Keystone 段错误、
.uleb128/.sleb128 label 使进程 abort（大值挂死）、
.incbin/.include 静默发空、前导零字面量按八进制
读（#010 编码 8）、.align/.balign fill 值截断
为字节。assemble() 拒绝全部；.data/.global/
.thumb_func/范围内 fill/十进制与十六进制字面量
不受影响。W293 哈希不变，池 33B/8B。固件不变。
安全警告不变：**W273/W274/W276 不要刷**。
