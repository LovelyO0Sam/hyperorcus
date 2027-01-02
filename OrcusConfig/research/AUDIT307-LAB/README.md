# AUDIT307 — 池回收候选评估（无收益，未做代）

候选 get280_j/tail280_j 的 b.w→b：反汇编确认 W293
中两处已是 2B 短分支（recipe279 narrowing），
hw167_run 24B 无填充。改 b 后池仍 33B/8B，仅 schema
字变化。结论：不做 W294，固件保持 W293。
