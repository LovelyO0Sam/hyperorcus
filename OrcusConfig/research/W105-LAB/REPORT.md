# W105 · 原厂捕获资源、SPI 事务和校准恢复

本目录为离线研究。未操作设备寄存器，未发传感器命令，未修改启动配置，未刷机。没有产生可开启硬件路由的固件。使用原厂 1.9 CPURAD、W102 和 W104 内存重建版。执行 python -B verify.py，结果见 verify.log 和同名 JSON。所有外设页、队列、校准响应和等待函数均为仿真条件，计数不代表设备故障概率。

## 1. 原生资源查询
stock.py 和 resources.py 使用 38 条历史 W64 GET，校验 3 个 CSV 散列。每条快照的位图相同。人为假定空端点与可访问权限，在仿真内回放原厂 GPIOTE 申请、GRTC CC 申请、GPPI 连接与释放。原厂选中 GPIOTE130 输入 4、DPPI 3 和 GRTC CC14。38 次正常，190 次故障注入。清除失败保留隔离状态，不能宣称硬件回退成功。实际没有产生边沿或测得时间戳。
原厂 0x0E07C8DC 对 GPIOTE130、GRTC、TIMER132 分别返回 0x0E089DA4、0x0E089DBC、0x0E089DD4。TIMER130 八个 COMPARE、SPIM130 START 和 END 均返回 0。未把零记录传入连接函数。这限定原厂软件分配器的支持范围，不能据此推断芯片无此功能或某通道已授权。
[HyperDrako dev](https://gitlab.jaceee.dev/open/hyperdrako/-/tree/54d2896430812595195869ed84557678c38374e3) 的 plan/63 和 fw/motion/mouse_motion.c 使用不同板的启动配置及 P2.07 片选。fw/mouse/settings_cmd.c 的只读状态为其定制命令，依赖已知板表，原厂 ORCUS 与 W102 没有证实该接口。不能用它判定本机资源。ORCUS 的 TIMER132 在既有回放为 800 计数且可能停启改期，不能使用上游固定模 100 算法。
## 2. SPI 时序
cs.py 执行原厂 GPIO 助手和同步 SPI 代码，模拟完成通知。三个镜像共 21 组。读取 0x6C、0x02、0x15 均为同一片选内两次单字节 START/STOP，写寄存器为单段双字节。全局每段独立 CS 会破坏前者。定时读仅能在普通运动事务独占时考虑，必须保留所有控制、启动、校准路径的原始选通信号。没有在设备发出 C041/C040。
contract.py 探索 24 个抽象状态、312 条转换。周期比较可导致同一描述符两次启动，取消后仍可有在途事件。模型要求一次触发和可靠排空确认。超过一个边沿丢弃，等待完成期间故障不释放总线。两项硬件保证、独立边沿计数和实际排空机制均未证实。
## 3. 停帧与重启
calibration.py 从原厂 0x0E07F078 开始，初始化脚本末写 00:22=01，随后 0x0E07F0DE 传入 1000 给忙等待，再读 00:6C。总间隔还包括读事务和调度。前 45 次任一次返回 80h 才走成功分支。第 46 次先判超时，写页 14h 的 6Ch 为零并回页 0。三版 141 组操作顺序一致。不得挪用 0x6C 作运行中曝光探针。[HyperDrako plan/73](https://gitlab.jaceee.dev/open/hyperdrako/-/blob/54d2896430812595195869ed84557678c38374e3/plan/73-review3-followup.md) 的 PAW3950 校准间隔和帧长关系不直接外推给本机。
burst.py 验证 2048 组原厂运动解码。recovery.py 对 3 个镜像各 96 组独立事件和起始计数复核。chain.py 串联回调、调度、事件 10、工作线程和初始化，三版每版 112 组。其余门禁就绪时首字节 bit5 为 1 且次字节 B7/BF 走正常读，异常经事件 10 重启。零初始失败计数下连续三次超时进入复位分支，仿真在复位入口前停止。第二或第三次成功也清零计数并请求八项配置恢复。请求被桩替代，不能证明物理配置完成。正常静止不能仅凭没有 MOTION 触发重启。
## 4. 参考复核与无拆机边界
[PureSync](https://github.com/shaiuxx/WLMouse-Beast-X-V2-PureSync/tree/14ae0b6806671271c35418093a5432686d6583fe)、[V3](https://github.com/Qiye-Theideamaker/ViperV3Pro-OpenConfig/tree/a9a24e48fd6953bcd3ecd6a2b017312a11182c02)、[V4](https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig/tree/0e6755004a741f1e99e2afa79c5744ff5e336b67) 的 HEAD 与既有审查版本一致。另一 [V3 工具更新](https://github.com/qimosakuyu/ViperV3ProFirmwareTools/compare/93a6f7ed17fb177e60e2b2134d048ff30aaf9f48...a075e552975f452791a0de5c3b0c19247c747b81) 仅修改构建脚本。上游的时序门控、MOTION、传感器配置不能互作曝光证明。
无拆机继续需要板厂的资源归属或受支持的只读导出，以及该传感器逐帧标记和调相接口的定义。USB 运动回报、软件采样、状态有效位无法替代这些证据。未启用无线端反馈。W104 软件诊断不会改变这里的路由查询结果。
