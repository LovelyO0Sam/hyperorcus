# ZERO-MOTION-OBS-E1 · 独立实验鼠标固件（已离线打包，未刷机）

本次用户授权准备实验固件，未授权自动刷写。完整的 MOTION/相位证据见 [PHASE_REPEAT_RESULTS.md](PHASE_REPEAT_RESULTS.md)。用户当前实机是 ZERO β7 相容，E1 基于本地真实、哈希核对的 β10，不是正式 β11，也没有实现/开启 SensorLock、曝光锁相或 RF 相位控制。不得将寄存器读取或 P0.08 运动相关性宣称为曝光帧同步。

## 独立交付物

- release/ORCUS-H20-8K-MOTION-OBS-E1-MOUSE-ONLY.zip，2941866 B，SHA256 7dab7b753188b23c4713b320a20b924f7d1674bc4e69ceb3891ac1d285866f2a
- release/MOTION-OBS-E1/ORCUS-H20-8K-MOTION-OBS-E1-MOUSE-ONLY.exe，SHA256 6dc8555387da150fe73eba14de7edde1052def209a00954030a1e7bbd4c9e013
- 唯一嵌入 E1 鼠标 HEX SHA256 6b84e0e3c83451490c3525e61a06640bfb8a4c99479bf77ea798a5b64069f412（没有单独裸HEX交付）；无接收器或bootloader替换镜像。
- recovery-beta7 中已核对原发布哈希、嵌入HEX、原官方Updater不变、手动Update模式、归档完整性的 β7 恢复EXE：SHA256 2cedb91912d54a46837ef5b8a3922e4151b4b081d23c12cdbf7b5cff59638067。实机恢复未验证。
- READ-FIRST 说明、E1-manifest.json、SHA256SUMS.txt、read-only-tool；勿自动调用安装器。原始厂商Updater保留原样，SFX与嵌入归档测试/往返字节验证通过，经独立zip重检所有文件完整性。
- 正式β10与原厂三镜像保持哈希与字节不变。接收器在本次内存构建中完整测试但未打包。没有打开Updater、进入设备bootloader、执行任何实际刷写或改变当前鼠标配置。

## E1 实验入口

与原程序不同之处是唯一新增 SLZ1 group1 GET 0x96、extension op51 (decimal 51 / 0x33) 的一次性观测。只有 target0、profile0、精确长度8、nonce32非零和魔数0x00D7 全部满足才进入；SET、未知/无效参数、错误设备版本、无线状态、report timer或sensor非ready拒绝。没有持久使能配置，不创建后台任务、不挂钩 motion/SOF/RF IRQ、不占用15B状态余量；用户显式发送该GET才采样。命令原生线程 0x0E07249C，创建路径0x0E070C0C–0x0E070C32栈0x400 (1024) B；线程外层固定帧88B，原SLZ handler固定24B，实验路径另8B，直接路径总峰值32B（仿真），函数返回栈完全恢复。实际栈高水和硬件异常仍未测。

采样器使用本机 GRTC 0x5F99C770 的两次有界读取包围 P0.08 电平，确认低位回卷对应的高位且差≤8 tick；读前、读后分别检查有线、timer ready、sensor ready，任意失败不写响应数据，仅返回拒绝。成功才写入现成64-byte PACKET的对齐有效区域：payload 30B=profile/op/nonce/magic/schema=1/12B压缩夹取/raw GPIO_DIR/raw PIN_CNF[8]；没有常驻实验状态或并发reader共享区。原有command线程串行处理，host读nonce必须匹配。普通配置和原厂 GPIO 诊断保持原语义，原正常配置ABI/β10标记不变。

实际GPIO0 DIR=0x5F938010、PIN_CNF[8]=0x5F9380A0（公开 Nordic 头文件中的已知定义）：只读取且不改变 P0.08 当前方向和输入连接。原厂已使用同GPIO端口的相邻PIN_CNF读路径，P0.08 的具体访问权限/所属硬件核仍待明确授权手动刷入后首个低频读取证实。不能由仿真保证外设读取不会故障或实际板级信号用途；如出现设备异常停止而不是重复试读。读取工具拒绝非β10/E1相容设备，匹配schema和nonce，有界5秒进程超时，不自动重试。

