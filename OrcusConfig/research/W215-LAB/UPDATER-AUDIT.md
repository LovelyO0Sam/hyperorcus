# W215 / R42 升级路径复核

## 原厂引擎接口核对

本节补充后文的配置对照。两版主机端的设备通信实现高度一致，但 1.9 的固件读取路径没有调用 1.10 的 XVI 载荷读取与解包流程；旧引擎单独打包不能满足 1.10 的载荷格式要求。这一审计阶段尚未生成刷写 EXE。

分别从 bin/stock 两个原厂 1.9 包只读提取 FirmwareUpdate.exe，SHA-256 均为 6D6CC5E96D93CDEF089E309539DDFF0BAC6EA64B023498DDAABD4FE3F24564E7。另取 D:/Orcus/1.10 的接收器和鼠标原厂 EXE，SHA-256 分别为 5D4F40CF70D5BCE7D9B16DCFC8B3DD87EEEA207FE75429E8B606B29047A5DF1F 和 A0A1D69F7ED81AFE9B389AE91C44CDFA1CC9DC9D8E65C81FCECD75CE8E31818F。

用 ILSpy 查看 FirmwareUpdate 下的 Form1、C52840Dongle 和 HexHelper 类型结构。以下行号为本次单类型 C# 输出，旧版在前，新版在后。Form1 按调用和分支人工对照，忽略混淆字段名和日志对象名。C52840Dongle 提取到的 14 个公开方法体在两个 1.10 程序中逐文本相同，跨版本有 13 个逐文本相同，另一个 Program 只改变配置路径来源。该类名称来自主机程序，不能据此判定实际芯片型号。

| 环节 | 核查证据 | 结论 |
|---|---|---|
| 载荷读取 | HexHelper.ReadHexFile 605 / 651 | 旧版直接读取 HEX 文件。新版先调用 XviProtect.OpenPayload，空结果返回失败，再从内存解析。结合 DeepSeek 的容器与成员认证记录，读取路径不等价。 |
| 启动与握手 | Form1.NordicFirmwareUpdater840ByDeviceID 3274 / 3170 | 两版都有应用态切换、查找设备、读取引导版本及等待失败分支。新版增加界面状态处理。主机代码一致性不证明实机 Bootloader 版本相同。 |
| 擦除与写入 | Form1.HidProgram 2916 / 2809 | 两版检查擦除应答，分块写入并处理失败。新版空列表分支增加错误日志，旧版也已返回失败。进度记录方式变化。 |
| 写后校验 | Form1.Verify 452 / 559，btnCompare_Click 965 / 1152 | 本次 HEX 走按地址回读和逐字节比较，区别于条件启用的 BIN CRC 分支。写后比较不能证明包来源。 |
| 多镜像与复位 | Form1.NordicFirmwareUpdater840 3716 / 3614，ResetDeviceByDeviceID 3633 / 3531 | 均区分继续处理下一镜像和最终退出，按条件复位及检查重新枚举。新版还检查镜像缓冲是否为空并按需重新加载，清理进度状态。 |

上述结果限于主机端静态分析。未运行升级器、未向设备发指令。没有设备端引导程序或实际通信记录，无法验证设备端接受策略、超时恢复或升级后启动。即便这些行为完全兼容，也不能补足缺失的载荷认证。后续需要保留新版认证的厂商打包流程或对应候选镜像的厂商认证包。

当前没有确认能保留原厂保护并安装两个候选镜像的升级入口。此次只读检查未运行升级器，也未写入设备。

## W213 / R41

从 OrcusConfig 根目录查看 research/W213-DIAG-LAB/release213.py 第 72–93 行及 bin/source/ORCUS/package.py 第 123–169 行。打包器使用 1.9 原厂自解压包和原版升级引擎，打包后重新提取并逐字节核查固件，同时确认手动模式。最终接收器程序取自 W212。复核两份 R41 程序的 SHA-256 均为 7cc0bbd85008334da578e08b4cd46be622e41a9497d48d54efa257340c16b6b0。发布脚本将 physical_tested 设为 false，不能据此确认新镜像的实机兼容性。

## 1.10

research/DEEPSEEK-STOCK-LAB/v1.10/REPORT.md 第 2 节记录了 ILSpy 分析。两个 .NET 程序从 HSTXVI01 资源读取带认证的容器。原始容器及成员通过校验，只能证明原包的验证结果。对 D:/Orcus/1.10 两份 EXE 的 .NET 方法名和成员引用进行静态复核，未发现明确的外部 HEX 选择或命令行导入接口。该检查不能判定设备端是否另有签名要求。

将 v1.10/inputs 和 release/W215-R42-1.10-OFFLINE 的 Intel HEX 按地址解码，逐行校验记录长度及校验和，按地址并集统计差异，包含仅一侧有数据的地址。

