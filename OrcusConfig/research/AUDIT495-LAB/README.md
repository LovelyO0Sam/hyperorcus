# AUDIT495 — 池回收再评估+文档/索引普查 8

池：W293 空闲碎片图精确（33B 总、8B 最大、
一处奇地址 5B），95 alloc，相同 6B 后缀对
4 对（尾共享每对至多省 4B 且不增大 8B 最大
碎片——不值得新一代，结论同 AUDIT488）。
文档：AUDIT363–494 每 lab 有 README+RESULTS、
CHANGELOG 与 RESEARCH-INDEX 条目、无编号缺口；
CFG184–CFG191 完整。另修正 CFG191 测试的
Serialize 键正则（version=1 字面量，16 键
普查通过）。固件不变。
**W273/W274/W276 不要刷**。
