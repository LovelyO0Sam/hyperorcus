# AUDIT351 — 绝对分支/数据指令静默截断守卫（工具链）

同类汇编静默问题全查（窄分支/立即数/对齐/字面量池/
符号扩展探针）：Keystone 对多数立即数超限报错或正确
加宽（mov/add/cmp/ldr/str 偏移、移位、movw/movt、
svc/bkpt、ldrd/ldrex/pld、sbfx/ubfx、.byte/.long），
但以下静默出错，`superlamzu/common.assemble` 新增守卫
（只拒绝、永不改字节，历史镜像不受影响）：

- 绝对条件分支超窄范围（±254）加宽后目标算错：
  `beq #abs` 与 `beq.w #abs` 都错，标签形式正确。
  原守卫只查 `bl/b.w #abs`，现扩展到
  `b/bl/blx/b<cond>(.w)/cbz/cbnz #abs`，按助记符
  分键核对目标（blx 手工解码，含 4 对齐检查）。
- `cbz/cbnz #abs` 截断到 +126（标签形式由 AUDIT301
  strict 守卫覆盖）。
- `bl/blx #abs` 超 ±16MiB 回绕。
- `.hword/.short/.word` 超限值静默变零字节（数据消失、
  后续标签整体移位）；`.fill` 值截断。现做范围检查。

W293 strict 构建在新守卫下干净通过，HEX 哈希不变
（20b82069…），池 33B/8B。固件不变，无需刷机；
驱动 exe 本机无 csc 未编译（本代未改驱动）。