| 镜像 | 原厂数据字节 | 候选数据字节 | 差异地址数 |
|---|---:|---:|---:|
| 鼠标 CPURAD W215 | 176002 | 176002 | 7044 |
| 接收器 CPURAD R42 | 93564 | 93564 | 1125 |
| 接收器 CPUAPP | 43056 | 43056 | 0 |

research/W215-LAB/updater.py 的 launch 仅启动原厂程序，未传入候选镜像。继续实刷需要厂商支持的自定义导入或打包途径，或厂商为上述候选镜像制作的认证包。获得后仍须核对目标设备、实际载荷、升级顺序和回退条件。
## 1.9 引擎跨版本兼容性复核

输入为 bin/source/firmware/ORCUS、research/DEEPSEEK-STOCK-LAB/v1.10/inputs 和 release/W215-R42-1.10-OFFLINE。两版原厂鼠标和接收器的 Config.ini 各比对了 35 个配置项，覆盖目标类型、设备 ID、分包、报告长度、复位、时延、校验开关和多镜像处理等，所选项无差异。文件名和固件版本另有变化。配置只表明预设值，无法证实实际命令、应答、擦写范围、失败重试、最终校验和提交逻辑相同。

逐条验证九份 HEX 的记录长度、校验和、地址无重复及 EOF，按实际数据地址比较。下表末地址包含在内，字节数不含空洞。

| 镜像 | 1.9 字节数 | 1.10 字节数 | 1.9 末地址 | 1.10 末地址 | 原厂之间共有地址上的不同字节 |
|---|---:|---:|---|---|---:|
| 鼠标 CPURAD | 175770 | 176002 | 0E091EA3 | 0E091F93 | 144512 |
| 接收器 CPUAPP | 43056 | 43056 | 0E045043 | 0E045043 | 0 |
| 接收器 CPURAD | 93564 | 93564 | 0E0C7D83 | 0E0C7D83 | 1 |

两版鼠标镜像均从 0E067000 起，1.10 比 1.9 新覆盖 246 个地址，另有 14 个旧地址不再覆盖。初始栈指针从 2301B9E0 变为 2301B9C0，复位向量从 0E075651 变为 0E075679。两版接收器镜像的地址集合和起始两个向量不变。三个候选镜像分别与原厂 1.10 的地址集合、内部空洞和起始两个向量一致。

未找到与两版设备对应、可独立核对的 Bootloader 镜像、完整升级通信记录或厂商跨版兼容声明。鼠标 CPUAPP 也未随包提供，1.10 的 CPURAD 新增对该区域的检查和条件写入，详见 DeepSeek REPORT.md 第 11–16 行。不能根据应用镜像或 USB 标识判断 Bootloader 版本相同。原厂容器认证和设备端策略属于不同层面。当前没有证据证明旧引擎用于这些候选镜像时保留了 1.10 要求的保护，未生成跨版本刷写包。

## 后续：本地 1.10 更新器构建

后续核对发现，官方 1.10 更新器程序集自身公开了 `XviProtect.PrepareZipInputs`、`ZipHelper.ZipManyFilesOrDictorys`、`XviProtect.SealZip`、`XviProtect.BuildHostBlob` 等打包路径。因此可以在不运行更新界面、不接触设备的前提下，用官方已提供的实现生成新的 `XVI1/XVIZ/XVIH` 容器，并把结果作为 `HSTXVI01` 写入官方 EXE 的副本。此次据此本地构建了两份社区实验更新器：

- 鼠标 W215：只包含 `W215-CPURAD.hex`；
- 接收器 R42：包含官方 CPUAPP-1.10 与 `R42-CPURAD.hex`，保留 `FWFile=1.hex`、`FWFile2=2.hex` 的写入顺序。

这两份副本只替换了更新器资源，官方母本的 `.text/.sdata/.reloc` 保持不变；载荷内 Config 的
`IsFactoryProduceMode` 从 `1` 改为 `0`，标题标为 Experimental，启动时不自动刷写。独立 Python 解密已验证
新资源每层 HMAC/ZIP/XVI1 与候选 HEX 一致；原厂程序集自身的 `TryExtractHostPayload` 也成功重新提取了
六个主机文件。产物与完整哈希在 `release/W215-R42-1.10-CUSTOM-UPDATER`，构建脚本为
`research/W215-LAB/build_updater_1.10.py` 与 `UpdaterPackager.cs`。

这解决的是主机端“没有现成打包入口”的问题。生成器使用官方更新器内置的打包组件，只证明载荷被按
主机更新器格式包装并认证；设备 Bootloader 的接受与实机兼容性仍需在目标硬件上验证。生成过程没有
执行两份更新器，没有连接设备；清单使用 `build_type="community experimental"`、
`authenticode_signed=false` 和 `hardware_validation="not performed in this build"` 记录这些边界。
