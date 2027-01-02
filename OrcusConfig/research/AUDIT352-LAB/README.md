# AUDIT352 — 字面量池/对齐守卫（工具链）

- 字面量池超出 PC 相对 ldr 范围时，Keystone 只向
  stderr 打印 `out of range pc-relative fixup`，仍返回
  寄存器/偏移错误的字节。`assemble()` 现核对每条
  `ldr rN,=value` 实际从发出的池中加载该值
  （窄/宽编码基址均为 Align(PC+4,4)；宽编码未对齐
  基址曾使守卫在 fifo drain 的 `ldr r12,=0x23024000`
  上误报，已修正）。
- 奇地址汇编静默错位字面量池与分支目标，现拒绝。
- 符号扩展形式（ldrsb/ldrsh/sxtb/sxth/uxtb/uxth、
  asrs #31）探针编码正确，无需守卫。

W293 strict 构建干净，HEX 哈希不变（20b82069…），
池 33B/8B。固件不变；驱动未改、exe 未编译。
