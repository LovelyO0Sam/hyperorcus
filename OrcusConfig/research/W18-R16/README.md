# ORCUS H20 8K W18 与 CRYSTAL 8K R16 测试指南

非商业研究版，基于 Qiye-Theideamaker / ViperV4Pro-OpenConfig。仅匹配 37B0:0042 鼠标和 37B0:0036 接收器的 0.0.1.9 基线。未上机，更新有设备失联风险。保留独立回退包和备用输入设备，记录原有配置与配对状态。先核对 SHA256SUMS.txt。更新器需手动运行，一次只操作一个设备，更新期间保持供电。

## 顺序

1. 先留存原组合数据。单独手动更新 R16 接收器，检查与旧鼠标的普通收发。然后直连鼠标，手动更新 W18。不要交叉使用鼠标和接收器安装器。
2. 重连后确认默认移动、长按、释放、滚轮、睡眠恢复正常。分别设为 8000 Hz，关闭其他配置程序。在解压目录 PowerShell 中逐行使用下列命令。切换实验前先 off，复查状态后再启用。W18 采用精简原厂分支，未带入 W17 全套高级配置，不能使用 W16 控制器。
3. 先测有线。保持鼠标在垫上运动，读取两次 status。

       .\W18-Control.exe usb status
       .\W18-Control.exe usb wired
       .\W18-Control.exe usb status
       .\W18-Control.exe usb off
       .\W18-Control.exe usb status

4. 无线时断开鼠标数据线，仅连接一只已配对接收器。优先测 observe。此档会启动无线逐帧控制和观测反馈，保持原射频周期。若身份、回包或版本检查失败，不要跳过检查。若 observations 不增加，先排查空闲上行包、回报率和 SOF，不要据此判断相位已锁定。

       .\W18-Control.exe rf status
       .\W18-Control.exe rf observe
       .\W18-Control.exe rf status
       .\W18-Control.exe rf off
       .\W18-Control.exe rf status

5. 只在上述组合稳定、确认反馈可达后对比 pll。目标可填 40 至 96 的整数，省略时为 64。每次只改一个变量。此数是接收器软件观测相位的实验目标，单位 µs，并非端到端延迟或已标定的 USB 最佳提交点。

       .\W18-Control.exe rf pll 64
       .\W18-Control.exe rf status
       .\W18-Control.exe rf off
       .\W18-Control.exe rf status

## 读数与停止条件

active、compare、timebase 均为 1，fault=0，cycles 持续增长表示本地完成调度。status 为 0 空闲、1 等待、2 恢复、3 已配置、4 锁止。mode 表示最后选择的档位，1 有线、2 观测、3 校相。cycles 和 exits 为上电以来累计值。observations、longer、shorter 在新会话清零。fresh=1 表示最近收到合格观测，phase_us 为最近值。两种校正计数只记录软件写入。status 读取会占用无线配置通道，请勿用高频循环读取。

低质量、抬起、重复静止、丢参考、比较超时或切换连接会退出逐帧并请求后台恢复。off 后确认 active、request、queued、snapshot、compare、timebase 全部归零。fault 可能保留。若长时间 pending、锁止、停止移动、漏报、重连异常，请停止测试，断电重连并保持实验关闭，必要时按独立回退说明处理。缺失 DMA END 或 STOPPED 时不强制释放总线。无中断时软件看门狗不能推进。没有自动重启或自动刷写。

## 实现与限制

W18 保留 W16B 两次控制写、保持 CS 分段 DMA、质量门控和寄存器恢复。目标比较点为 46、50、91、96、106 µs。无线以原生状态 8 时隙回调代替有线 SOF，按 W17 的误差分级复测本地相位，移入发送队列和组包快路径。实机时隙状态、SPI 余量和无线控制转发均未确认。

R16 保留 R15 队列与端点路径，用被动 GRTC 采样替换旧 TIMER131 软件捕获回调。默认会采样 SOF，只有匹配的 7 字节 A8 空闲上行请求才开启最多 255 个 SOF 的反馈窗口。没有新的请求时会到期。8K 下按时间窗口抽样，仅扩展空闲 ACK，普通数据优先。连续运动缺少空闲包时可能收不到反馈，长 ACK 也可能改变空口耗时。接收器识别请求标记不等于设备认证。两端都不以原生 0xAA 队列作为反馈生产者。

鼠标对有效时标去重、检查新鲜度、计算环形误差。同向至少三次且累计值达阈值后才可能把一个射频周期改为 124 或 126 µs，死区 ±2 µs，至少间隔 32 次合格时隙回调。校正沿用原生比较及恢复路径。丢失反馈时不继续积分校正。时间戳位宽有限，不能排除长延迟回绕。未验证真实无线调度器是否及时恢复、重试是否挤占时隙。它是离散反馈实验，不具备硬件 CRCOK 锁存、独立曝光证据或经过实测的 SensorLock 等效性。

offline.json 中使用真实 Thumb 分支、模拟 MMIO 和队列桩。无线槽和 ACK 入口由测试脚本驱动，模拟每槽可发空闲请求并将校正量作用于下一次观测。未模拟实际射频竞争、IRQ 抢占、晶振及接收器 USB IN 时间。建议同一时基记录 USB SOF/IN、无线包边沿、SPI CS/SCK/MOSI/MISO，各档比较 P50、P95、P99、漏轮询和重传，并保留 status 输出。
