# DOT-POST-DEEPSEEK-QUALITY · 全可读原厂自动反编译交付质量审计

**DeepSeek 已经完成一个真实的大规模交付：三份现有可读原厂应用镜像的3231个自动 C 输出全部存在，V5登记的236个普通入口或边界均有对应入口。这是反编译工具覆盖的重要进展，却不是已经恢复正确完整的原厂 C 源码。** 本轮不打开全量反编译、未知函数或私有数据，不运行 DeepSeek 的任何脚本。不修改原交付、原厂文件、V5 或设备。仅校验既知三份 HEX 哈希、公开计数元数据、已知 V5 地址映射，和六个先前明确验证过的普通 HID 输出。

## 1. 输入范围和已核实数字

独立按此前 `STOCK-IMAGE-COVERAGE/inventory.json` 的三份已知原厂路径重新计算 SHA-256。均与此前V5和本次DeepSeek元数据一致：

|镜像|原始 HEX SHA-256|定义字节|实际C文件数|DeepSeek 报告的 raw 指令面积/定义字节|
|---|---|---:|---:|---:|
|ORCUS mouse CPURAD|a79c4593…ad7ed|175,770|1,663|85.338%|
|Crystal receiver CPUAPP|d4745dbd…63cf1|43,056|442|73.026%|
|Crystal receiver CPURAD|3c78ed55…64d3|93,564|1,126|79.627%|
|合计|完整hash见 quality.json|312,390|**3,231**|81.93%|

只核验这三个已知原始文件的哈希，不把旧原厂安装器当分析输入。不另行扫包或解析安装器；DeepSeek报告中的包成员/盘清结果只作为其已有元数据，和这三个已知身份一致。ORCUS 鼠标 CPUAPP 独立可读原厂镜像仍没出现在既定输入；R38 接收器精确发布 digest 对应可读输入仍缺。不能说整个鼠标和接收器所有核心的所有固件都已完整重建，更不因工具给某镜像找到其他函数就断言它们都是已经理解的普通应用功能。

流式核对公开的 ALL-FUNCTIONS.tsv：3231 项 decompile_ok=true；实际3个输出目录文件名计数均匹配。磁盘 `.c` 文件的总大小是 3,192,868 B，而 DeepSeek 元数据3,074,162 B，差118,706 B。限定六个已知普通HID C 样本的实际磁盘/规范化 UTF-8 文本大小差分别均等于 CRLF 数；全体差异**与换行归一口径相容**，没有读取其他 C 去证明确切统计定义，也不能据此认定文件损坏。

报告的 111,295 条指令对应287,006 B，raw 模型中的指令面积仅255,942 B，其余31,064 B为额外映射块的计数，并且报告列出267对 raw→copy counterpart。238个函数记录标为 thunk；不能把它们简单和复制体一起减去计算真实独立原厂语义数量，因为分类可能重叠。255,942/312,390=81.93% 是 **Ghidra 所标注的 raw 指令面积对照**，可能包含误识别的数据，也可能遗漏未识别代码；不是语义理解率、正确源码比例、物理验证或完整反编译百分比。

## 2. 3231个输出并非3231个正确函数

- 元数据有587个 C 文件带警告、1177条警告，其中380条未恢复间接跳转/表警告和380条将间接跳转视为调用的警告（行数，不是760个不同函数）。存在其他类型/控制流等警告。零未解析代码引用是工具静态指标，完全不排除普通回调参数、返回类型、共享代码区域或数据类型识别错误。
- 独立按原厂镜像身份+地址过滤 V5 236个已验证普通入口，236全部唯一定位并与相应 C 文件匹配，23个普通输出有47条警告，6个为 thunk。逐条核对已登记 body range 的长度一致且覆盖入口；这不重建 C 的语义、不独立认证复杂函数正确。
- DeepSeek 第一轮报告236个 CFG闭合根，其中原V5无跨度56、明确 bounded prefix 扩展107和外部边界扩展21。闭合只是其静态恢复范围内有终点；间接回调、尾转移、其他根或外部已知边界、文字数据、调用者所有权及真实运行态未由此证明。它另报告268个候选直接helper均在全量入口中；本轮不打开候选未知代码，也未重新审查其普通资格，不把268全部计成已理解/已验证新普通函数。
- CPUAPP新自动输出442只是有待确认的可读 C 结果，本轮没有分析这份镜像未知函数，也没有新的已证普通 CPUAPP 应用归属。原 V5 的严格普通目录不自动被3231替换。

## 3. 可实际改进的问题：普通 HID API 的自动 C 参数不完整

在已知普通 HID class 范围，独立发现下列三个可明确修正的语义。原 `.c` 保持不变，本目录提供 `quality.json:ordinary_HID_ABI_correction_overlay`，后续普通行为复现和手写接口文档使用这些经过原厂普通回放和固定SDK源码校验的接口契约，不直接编译反编译器猜测类型。

