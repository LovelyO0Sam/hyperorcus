# W127 实机交接 2026-12-28 08:49 UTC+8
W118 基线 W125 原始输入 51150 包，X/Y 32273/23244，五键各 1 对，未释放及异常均为 0。用户反馈无卡顿或漏键。W118 为优先回退。
W127 仅刷鼠标。电源在线，USB 37B0:0042，升级前 W118。固件目录 28 项及回退目录 7 项复核通过，EXE SHA256 ff6c9fa09dbe7273df33a7aa96340f1e0dbf3de00a807474909884046a9a2c99。窗口 ORCUS-H20-W127 QUEUE16 WIRED 显示 Device Connected 37B0_0042。按一次 Update，经 Bootloader Mode、Verify、PASS / Update Finished / 100%，已关闭。
刷后 0042、0036 和各接口 OK。Read127、W129 和 W128 的只读工具确认 0x0127，详见 installed.log。档 1、8000 Hz、3200×3200、sensor 4、sleep 1500、speed 3 一致。没有改设置、接收器、权限或新增任何定时通道。发布 manifest 的 hardware_tested=false 为打包时状态。
W129 已打开。待用户运动、五键、停动恢复、有线及无线实际验收。暂无物理延迟或 SensorLock 结论。参阅 TIMING.md。回退 release/W127-RECOVERY 内 W118 或原厂鼠标固件。
用户随后确认 W129 有线和无线移动五键、停止与恢复共四项通过，未察觉卡顿、漏键或恢复迟滞。W127 作为已验收回退基线。
