# AUDIT354 — sync_enter 随机不变量扫描（Unicorn）

600 组随机 gate/adaptive/period(80–105)/legacy/
occupied/not-ready/写失败注入，对真实 W293
`hw_sync_enter` 镜像运行：占用 rc 0x16 零写且不释放
他人 BUSY；未就绪 rc 0x13 零写释放；成功 rc 1、
07:42 U 符合模式规则（连续 25/门控 91/自适应
period）、末写 resting bank 7；失败注入除轴重试对
外 rc∈{0x12,0x14,0x15} 且 BUSY 释放。全部通过。

附带修复 test_events293 历史重建段的 AUDIT353
已知故障放行（W274/W276）。固件不变，池 33B/8B。