|普通入口|自动 C 显示的缺陷|实际普通 API 契约|
|---|---|---|
|e08271e（12 B）|void、只有一个参数，间接调用无参|**公共注册派分 wrapper**，输入设备、report descriptor 指针/长度、用户 callback ops 四项，返回整数状态；此前真实 native 注册成功返回0，并更新91/163B合法长度。不是已证明的内部 hid_dev_register 地址；修正 DOT 旧 USB-PROVENANCE 的相应源码别名，仅内部目标仍未知。|
|e082718（6 B）|void、只有一个参数，间接调用无参|公共普通 HID 提交 wrapper，输入设备、报告长度、报告 buffer三项，返回底层成功/错误整数。原普通 HID 数据链已有8B长度/稳定 buffer/接受拒绝原生证据，不能把它当无需传参或无结果的通知。|
|e0824a6（14 B）|间接 SOF callback 显示为无参调用|正常 class wrapper 应将已登记的 HID device 实例传给可选 SOF callback；原 W152 真实普通调用参数已具体确认。当前鼠标 SOF 用户回调仍是 no-op，不因此变成物理同步接口。|

依据为此前已独立阅读固定版本 SDK 的[普通 HID 公共接口/回调声明](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/include/zephyr/usb/class/usbd_hid.h#L147-L200)、[普通 class SOF wrapper 源](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010b571be79f21d86edf683aac37679/subsys/usb/device_next/class/usbd_hid.c#L398-L407)、已有 `phase_usb_submit_lifecycle.py`、`STOCK-ORDINARY-USB-PROVENANCE/evidence.json`、W152/W154 的已验证原生普通路径。未运行任何设备操作或新传输。

三处有限正对照：完整10B getter e0816f2 的自动 C 表达式与此前 native 三指令普通 suspend status 语义一致；已知 e082684 普通内部提交的参数数量/返回类型与已有证据一致；e0824ec 已知正常 IN completion callback 显示 device+buffer，和原 W154 及正式 SDK 无传输结果参数的 ABI 相符。只验证这些普通语义，不认证它们完整复杂函数。**直接将错误的 void/1-argument 自动 C 改写成新固件会丢失合法状态和参数契约，当前采用语义校正表，而非改动或生成任何固件。**

## 4. V5 七处既有跨度与 CFG 范围差异

对 DeepSeek 明列的7处旧 V5 比较跨度，以原 V5 选定 source interval（copied RAM 已用既有映射归一）逐条核对。全部精确匹配；总计旧选定范围超过第一轮 recovered footprint 104B：

|入口|第一轮报告的比较跨度多出字节|观察|
|---|---:|---|
|e0728c4（普通模式初始化前缀）|66|旧范围与静态 footprint 不相等；Ghidra 体另外记录206B，仅元数据支持，不执行其他模式|
|e0824a6（SOF wrapper）|2|旧有限比较范围包含下一已定位 class suspended return 入口|
|e0824ec（普通 HID completion）|10|旧比较包含相邻 class disable 前缀；Ghidra 函数记录另含不连续的184B块，与线性 footprint 也不能混用|
|e082718（公共普通 HID submit wrapper）|10|旧比较包含相邻公共 register；真实6B wrapper 与下一函数分开记录|
|e08289e（普通软件 dequeue）|8|旧有限比较面积更大；不是完整函数长度|
|e085e8c（普通 source free）|4|同上|
|23004ea8（普通 copied callback veneer）|4|旧比较跨度超过实际4B veneer footprint|

V5 刻意将字节范围定义为 "comparison spans" 而非原始 ELF 符号长度。故这些七处值得在下一总图并列保留 **旧比较跨度、第一轮 footprint、全量 Ghidra body** 三种测度，不能将后者直接替换为函数真正源码大小。包含相邻函数范围不代表旧 byte identity 或普通行为测试无效；三种不同指标也不可直接算加法上的反编译百分数。未对未知片段重做 CFG 或推定其他函数语义。

## 5. 下一步和交付

建议优先把上述已有普通 ABI 语义修正，以及可信的普通 report owner/ready/terminal 证据作为反编译后续验证基础。真实输入低延迟不依赖增加自动 C 文件数；实际已有 W154 report 归属、W152 独立重试、普通挂起/恢复及物理相位证据缺口仍存在。没有硬件曝光映射、同一连接的真实 transfer ownership 或普通物理测量就不宣布完整 SensorLock。

`python -B verify_quality.py` 固定17项已知输入/metadata，实算三份公开已知 HEX 的哈希及输出文件名/大小，只解读 V5 236个普通行的详细字段与6个已知普通 C 样本。七组跨度对照、三个接口勘误、三个有限正对照均可重现；`quality.json` 保留完整普通地址对应及校正 overlay。不执行 DeepSeek 脚本，不安装工具，不读取未知完整反编译、不访问设备、不刷机、不生成任何固件。无新增原厂普通独立函数计数；本次是质量校正，不是宣称完全恢复源码。
