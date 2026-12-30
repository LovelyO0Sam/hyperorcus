# ORCUS H20 8K W19 与 CRYSTAL 8K R17

基于 Qiye-Theideamaker / ViperV4Pro-OpenConfig 的非商业实验。仅对应 37B0:0042、37B0:0036 的 0.0.1.9 基线。未在硬件上刷写或测量。先保留独立恢复包、备用输入设备与原配置。核对 SHA256SUMS.txt。每次只运行匹配设备的一个安装器，更新期间保持供电。

## 手动测试

1. 先记录 W18/R16 基线。关闭旧实验。单独更新标准 R17 接收器并测试普通收发。再用数据线直连更新 W19 鼠标。设为 8000 Hz，关闭其它配置工具。W19 不支持旧实验控制器。
2. 默认不开逐帧控制。先验证按键、滚轮、移动和唤醒。可选有线测试使用下列命令。所有命令都在解压目录的 PowerShell 逐行运行。

       .\W19-Control.exe usb status
       .\W19-Control.exe usb wired
       .\W19-Control.exe usb status
       .\W19-Control.exe usb off
       .\W19-Control.exe usb status

3. 拔下鼠标线，只连一只已配对的接收器。先测 observe，该档开启本地逐帧和无线反馈，不改射频周期。保持移动数秒，比较前后读数。查询本身占用配置通道，不要高频轮询。

       .\W19-Control.exe rf status
       .\W19-Control.exe rf observe
       .\W19-Control.exe rf status
       .\W19-Control.exe rf off
       .\W19-Control.exe rf status

4. 只在确认普通输入稳定、source=1、observations 和 cycles 都在增长、fault=0 时试闭环。第一个参数是反馈相位目标 40 到 96，第二个是相对于本地时隙的传感器调度提前量 0 到 5，单位都是 µs。默认 64、3。每次换档或更改参数要先 off 并确认退出。

       .\W19-Control.exe rf pll 64 3
       .\W19-Control.exe rf status
       .\W19-Control.exe rf off
       .\W19-Control.exe rf status

5. 同一端口、垫面、接收器位置及移动轨迹下，先固定 64 对照提前量 0、3、5，分别记录连续移动、急停反向、按住拖动、抬起放下、唤醒和重连。记录 P50/P95/P99、漏轮询、重传及前后 status。如果有逻辑分析仪，同一时基采集 SOF、USB IN、射频边沿、CS、SCK、MOSI、MISO 和独立传感器帧信号。目标值未按主机 IN 或真实曝光时刻标定。

## 判读

- active、compare、timebase 为 1 且 cycles 增长表示本地调度完成周期。status 为 0 空闲、1 排队、2 恢复、3 已配置、4 锁止。mode 为最近一次选择的档位，1 有线、2 观测、3 校正。
- source 为 0 无来源、1 标准 R17 软件时间戳、2 独立 R17C 捕获估计。fresh 是近期收到观测的指示。phase_us 为最近观测，target_us 为目标，slot_error_us 为最近本地相位残差，lead_us 为提前量。outliers 统计被拒绝的大跳变。longer 和 shorter 只统计软件调整次数。任何单一字段都不能证明传感器曝光锁定。
- 停帧、低质量、抬起、丢参考和超时会触发退出及恢复。off 后检查 active、request、queued、snapshot、compare、timebase 都归零。若持续 pending、锁止或输入异常，停止试验，断电重连，保持默认关闭并按回退说明处理。总线缺少 END 或 STOPPED 时不会强制释放。完全没有中断时软件看门狗不能推进。

## 实现边界

W19 用单/双样本运动包类型的高位请求反馈，长度不变，保留相对位移、按键、滚轮及 ABS 标志位置。R17 也识别带 W19 标记的空闲上行。每笔请求独立判断，不再要求先收到空闲上行或续租。约四个周期抽样一次，普通配置和原生 AA 优先，反馈仍需可用的下行 ACK。持续配置流量和丢包仍会造成观测空窗。仅将 W19 与对应 R17 系列配对测试。

W19 使用时隙回调跟踪本地计时器，整体移动 46/50/91/96/106 µs 的控制与分段 DMA 计划，保持原 SPI 间隔。初次按整数相位对齐，之后有 ±1 µs 死区。射频环按 125 µs 取环形差，拒绝孤立超过 12 µs 的相位跳变，观察失效后重新捕获。同向至少三次、累计误差达门限且相隔至少 32 次有效时隙，才尝试将单个周期改为 124 或 126 µs。校正后提前复查本地相位。没有直接检测光学曝光。

offline.json 为 Thumb 离线测试。无线入口与时序由脚本驱动，寄存器、队列通知、物理传输和实际曝光用模拟环境代替。每次模拟把周期调整量加到下一观测，不代表真实收敛。CRCOK 模型使用合成捕获值。标准 R17 不写新 DPPI 路由。独立硬件版另见 CRCOK.md。
