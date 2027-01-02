# ORCUS Control · 单文件普通配置程序

**启动：双击 `OrcusControl.exe`。** 只复制这个 99,328 字节的 EXE 到任意文件夹即可使用；不需要并排 `.exe.config`、mock.bin、外置 UI 资源或其它本程序文件。要求 Windows x64、系统已有 .NET Framework 4.8（本机已成功运行），不捆绑运行时、不需要管理员权限。不是内核驱动，不是刷机工具，不包含鼠标/接收器固件。

## 使用

1. 关闭其它鼠标配置面板，连接**唯一 ORCUS ZERO 有线装置**。
2. 点击右上「读取设备（只读）」，验证支持的普通有线设备身份及当前配置后界面才允许编辑。
3. 配置档、回报率、LOD、DPI/独立XY、Motion Sync、直线修正、Ripple、Hyper、Tracking、角度、睡眠、Rapid 1/2 都按照当前合法普通读回显示。修改某一项后点击其「应用」；确认后只申请一次对应普通 SET，并完整读回。相同值不写。写入前核验及身份、设置失效/取消门与之前已验证版相同。
4. 缓存电量只在明确连接后手动点「读取电量（只读）」才查询；合法0–100显示百分比，**缓存年龄未知，非实时、非剩余时间、非充电状态**。断连、状态不确定或新配置操作清除旧读数。电量读取正常完成保留未应用草稿。
5. 界面不会自动扫描或查询设备、后台轮询、自动重试、自动刷机。当前连接身份或读回无法确认时禁写，需手动重新读取。若应用结果可能已经写入但未确认，先读取，不要重复按应用；持久化由原厂负责，读回不保证断电保存成功。

支持的是历史已确认的 W112/W118/W127/W131/W134 普通有线配置身份（VID:PID 37B0:0042）；无法验证的实际身份/版本及无线接收器不支持、不写入。当前实际装入的版本未查询。DPI、轮询、LOD、Motion Sync 等均是合法原厂存储值，而非物理测量。没有未确认寄存器、0.1mm LOD、0平滑或 SensorLock 开关，不宣称已实现硬件/软件曝光同步。

## UI 与单文件设计

- 自己设计的紧凑深色两栏、小字号清晰分组、主要按钮突出、无多余动画。参考 [Endgame Gear OP1 8K 配置工具官方说明](https://endgamegear.com/pages/op1-8k-downloads) 及其 [CPI](https://help.endgamegear.com/hc/en-us/articles/19595518788125-CPI-DPI-and-Mouse-Sensitivity)、[Motion Sync](https://help.endgamegear.com/hc/en-us/articles/19613949164317-Motion-Sync) 普通参数分类的简洁工作方式，没有复制其应用、品牌图案或私有资源，也没有照搬其他鼠标的支持参数。
- 嵌入普通 Windows asInvoker 与系统级 DPI aware manifest；WinForms 初始 DPI 缩放、可缩放窗口与双方向滚动适配小屏。未依赖原外置配置，也不声称多监视器动态 PerMonitorV2 已经验证。跨不同系统 DPI 的真实物理显示仍需现场观察。
- 旧 W140 与 CTRL-BATTERY-READOUT 保留。核心协议、目标身份、Windows transport、OperationGate、旧 W140/电量测试，以及全部5份64B mock 的输入字节一致；只调整 UI 构造与样式、自检资源加载及入口。详见 `source-verification.txt`。嵌入的5份 mock 仅用于显式离线自检，正常操作不读取它们。
- `offline-preview.png` 是不可见 mock 窗口渲染的 W112 合成示例，并非实际鼠标连接或 W134 设置截图。

## 验证与重建

实际 C# 编译已完成。把独立程序置于只有 OrcusControl.exe 一个文件的临时证明目录后，以下三个模式全部通过；前后无配置或测试副文件、EXE SHA 不变：

    OrcusControl.exe --test selftest-repeat.log
    OrcusControl.exe --startup-test startup-repeat.log
    OrcusControl.exe --preview preview-repeat.png

这些模式仅用内嵌的合法已知普通 mock 与隐藏 WinForms；不打开真实 HID、不改变设备设置、不执行真实升级。原有328+1284+259项断言全部通过，新增777项 startup/资源 SHA、嵌入系统DPI manifest 生效、几何及无自动设备访问检查；另独立 startup 模式同777项通过。旧测试保留5种模拟缩放100–200%/滚动、身份漂移、取消、一次SET、写入失败及回读不符、断连/关闭窗口、DPI范围、缓存电量有效性和保留草稿。新增数字为断言总数（包含控件几何检查），不是777个独立物理场景。未获实机配置接受/实际延迟测量。

重建时在本目录运行 `Build-Single.ps1`。使用系统 .NET Framework C# 编译器、`source/` 下原来源及嵌入资源；脚本只运行隐藏 mock 测试，在隔离单EXE目录验证，并清理明确的测试副本。无需下载、安装其它运行依赖或升级设备。实际发行文件只需根目录 EXE，保留 `source/`、构建脚本、说明、日志、预览和 SHA 清单作复现记录。原有版本文件夹保持不变，回退直接使用原面板。一个目录，无 ZIP。

EXE SHA-256：

`55cb59fe47a7cd9a923626eabc7a97c6ff9412293feec79882e701e26d27c07e`

非商业研究，保留已有 Qiye-Theideamaker / https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig 来源署名。
