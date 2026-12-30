# XA25 测试站与 ORCUS E4

| 站点 | 页面声明文件 | 字节 | SHA-256 |
|---|---|---:|---|
| [新](https://94eb6ed5.xbabctrl.pages.dev/) | [xa25v0303.fw](https://94eb6ed5.xbabctrl.pages.dev/xa25v0303.fw) | 22904 | cc76278275f189d7eea91acc3a5adb958b51a3e19a6c3b53b1db0c1fc4e44a3e |
| [旧](https://7951a246.xbabctrl.pages.dev/) | [xa25v1699.fw](https://7951a246.xbabctrl.pages.dev/xa25v1699.fw) | 20864 | e386bec93b5d8590fb3be9ece09467671b566558fa2971ccf7eff6a8ae243754 |

两个页面的 data-latest-firmware-file 指向根目录文件。旧站更新历史最高显示 v2.01，与其文件名不同。两站把下载的字节按 8 字节传给设备，错误码 3、4 分别说明解密与签名验证由设备处理。保存原包和网页的本地目录为 backups/xbab-test-sites。未得到可反编译的明文程序。

新版页面的 qt 函数把帧率选项保存在配置字节 6 的位 3–5，值 7 表示 SensorLock。启用时清除字节 5 位 3 的 Motion Sync，禁用手动帧率覆盖，要求高速 USB 和固件至少 v2.00。v3.03 更新说明新增双型号支持并改善重新落地时的跟踪。以上是 XA25 界面行为，不是 ORCUS 寄存器映射。不可据此直接写 ORCUS。真实反馈算法仍然未知。

E4 仅使用本项目 ORCUS β10 源码和已登记的 ORCUS 原厂包构建。执行 phase_obs_package.py --e4。工具与限制见 MOTION-OBS-E4-README.md。两个 XA25 文件均未参与构建。
