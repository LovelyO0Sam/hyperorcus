# W51 / R27 离线回归与硬件边界

## 归属调查

原厂 CPURAD 域表将 GPIOTE130 映射到 DPPIC130，将 GRTC 映射到 DPPIC132。模拟原厂跨域申请返回通道 3，GRTC 本地分配顺序为 15、14、13、7。Zephyr 公共默认配置也把 3 列为 130 的 source 和 132 的 sink。两者都不能证明实际板级的所有权。官方参考见 [CPURAD](https://github.com/zephyrproject-rtos/zephyr/blob/main/dts/arm/nordic/nrf54h20_cpurad.dtsi) 和 [CPUAPP](https://github.com/zephyrproject-rtos/zephyr/blob/main/dts/arm/nordic/nrf54h20_cpuapp.dtsi)。

owner_gate.py 校验本地 Nordic 头文件中的 OWNERID、SECATTR 和 LOCK 字段位置，分别核对两端 DPPI、GPIOTE 通道、GRTC CC、桥、引脚、独占和空闲证据。32 组合成授权通过，992 组冲突被拒绝。SPU 权限锁定位不代表通道空闲。没有来自这只鼠标的真实授权记录。接收器 CPUAPP 只属于接收器。

edge_epoch.py 使用原厂分配器和 Thumb 时间戳读取程序，在模拟内存验证 768 组组合，96 组满足单边沿条件。跨核租约、通道冻结确认、边沿计数、时间戳和路由读回均为模拟输入。单个事件锁存无法区分多次边沿。发布镜像没有启动此路由。继续验证需要匹配的鼠标侧资源配置或同一启动周期的权限与占用导出，以及 MOTION、SPI CS/SCLK、USB 或无线时间参考的同步抓波。还需验证边沿和真实曝光的关系。

## 固件修复与代价

- 原厂 0x0E07C22C 在申请失败时可能用旧输出字节误释放通道。复现时，已有通道 3 的位图从 F7 错变为 FF。W51 的 0x0E07C2FE 分支仅跳过未成功获得的第三项释放，保留前两项的正常回滚。该修复也作用于实验关闭时，未做硬件验证。1024 组旧值和 256 组第二项竞争通过。
- Sense 的 LH 计数高字节和 Track 的 U 状态共享偏移 91。60 组注入中 W50 有 34 组出错，W51 全部通过。9 组冲突启动被拒绝，必须先关闭才能切换。无线扩展帧期间不累计执行器票数，释放后需重新满足连续反馈条件。
- 192 帧 W50 对照，SPI 序列及发布运动一致。无线 Sense 在失锁时不再把 LH 计数高字节覆盖为 25。常规 Track 的 50 微秒分支少 1 条 Thumb 指令，校正帧总计多 12 条，恢复帧多 15 条。普通、Sense 和 Probe 对照的定时器轨迹指令数不变。未测实际延迟。
- 面板 103 项检查、124 项 Python 单测通过。另将 W49–W51 三版 Thumb 会话回复交给 C# 模拟传输，27 组启停全部通过。无线外层目标和原厂配置由测试桩提供，不能代替真实 HID 抓包。启动、停止均只写一次，随后最多三次只读确认。
- 原厂 CPUAPP、R27 CPURAD 与 W50 配套镜像哈希一致。没有自动刷入。默认关闭实验，不能宣称硬件 SensorLock 已完成。
