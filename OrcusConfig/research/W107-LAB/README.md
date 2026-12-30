# ORCUS W107 有线诊断
非商业研究，基于 Qiye-Theideamaker/ViperV4Pro-OpenConfig。只适用于 ORCUS ZERO H20 37B0:0042，原厂 1.9 基线。安装会改写鼠标固件，接收器不变。诊断不写外设、不启用通道、不更改传感器命令、不挂接运动中断。第一条配置配方的前 116 次常量写改用循环，重放验证写入顺序和内容，物理间隔未测。固件内未启用 SensorLock。
Read107.exe status 读取第 0 页。route 先核对第 0 页再请求第 1 页。read 和 sample 分别获取 1 和 32 个第 2 页短窗口。保存标准输出 CSV 后可运行 python audit107.py 文件名。若版本不符、设备异常或路由查询被拒，不重复刷写。页间不原子。
第 0 页沿用 W106 的软件状态与 P0.08 电平。第 1 页在原厂驱动掩码、连接记录 31 和通道映射满足条件时，读取 DPPIC130 / 134 CHENSET、TIMER132 PUBLISH_COMPARE2、GPIOTE130 SUBSCRIBE_OUT5、CONFIG5–7，另含连接记录、P2.07 元数据及缓存状态。只查这条既有路径，不访问 DPPIC132/133、SPU、UICR 或空闲通道的配置。读取 CHENSET 返回使能状态，不能证明可申请某通道。SDK 为 Nordic sdk-hal_nordic 2f5d4e5868ab573eac932fa4bc142565073c3c04 的 nrfx/mdk/nrf54h20_types.h。
第 2 页连续 12 组 GRTC 前后读数夹 P0.08 软件采样，返回每组起始时间低 27 位、4 位窗口宽度和 1 位电平。宽度大于 8 微秒或计数标志无效时拒绝。仅统计同一窗口中的电平变化，不能解释为硬件边沿数、真实帧率或曝光相位。
构建依赖本地研究仓库和原厂镜像。清单为发布时离线状态，实测另存研究目录。
