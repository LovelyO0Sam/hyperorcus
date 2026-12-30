# W118 鼠标实机部署 2026-12-28 08:16 UTC+8

W112 基线经用户确认通过、无卡顿。W125 窗口记录 59625 包，X/Y 38729/26860，五键各一对，异常及未释放均为零。用户授权刷入 release。
交流供电在线，唯一 37B0:0042，状态页 0x0112。重建 HEX 和发布目录 33 项、回退目录 6 项校验通过。使用 release/20261228-W118-ACCEPTANCE 下 W118-HOTPATH-QUEUE-WIRED 的鼠标更新器，SHA256 1a93348149a7f7fdccd90d849e2e4bd24f0a62a678ba30611302de1d29c1b78a。
确认 W118 BUTTON AUX WIRED 与 37B0_0042 后仅点击一次 Update。观察 Bootloader Mode、Verify、PASS / Update Finished / 100%，已关闭升级器。
0042、0036 及各接口状态 OK。W125 状态页 0x0118 map OK，Read118 status 独立读回见 installed-20261228.csv。W126 只读工具确认配置档 1、8000 Hz、档位 1、3200 × 3200、sensor 4、sleep 1500、speed 3 与刷前相同。未写设置、未刷接收器、未变更安全权限。
W118 尚待真人移动与五键复验。没有测量物理延迟、无线稳定性、曝光或 SensorLock。
后续用户反馈：W118 有线移动和五键验收通过，无卡顿、漏键。未实测无线、端到端延迟或曝光。
