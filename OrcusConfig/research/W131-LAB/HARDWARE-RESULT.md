# W131 实机部署 2026-12-28 09:01 UTC+8
用户确认 W127 有线、无线四项通过。W129 上次无线停动检查窗口记录前段 11076、静止 0、后段 13398，提示预定时刻至首包 298 ms，段内最大相邻间隔 4.12 ms。包含用户反应、Windows 调度等因素，不表示传感器延迟。
唯一有线 37B0:0042，交流供电在线，W127 状态已核对。W131 固件 29 项与 W127 回退 7 项哈希匹配，Read131 和 Read127 离线测试均通过。更新器 SHA256 4d02efd9e9410393be0d37ae2f849d13fcbdb2c389dd75f3c549f2751707308d。窗口 ORCUS-H20-W131 PEEK16 WIRED，Device Connected 37B0_0042。仅点击一次 Update。Bootloader Mode、Verify、PASS / Update Finished / 100%，升级器已关闭。
刷后 0042、0036 及各接口均正常。Read131、W133 状态读取和 W132 只读配置结果见 installed.log。0x0131，档 1、8000 Hz、档位 1、3200 × 3200、sensor 4、sleep 1500、speed 3 与刷前一致。未写设置、接收器或安全权限。发布包 manifest 中 hardware_tested=false 为打包时状态。
尚需 W133 有线、无线综合操作。真实延迟和曝光未测。SensorLock/FrameSync 未实现。工作线程积压时的重复样本仍为离线风险。详见 TIMING.md。优先回退 release/W131-RECOVERY 的 W127。
后续用户确认两轮均通过。有线无线均无卡顿、漏键，静止后重新移动未感到迟滞。此为主观验收，未测量曝光与延迟。
