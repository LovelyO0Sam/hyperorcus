# AUDIT321 — 实机残余验证清单（离线不能关闭）

刷 W293 + 驱动 1.82 后按序验证：

1. 驱动 exe：Windows `build_driver.py --v182` 后跑
   `test_r1_v182.ps1`（本机无 csc，未编译未运行）。
2. 冷启动：断电重启后 APPLY 前读 page8，应为
   phase20/U90/gain1、mode0（AUDIT296）。
3. Gate Period92 发布预算 23 ticks：比较 Period92
   vs 91 的 late-release bucket 增量，晚高峰采样；
   bucket2 在 92 明显增长则 guidance cap 到 91
   （AUDIT295）。
4. 点击/滚轮与合并运动顺序：有线 8k Raw Input
   时间戳，快速圆周+host stall 造积压时脚本点击，
   每模式 1000 次查顺序/丢失/重复（AUDIT291）。
5. 空闲探针接收器转发：有线 vs 接收器 Raw Input
   空闲报告率，探针开/关。
6. 曝光/帧锁效果：标记投票不等于曝光锁定证明，
   需光学/帧时间实测。
7. occupied 修复：原厂配置写在途时 arm 应返回
   0x16 并由驱动重试成功（W293/CFG182）。

以上均未实机验证，不声称实机效果。
