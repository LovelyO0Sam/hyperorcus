# W104 有线诊断候选版
基于 Qiye-Theideamaker / https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig，仅限非商业研究。仅限 ORCUS ZERO H20 37B0:0042。未刷入。未通过硬件同步验收。接收器及 CPUAPP 不变。
View104.exe 默认选择在机 W102，只读。切换固件版本后需重新读取。PrepBench104.exe status 仅适用 W104。采样默认关闭，预算按 16384 次 Handler 调用计，静止时无独立墙钟超时。首次配对后时间或上下文拒绝即清零剩余预算，不重试。未配对另计。诊断停止与传感器停帧恢复是两件事。
counts.json 的 start 是到 START 写入为止的模拟指令数。关采样 102→97，开采样非抽样 125→122，抽样 154→151。不可换算成微秒。W102 旧实机数据不可作为 W104 实测。
rf_gap.json 使用独立 W88/R38 原生重放。双向调节各测 1、4、32、256、4096 个漏周期及排队、已应用两个时点。接收端超期后，过时队列在恢复边界被丢弃，已写的 124/126 在合格边界恢复为 125。期间没有模拟其它中断。无线代码未移植到此有线固件。
## 外部验证
python scope104.py capture.csv 读取同一时基的 time_us,event,mosi。每次片选 cs_low，所有时钟双边沿逐行 clk，cs_high 行包含完整 MOSI 十六进制。仅 16 开头的 7/9 字节事务按运动读统计。C041/C040 只标字节，不推断页号或执行效果。输入须从完整事务开始，时间分辨率须能区分边沿。motion_fall 为实测下降沿，exposure_end 必须由独立且经标定的曝光信号给出。连续运动下对照多曝光读窗，检查每帧与仅首次触发。输出 setup/wire/hold 为最小、中位、最大。光学间隔偏离中位数 30% 及以上标记异常，连续三次正常才记恢复，漏采也会触发。无参数为合成自测。
参考 W88 PURESYNC.md、W59 QY-UPSTREAM-FRAMESYNC.md、SENSORLOCK_CONTINUATION_20261225.md。PureSync 事务、V3 边沿、V4 分页配置、HyperDrako 逐读调节均不证明本机的实际曝光响应。还需匹配传感器文档、获授权的 GPIOTE 和 DPPI 资源、原厂 CS/END 互斥和故障回退，以及同基准 USB IN 和无线收发实测。禁止据此重启 W98。
构建脚本依赖原仓库 research 目录和历史版本。测试均为离线模型，status102.txt 为本机旧版只读记录。
