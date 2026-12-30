# Crystal 8K receiver CPUAPP：普通应用功能归属与可信缺口（0.0.1.9）

## 结论

**已确认 CPUAPP 镜像存在且已有工程长期原样保留，同时有直接既有原生代码证据定位接收器 CPURAD 的普通 USB 报告路径。没有确认 Crystal CPUAPP 中独立 USB/HID/UI、LED、显示器或普通低功耗生命周期的函数入口。**

因此不能说 CPUAPP 已完全反编译；也不能反向声称 CPUAPP“只有辅助功能”、完全没有 USB 或不参与设备状态。已知普通路径属于 CPURAD 不等于所有 USB 服务都已证明只属于 CPURAD。

本轮在用户已有 firmware map 基础上只做普通构建文件/发布记录的身份与角色审核。**CPUAPP 普通函数目录新增确认入口 = 0。** 这是证据不足的诚实结果，并不代表 CPUAPP 中实际没有普通应用代码。没有盲扫镜像、解读指令或数据、不访问设备、不生成新固件；未知或受保护内容不探索。

## 一、直接核对的输入与已有生成副本（不是仅信版本名）

|对象|路径|验证|
|---|---|---|
|原厂 CPUAPP|bin/source/firmware/ORCUS/receiver/DM198_8K_Dongle_54H20_capuapp_code_v0.0.1.9_20261018.hex|121267B Intel HEX，记录定义43056B（前一库存），全文件 SHA d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1|
|项目现有的实际生成 CPUAPP 副本|bin/source/build/orcus/super/CRYSTAL_8K_CPUAPP_STOCK_0.0.1.9.hex|本轮**直接整文件逐字节相同**，同一 SHA|
|项目现有的实际生成 CPURAD 镜像|bin/source/build/orcus/super/CRYSTAL_8K_CPURAD_PREVIEW_0.0.1.9.hex|本轮实际 SHA f37e9ae0765e561f8b923a41bacce868986a364d5a650fe4eb57eece0b33482a，与已记录 beta10 构建和发布相同、不同于原厂 CPURAD|

此前 `bin/source/ORCUS/build.py:17–20,57,67,84–85` 的公开构建规则表明 CPUAPP 作为完整原厂副本保留、项目校验必须同一 SHA。本轮读现有生成副本核实该规则在实际 beta10 输出仍成立，不运行 build。

另核对16条现存记录：

- 10条 beta1…beta10 的本地构建 JSON；
- beta10 发布摘要、R4，以及 W81/R31、W86/R36、W87/R37、W88/R38 的已有发布清单（共6条）。
- 共10种记录中的 CPURAD 内容哈希，CPUAPP 始终1种原厂哈希。构建记录 changed_bytes=0、诊断发布记录 receiver_cpuapp_changed=false。R4 和 beta10 发布摘要与 stock SHA 相同。

**16条是16个记录标签，不是16次实机安装，也不是16个不同 CPUAPP 版本。** 其中 beta10 发布摘要与相同构建对应。不重新检查 EXE 容器中的镜像；这些后续包只做已有清单的 metadata 验证。实际生成 CPUAPP 副本和原厂的整文件相等是本轮直接验证。

## 二、普通功能角色矩阵

