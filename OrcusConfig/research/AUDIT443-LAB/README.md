# AUDIT443 — DeliverySummary 门边界（纯测试）

常数自 SensorLockPage.cs 提取绑定 Python 镜像：
mode 字节须 3、配置字 w10>>8 稳定、秒数 (0,7)
开区间（NaN 被否定比较拒绝）、reads 1..60000、
decode≤reads+2、calls≤decode+9、wrap≤reads+1、
reset≤60000、增量 uint32 回绕、ok/busy 为 w11
双半字 u16 回绕。边界网格精确。驱动 exe 本机
无 csc 未编译。固件不变，池 33B/8B。
安全警告不变：**W273/W274/W276 不要刷**。
