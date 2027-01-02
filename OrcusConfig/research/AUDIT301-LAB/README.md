# AUDIT301 — strict cbz/cbnz 截断守卫（工具链）

Keystone 对超出 +126 的 cbz/cbnz 标签偏移静默截断，
已造成 W290 守卫与 W280–W292 occupied 两类 bug。
`superlamzu/common.assemble` 新增 env 门控守卫：
`HYPERORCUS_STRICT_CBZ=1` 时把 cbz/cbnz 标签分支替换为
同尺寸 `b label` 变体汇编，逐地址比较目标，不一致即
报错。历史重建不设 env 时字节不变。

build293.py 默认开启 strict，后续代继承。
验证：strict W293 构建干净；strict W292 被拒
（occupied truncation）；非 strict W292 照常构建。
固件不变，池 33B/8B。