|功能|已知正面证据|CPUAPP 归属|
|---|---|---|
|普通8B HID 提交/完成|receiver **CPURAD** 既有实际普通虚拟指令回放：普通 ring worker→已定位的提交链→普通 driver class。研究目录 RECEIVER-VERSION-CHECK 的6个真实原指令软件提交案例，驱动外部 allocator/enqueue/free 明确采用 fixture；非实机 USB|未证明是否有独立 USB/UI 服务；不能把 CPURAD 证据用于宣称 CPUAPP 绝不处理任何 USB|
|软件 SOF / 普通 USB input timing|既有 R30-USB-SERVICE-PHASE-LAB 研究针对接收器普通 CPURAD USB 提交、运动完成相对软件 SOF 的时序；来源与历史 R30 试验已分别说明。历史不同轮次数据不是同一物理报告配对或光学延迟|未见已证 CPUAPP 直接采集报告相位或报告生产者|
|普通设置/状态 UI|LAMZU 公开 PC Crystal 驱动有 DPI、回报率等普通用户设置。W140 实现目标鼠标有线明确设置；receiver Windows USB_LINK_AUDIT 仅核对活动普通连接状态/端点形态|PC 端的 UI 与固件的 CPU 核归属不是同件事。没有已确认 CPUAPP 普通设置/显示状态处理入口|
|LED / 设备指示或显示|在所查的本地正常功能证据、现有普通构建规则中，没有确认该 Crystal CPUAPP 的 LED/显示控制者|未知。不要把开发板 GPIO 示例、其它型号的接收器显示器或产品外观当成该核心代码证明|
|普通 power idle / suspend / resume|nRF54H20 是多核心 AMP 平台，具有普通电源状态与 USB 外设。当前已知接收器 CPURAD 普通路径与 CPUAPP 文件保留，不足以确定设备具体休眠/唤醒功能归属|未知。无已确认 CPUAPP 普通应用电源状态回调|
|普通 runtime image 存在|单独的 CPUAPP image 本地存在，已有实际生成副本逐字节保留；构建/发布清单一致|事实仅为镜像维护边界，不能据此命名具体 CPUAPP 软件功能|

高层职责边界（没有虚构跨核调用）：

```text
PC USB <--> [Crystal receiver CPURAD 已定位普通 HID/USB 软件路径]
                  └──普通无线报告输入与 USB 时序：另见 receiver 普通地图
           [Crystal receiver CPUAPP 独立原厂镜像]
                  └──保留且可核对；普通应用职责/调用关系尚未识别
```

不是说两者独立运行或不存在交互；图中只画已证明的普通职责，不描绘不明确的接口。

公开芯片/SDK 只能说明能力，不能取代板级证据：
- [Nordic nRF54H20 产品资料](https://www.nordicsemi.com/Products/nRF54H20) 确认芯片为多处理器平台及高速 USB 外设。
- [Nordic nRF54H20 DK 板级 SDK 文档](https://nrfconnectdocs.nordicsemi.com/ncs/latest/zephyr/boards/nordic/nrf54h20dk/doc/index.html) 属于官方开发板及编译目标，不是 Crystal 的实际配置。
- [LAMZU Crystal Wireless 用户驱动普通功能说明](https://lamzu.com/pages/crystalwirelessdownload) 只用于证明公开用户设置存在；不据此推断硬件实现或核归属。

## 三、对低延迟工作的决定

现有实际可证普通报告路径在 CPURAD；CPUAPP 没有可核对的独立普通应用入口。因此没有本轮 CPUAPP 的安全具体优化候选，不能虚构“将 USB、SPI、显示/状态分担至第二核”的新选项。应继续保留已核验 CPUAPP 副本，把低延迟修复优先放在有已知普通数据流、所有者和回归证据的 CPURAD 路径。真正 USB/射频/曝光相位、是否存在 CPUAPP 参与、其普通电源成本及物理延迟都需独立合法证据，不能由 SHA 保留或处理器规格推出。

若要继续完成 CPUAPP 开发，下一步最直接是取得该接收器 CPUAPP 的**明确普通应用源码/接口文档、厂商对应普通功能定义**，例如确切 LED/显示事件与普通生命周期的来源接口。在此之前保持 unknown；不追踪未知或安全相关机制。

## 四、可复核交付

```powershell
python -B audit.py
```

本轮只做三份现有镜像哈希、CPUAPP 原厂与生成副本逐字节相等、16条元数据记录校验、CPURAD 已有普通数据路径证据属哪份固定镜像的核对。evidence.json 中 `cpuapp_function_catalogue=[]` 和 `ordinary_role_matrix` 是实际覆盖状态。两次输出一致并附 SHA256SUMS.txt；没有重跑既有硬件/原生回放。无设备访问、无公开或私有固件容器解封、无新固件、无刷机。
