# W125 有线输入检查
用于 ORCUS H20 有线 37B0:0042。基于 Qiye-Theideamaker / https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig 和本地 W119，非商业研究。
运行 OrcusCheck125.exe，点击开始后保持窗口前台，在窗口内画圈并依次按下松开五个键。20 秒内两个轴分别至少 10 个非零输入包，五键各至少一对且无重复按下、孤立释放或未松开。失焦、设备变化或首尾状态不匹配会取消。请另行报告体感卡顿。
仅统计匹配的 MI_00 Windows Raw Input。有线 MI_02 仅发送 W119 状态页 GET。无后台监听、无轨迹保存、无设置写入。只检查基本功能，不验证传感器停帧、光学相位、回报率或设备延迟。--test 仅离线，--status 只查当前有线身份及状态。请关闭其他 HID 面板再检查。
