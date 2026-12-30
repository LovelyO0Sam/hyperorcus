# W134 实机部署 2026-12-28 09:18 UTC+8

用户已确认 W131 两轮通过。刷前交流供电在线，唯一有线 37B0:0042，Read131 状态 W131，W136 核对资源映射，W135 ReadOnly 读配置。发布目录校验见 folders.py。W134 升级器 SHA256 351544a2c213d2b4c9c719a487008cd76f7058fc6d5c37f4e5b39008b3fac745。升级器标题 ORCUS-H20-W134 FIFO WIRED，Device Connected 37B0_0042，仅一次 Update，Bootloader Mode、Verify、PASS、Update Finished、100%，已关闭。

刷后见 installed.log。W136 有线 0x0134 map OK，W135 仅读配置与刷前相同，档 1，8000 Hz，档位 1，3200 × 3200，sensor 4，sleep 1500，speed 3。鼠标和接收器接口均正常枚举。未写配置、权限、接收器。manifest 为打包时快照。回退 release/W134-RECOVERY 优先 W131。

仍待用户在 W136 中进行有线与无线两轮综合确认。配置回读不证明有线无线移动、按键或恢复表现。未实测积压、传感器曝光、端到端延迟、永久停帧或相位锁定。
