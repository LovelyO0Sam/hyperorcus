# CFG182 — 配置器 1.82 SensorArm occupied 重试

W293 起 arm 状态 0x16（SPI BUSY 占用）可达，属瞬态
原厂写在途；SensorArm 重试白名单加入 0x16（与
0x13/0x17 同列，5 次退避），0x14/0x15 同步失败仍
立即停止。exe 本机无 csc 未编译；Windows 上
`build_driver.py --v182` 后跑 `test_r1_v182.ps1`。
