# AUDIT388 — 配置器/固件一致性扩大（纯测试）

AUDIT361 之外静态机检：PackR1 界限与 cfg_set8
接受模型一致（phase≤124、period 80..105、gain≤4、
run 8..248 步 8、run40 编码 0）；PackR1Ex legacy
掩码（schema≥0x25d 为 0x03 否则 0x13、12/192 对、
highDpi≤4）；ParseR1 gate/adaptive 位与配置字
布局、mode 集 {0,2,3}、IsR1 上界=当前 schema
0x268；ProbePage 仅 GET 页 4/8、APPLY 页 8 SET
5 字节、停机页 15；build_driver 最新 v183、
软件版本字符串统一。驱动 exe 本机无 csc 未编译。
固件不变，池 33B/8B。