## 可复现的布局和验证

phase_obs_firmware.py 先重建β10并逐字节核对发布哈希，再独立两遍链接（初次新请求固定拒绝，第二遍才链接真实目标）。只用既有已证实recipe池，结合之前全局已分配不可变literal共享，再把原启动配方记录从冗余index/reg/value变为index/value、紧凑描述符和唯一显式index64寄存器特例。合计减少69B描述/增量数据、保持每次 SPI 事务寄存器/值/顺序；不移除调试入口、不利用未验证FF/00空白。实际新命令handler 0x0E0878EC、gate 0x0E08746E、sample 0x0E08784C。原已证实池剩32B、最大10B。

新GET 29组真Thumb内存回归通过：正常和跨低32/52位回卷、拒绝/格式/目标/SET/状态/宽度错误、三种采样中途有线/timer/sensor状态变化拒绝且随后显式正常读取，nonce响应、失败不写payload、CPU RAM写集合仅限原64B协议buffer和栈，不占队列尾、不MMIO写、不背景读。原 GPIO 4组验证，原SPI 96组、ABI 42组及所有已有启动/睡眠恢复、持久化、去抖、运动路径、有线/无线、各回报率原有全套回归完成。1/2/4/8k旧wired模型修正次数和相位误差逐项相同，USB/SPI入口指令仍21/16，原radio倒计时路径仿真34→32条指令；并非实机微秒收益。47项离线phase单测全部通过。

复现（在项目根；已存在发布输出时 packager 拒绝覆盖）：
- D:\SuperLamzu\.venv\Scripts\python.exe -B phase_obs_firmware.py：内存重建校验，不输出HEX。
- D:\SuperLamzu\.venv\Scripts\python.exe -B phase_obs_package.py：重新执行上述校验后仅生成独立E1鼠标手动Updater及恢复副本（需新的独立发布目录才可生成）。
- python -B -m unittest discover -p "test_phase*.py"：47项。
- 用户授权手动完成E1升级并确认正常输入后，首先运行 read-only-tool/obs_e1_reader.py --once 一次；不要用正常驱动自动轮询，也不要尝试未授权或未知寄存器。

下一步是用新GET真实校验 P0.08 方向、输入连接、时钟区间与访问权限。如能获取真实高频帧边沿和安全事件路由，才能进一步研究逐帧反馈；不能把当前5Hz主机读取或新的GRTC观测单次响应当作逐帧时序。E1不承担任何无线闭环或曝光控制动作。本次实机β7仍未更改，刷入由用户自行决定。

## 2026-12-25 实机 E1 首次只读观测（后续记录）

用户手动运行 E1 鼠标专用 Updater 并报告 PASS。此前「未刷写」只描述打包当时；其后核对 release/MOTION-OBS-E1/read-only-tool 内四个文件的 SHA256，再以 obs_e1_reader.py --once 执行一次已授权的 E1 查询（exit 0，未重试、未自动刷写或写配置）。设备 37B0:0042、USB bcd0401、IF2/usage ffff、65B feature、原厂版本 0.0.1.9、有线，查询身份与基线一致，独特 nonce/schema 响应与 E1 兼容，不等于全镜像认证。保存的为当时解析器输出转录，非原始 HID 字节：backups/e1-live-observation-20261225T0442414432080Z/parsed-reader-output.json。

- 实际 GPIO_DIR=0x000000BC，P0.08 bit8=0；PIN_CNF[8]=0x0000000C，方向输入、输入缓冲连接、上拉、SENSE 和 CLOCKPIN 关闭，本次电平高。此前运动/抬起受控试验支持有效表面运动关联，但不能确定这就是每个曝光帧的反馈。
- GRTC 两次计数 32393966/32393967，相差 1 tick，仅为此次 GPIO 读取时基包络（标称约1微秒，非实测时钟校准）。31.1ms 为带固定等待的主机请求总耗时，不是运动延迟、帧周期或边沿时间。
- 没有自动刷新/连续轮询。GPIOTE/DPPI/CC 资源实际权限或占用、时钟桥接、逐帧关联以及实机稳定性均未由此次读取建立。下一步见 PHASE_EDGE_NEXT.md；不改变安装包及正式β10。