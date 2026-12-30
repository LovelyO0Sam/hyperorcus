# W127 / ORCUS H20 鼠标 16 字节队列复制优化
非商业个人研究。原作者 Qiye-Theideamaker，https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig 。仅限 ORCUS ZERO H20 有线 37B0:0042，原厂更新模式 0043。接收器不变。W118 已经用户移动和五键验收，回退见 W127-RECOVERY。请核对 SHA256SUMS、供电和目标，更新期间不要断线。Read127.exe test 仅测试离线夹具，status 仅读取有线 W127 状态，不能确认完整镜像。刷入后的实际结果另见研究目录。

## 变化
W118 的临界区内队列复制调用 0x0E06E9F2 对长度 16 单独执行顺序字节读写。保留原读写先后、次数和宽度，不假设对齐。其他长度跳回原函数。原队列、溢出规则、调度、权限及无线协议保持不变。为容纳代码，第一套既有脚本的表驱动常量写入从 116 对扩至 130 对，搬移诊断 GET，版本 0x0127。原有读取、修改、写回尾部保留。启动脚本执行耗时可能改变。第一版开发中发现的错误条件跳转已替换为局部条件转移和显式远跳，并固定反汇编目标检查。
## 验证范围
W118 对照 W127 的离线 Thumb 回放中，1024 种长度、重叠和偏移，16 字节少 31 条指令，其他长度多 3 条。2304 个运动报告场景中 864 个减少 31 条，其余不变，样例比例不能解释为真实命中率。另有 1475 个多类型场景、512 普通运动、48 取消与重获、320 SPI、96 生命周期、36 交错和无线 ACK 对照。96 条脚本轨迹和 6 个脚本 ABI 用例通过。耗时受 Flash、分支及调度影响，未测量物理延迟。没有启用曝光控制或修改 DPPI。此更新不能保证解决物理停帧。
复现脚本在 OrcusConfig/research/W127-LAB。先运行 verify111.py、regression.py、spi.py、timing.py、route_check.py 和根目录 unittest。只读工具使用 .NET Framework csc 编译 Read127.cs、Protocol.cs、WiredGetTransport.cs。
