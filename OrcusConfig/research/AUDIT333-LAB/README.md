# AUDIT333 — auto worker 死代码确认

hw167 worker/cancel 代码不在当前镜像分配中（manual start 路径，THREAD 入口为 dispatch）；其重试状态表含 0x10/0x12/0x13/0x17 无 0x16，但不可达，不做 W294。occupied 重试已由驱动 CFG182 覆盖。固件保持 W293。
