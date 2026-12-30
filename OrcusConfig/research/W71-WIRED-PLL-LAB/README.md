# W71 / R27 有线软件 Timer PLL 短期实验
这是软件采样/USB相位同步，不是传感器光学曝光锁定。默认关闭，未ARM时不新增 Timer 外设读写，原厂115µs设置维持。显式ARM只申请16384个合格Timer IRQ（约2秒）；有线、8K、原厂TIMER130 ready、SHORTS=1、INTENSET=0x10000、CC3=0、CAPTURE3订阅与COMPARE3发布均为0，且有0–124µs的有效SOF软件时间戳才允许控制。仅在本次Timer IRQ捕获计数<60µs时改变CC0，取回后恢复原先CC3=0。目标Timer后处理相位75µs，周期121–129µs，±2µs死区；超期/STOP/参考失效则恢复115，遇原厂回报率变更、当前比较值非自有时交还原厂。硬件失去有效门控时不写未知资源，未归位债务保留直到原厂重配或恢复安全门控。复位后RAM状态清除。没有传感器新命令、GRTC硬件捕获/DPPI配置、安全权限写入或无线新控制。R27保持。
 
用户已允许验证完的release后独立刷入，升级时保持供电，W70和原厂回退均校验。刷入W71后先读取关闭状态和原厂功能；只有主动试验时点击面板ARM，观察状态、相位和所有权。试验期结束须确认owner=0、最后比较值115；STOP可取消租期。发生异常停止试验，不重复ARM或刷写。W71试验未实机完成前不宣称性能改善，更不能宣称SensorLock。
 
防变砖证据：原厂匹配Hal Nordic 2f5d4e5868ab573eac932fa4bc142565073c3c04/nrfx/mdk/nrf54h20_types.h NRF_TIMER_Type 定义 TASKS_CAPTURE 0x40、SUBSCRIBE_CAPTURE 0xC0、PUBLISH_COMPARE 0x1C0、SHORTS 0x200、INTENSET 0x304、CC 0x540，CC3各偏移吻合。原厂设备树TIMER130为6通道。未确认应用无法启动时的独立救砖，故仍有残余风险。
