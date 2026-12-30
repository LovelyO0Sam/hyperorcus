# ORCUS H20 8K 配置器 1.24 · Crystal R45

1.24 新增 **W240（0x0235）** 支持，并把 W240 旧调节字持久化到鼠标固件 MRAM 槽 `0x1A72E0`：固件启动时 `legacy_load` 读回 RAM（页 8 w11 可见），arm 时再校验并写传感器寄存器。驱动对 W240 只使用页 8：`R1Reference()` 把 w2/w9 与 accepted(w3) 规范化为旧页 7 数组，`R1LegacyWord()` 读 w11；`MeasureR1` 显示“接受参考”而非“错误”，旧调节字显示标签为 W240。**W240 下驱动 1.23 的 `w239-preset.txt` 自动重放不启用**，旧调节以固件 NVM 为主，避免主机预设覆盖；R1 相位/U/增益/门槛仍需 APPLY。W240 仅离线构建与测试，**未刷写、未实机验证**；详见 [W240 结果](../research/W240-LAB/RESULTS.md)。1.24 文件 `OrcusH20Config-W240-1.24.exe`（`h20-driver/OrcusH20Config.exe`、`OrcusH20Config-W240.exe` 与发布目录同步），SHA-256 `90d79a81273223966489f2d5dd004ca566edc6b2db4b5f01fb42af8d1511a0f9`。**W240B**（同协议 0x0235）是 W240 的 PRIMASK 热修复版，推荐刷 [W240B 更新器](../release/W240B-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240B-R1-NVM-LAB-MOUSE-ONLY.exe)，修复 SET 后中断被禁用导致的“应用后传感器配置或接管状态不符”；驱动 1.24 无需更新。

1.23 为 W239 增加驱动侧持久化：APPLY 成功后保存相位/U/增益/门槛/旧调节字/高DPI 到 `%APPDATA%\OrcusH20Config\w239-preset.txt`；下次连接 W239 且读到默认/不同值时自动停止、写入 5 字节 R1 载荷、重新接管并回读。应用默认（旧调节全零）会删除保存文件。**这是驱动侧恢复，不是固件 NVM**：未运行驱动直接开机仍为默认。1.23 文件 `OrcusH20Config-W239-1.23.exe`（`h20-driver/OrcusH20Config.exe` 与发布目录同步 1.23），SHA-256 `c2dcf9b52be0a5d9925c16e05e77b7f01dec6342c0acf8afea2caf7cfcfbf447`。

1.22 修复 W239 上 APPLY 后误报“应用后传感器配置或接管状态不符”：APPLY 后读回页 8 之外再读页 7 w9 的旧调节字，再与界面比较。固件无需重刷（仍为 W239）。1.22 文件为 `OrcusH20Config-W239-1.22.exe`（发布目录 `OrcusH20Config.exe`/`OrcusH20Config-W239.exe` 同为 1.22）；SHA-256 `8fc255b500b9de4212bfbe87e1c4856a3fa380134c244d3878f3e505255725ad`。

1.21 新增 W239（0x0234）支持：在 R1 下恢复 Advanced Sensor 的 **CPI Downshift、Set-down 平滑、停后抗抖/死区、高 DPI 滤波**。W239 的 R1 SET 8 追加 2 字节旧调节字，arm 时写对应传感器寄存器；驱动读取页 7 w9 回填并启用这些控件，APPLY 时发送 5 字节并读回验证。**固定传感器 FPS、B/C 组、btnTiming/btnStudy 在 R1 下仍禁用**（ForceFPS 会与 R1 动态 U 调节冲突）。W239 仅离线构建与测试，**未刷写、未实机验证**；详见 [W239 结果](../research/W239-LAB/RESULTS.md)。W237/W238 下这些旧控件仍按原设计禁用。W239 去掉了 GET 页 2/3/4/5 且不含 W238 诊断计数。

1.20 新增 W238（0x0233）支持与只读诊断显示：SensorLock 页采样后追加“W238 诊断：重传忽略 / 节拍拒绝 / 全空读 / 残差 µs”，读取页 7 的 w0/w2/w6/w7。W238 仅鼠标固件；Crystal 接收器无需更新。

新增 SensorLock 页，支持 W235、W236、W237、W238、W239、W240。连接鼠标线时优先走有线。无线时保留接收器并拔掉鼠标线，重新读取。仅 8 kHz 可接管，选择参数后点击 APPLY，易失参数重启后恢复默认。W235 没有连续门槛。W235/W236 无线可读、启停，改参需接线。W237/W238/W239/W240 支持无线改参。旧五相参数在 R1 下禁用（W239 恢复其中 CPI 降档/平滑/死区/高 DPI 滤波四项；W240 将这四个旧调节字持久化到固件 MRAM）。

点击采样 2 秒并持续移动，查看参考来源、更新次数、最近 END 相位和运动命中率。静止时可能没有新 ACK。无线不显示鼠标本地 USB busy 作为接收器状态。接管不代表逐帧锁定。关闭驱动不会自动停止接管。详见 [W237 无线验证](../research/W237-LAB/RESULTS.md)、[W238 离线结果](../research/W238-LAB/RESULTS.md)、[W239 结果](../research/W239-LAB/RESULTS.md) 与 [W240 结果](../research/W240-LAB/RESULTS.md)。


## W233 有线固定脉宽实验 · 配置器 1.18

[实验说明和回退](../research/W225-LAB/W233.md) · [驱动](../h20-driver/OrcusH20Config-W233.exe)

在 W232 基础上整体平移两笔事务 4 µs，保持间隔 24 µs。新增四档读取点、调相补偿和分组比较。仅离线验证，未刷写，尚未证实逐帧曝光。Crystal 无需更新。

Windows x64、.NET Framework 4.x。本轮离线验证版本运行 OrcusH20Config-W233.exe。非官方实验版本，基于 1.10。驱动不自动刷写。R45 尚未在实机安装，请先保留原始镜像和恢复工具。

## W232 有线写入时序实验

[驱动 1.17](OrcusH20Config-W232.exe) · [实验、判读和回退](../research/W225-LAB/W232.md)

W232（0x022C）固定 70 µs 读取，第二次事务按伪随机序列在 26/30 µs 切换。仅离线验证。请使用对应版本的采样工具，W231 和 W232 的页 4 统计布局不同。

## W231 有线交替读取实验

[实验与回退说明](../research/W225-LAB/W231.md) · [驱动 1.16](OrcusH20Config-W231.exe) · [鼠标更新器](../release/W231-MOUSE-1.10-CUSTOM-UPDATER/README.md)

W231（0x022B）上电不再自动接管。以有线 8K 手动应用 SensorLock 后，在有线采样分析中启动限时实验。固件扫描 66–74 µs 并复查候选数据边界。结束恢复 70 µs。没有实机曝光测量。Crystal 无需更新。

## 在线调频

无线页使用接收器本地接口 37B0:0036 MI_02。首次需要支持新命令的 R45 CPURAD，CPUAPP 沿用 Crystal 1.10。鼠标使用正常原厂无线表的兼容版本，例如 W226。若以前刷过双端固定锚点实验版，需先恢复匹配的原厂无线表。

1. 只连接一个 Crystal 接收器。打开 Wireless · 无线频点，驱动会查询已保存策略、当前五个数据槽和两个原厂连接锚点。点击「读取接收器」可刷新。旧固件会拒绝新命令，保存按钮保持禁用。
2. 选择「固定数据频点」并填写第一格，或选择「自定义五频跳频」并填写五个不同的频点。可选 2403–2480 MHz，每个值与两个当前锚点均需相距至少 3 MHz。固定模式把同一频点写入全部五个数据槽，连接和重连使用原厂锚点。
3. 点击「保存到接收器」。驱动重新核对接收器、旧频表和锚点，写入后再查询校验。保存不会主动断开当前连接。超时后先读取再判断，程序不盲目重发。
4. 关闭再打开鼠标，让它重新建链。点击「读取接收器」检查当前数据频表。接收器断电后会从 MRAM 重新加载。若锚点变化引起冲突，本次建链使用原厂选频，保留保存值。
5. 要撤销固定频点，选择「原厂自动跳频」，保存并重连。鼠标的 Factory Reset 不负责清除 R45 的独立记录。

调频不依赖 SensorLock 或 8000 Hz。固定单个数据频点会降低规避同频干扰的能力。当前数据频表表示接收器选频结果，无法直接证明空口质量或鼠标已同步。

R45.hex 是开发用接收器 CPURAD Intel HEX，不能直接当作厂商升级包，也不能写入鼠标或 CPUAPP。详见 [R45 存储和测试说明](../research/W225-LAB/rx/R45.md)。

## W229 无线传感器配置修复

W229 修复“无线模式下应用传感器配置后提示传感器配置读回不符”。根因是原厂接收器的 target 2 中继先按请求 `q[4]` 扫描非零字节再裁掉尾零，而旧页 8 SET 只声明 8 字节，导致位于 `q[15..16]` 的 flags 与 fpsId 两个字节没有转发；鼠标收到的是 `00 00`。W228 及更早固件还把长度 8 编入 target 校验，因此仅改驱动不能兼容旧鼠标固件。

W229 鼠标固件允许无线页 8 SET 声明 16 字节，GET/停止/接管仍使用 8 字节；驱动 1.14 在经接收器中继写入页 8 时发送 16 字节。W229 保留 W228 的 07:40 A/B 对照，运动时序路径不变。**无线修改停后抗抖、高 DPI 滤波、固定帧率、平滑修复和下降沿开关需要 W229；旧版经无线只能读取，驱动会明确提示更新固件而不是发送会写坏的旧格式。** 有线页 8 配置仍沿用 8 字节请求。修复不需要改接收器中继，现有 R43/R45 接收器可继续使用；只需更新鼠标到 W229。

在线频点页使用接收器本地接口；只更新鼠标可用 [W229-MOUSE 更新器](../release/W229-MOUSE-1.10-CUSTOM-UPDATER/README.md)，Crystal R45 与 W229 的组合包见 [W229-R45 更新器](../release/W229-R45-1.10-CUSTOM-UPDATER/README.md)。更新器仍是未签名实验包，只供可恢复设备使用。

## W228/W229 无示波器 A/B 对照

W228/W229 鼠标可通过 Advanced Sensor 页的「B 组 · 无上升沿」切换 07:40 写入方式，点击 APPLY 后生效。默认 A 组。单击「有线采样分析」在前台采集 12 秒，仅将汇总保存至文档目录 ORCUS-Pulse。需要有线、已接管和已应用。只比较运动数据的周期性，无法从 Raw Input 证明逐报告曝光。详见 [W228 操作和判读](../research/W225-LAB/W228.md) 与 [W229 实现及曝光验证边界](../research/W225-LAB/W229.md)。

## W230 完全不写 07:40 的对照

W230（协议 `0x022A`）在 W229 基础上把原 B 槽改成真正的 C 组：A 组仍是每拍 `07:40=0x41→0x40`，勾选 C 组时两次 `07:40` 事务变成读取 `07:40`，不再写该寄存器；其余 Bank 切换和运动读取不变。驱动 1.15 会自动把复选框显示为「C 组 · 不写 07:40」。因此可用 A–C–C–A 对比自由运行基线与固件触发，再和 W228/W229 的 B 组（写 `40→40`）一起区分“写动作”与“bit0 上升沿”。详见 [W230 判据与步骤](../research/W225-LAB/W230.md)；鼠标更新器见 [W230-MOUSE](../release/W230-MOUSE-1.10-CUSTOM-UPDATER/README.md)，与 R45 的组合包见 [W230-R45](../release/W230-R45-1.10-CUSTOM-UPDATER/README.md)。

## W227 时序实验

使用 W227 鼠标固件时，在 Advanced Sensor 页选择「8K 同周期实验」再点 APPLY。此操作选择 8000 Hz、SensorLock、固定 8000 fps，保留 Motion Sync 和其他选择。固件读回三个帧率寄存器。估算周期相同无法证明逐帧同步。W226 及以前保留原有配置入口，实验按钮不可用。详见 [W227 原理与采集说明](../research/W225-LAB/W227.md)。

## 传感器和按键

Basic 页可设置回报率、直线修正、LOD、1–5 个 CPI 档位和独立 X/Y。Buttons 页的五个滑条共用档案消抖值，SPDT 预设对应 0/2/4 ms。

Advanced Sensor 页保留原厂 Ripple、Motion Sync、Tracking、角度、CPI 降档、落地平滑和固定帧率选项。W226 新增两项实验调节。选择 8000 Hz、启用 SensorLock 后选择档位并点击 APPLY。低回报率关闭接管。高级配置保存在 RAM，重启后需重新应用。

| 项目 | 档位与寄存器 |
| --- | --- |
| 停后抗抖 / 死区 | 06:6B 跟随原厂（轨迹值 0x20）、0x00、0x3F。该寄存器可能影响停止运动后的抗抖超时。0x00 不能直接解释为零死区。 |
| 高 DPI 滤波 | 0D:4F 跟随 Ripple、关闭 0x00、低 0x80、中 0x81、高 0x82。覆盖档在接管时优先，写入后触发 00:47=1。档位名沿用参考项目，实际滤波强度尚未标定。 |

接管时写入并读回覆盖寄存器，失败走原生配方恢复流程。选择跟随原厂并应用可撤销覆盖。原厂 Ripple 开关仍存储在设备档案中。原厂重放、切换档案等场景下是否持续生效需上机验证。

W222–W225 共用 schema 0x0225。刷新只读，无法仅凭默认值认定为 W225。启用落地平滑时旧固件可能拒绝。W226=0x0226、W227=0x0227、W228=0x0228、W229=0x0229、W230=0x022A；旧版本禁用较新的调节，无线写入页 8 需要 W229 或更高。驱动优先使用有线 37B0:0042，其次经接收器 37B0:0036 中继。

W226 修订版继续使用 0x0226。勾选 SensorLock 表示允许接管，状态栏的“SPI 接管中”来自设备读回，无法证明每次曝光与 USB 轮询一一对应。驱动在诊断超时或协议未知时禁止写入。基础配置未通过校验时不会启动接管。离线预览禁用重新读取和恢复出厂。

## 构建和测试

在 h20-driver 目录用 PowerShell 运行下列命令。固件脚本依赖本仓库 OrcusConfig 下的构建基底、Python、Capstone、Keystone 和 Unicorn。保留相邻研究目录。驱动独立构建，无需内置固件。固件构建需要保留 R43.hex 原文件。

~~~powershell
Push-Location ../research/W225-LAB
python recipe226.py
python recipe227.py
python recipe228.py
python recipe229.py
python recipe230.py
python test_wireless_cfg.py
python test230.py
python test229.py
python test228.py
python test_wireless_ref.py --w228
python test_early_publish.py --w228
python test227.py
python test_wireless_ref.py --w227
python test_early_publish.py --w227
python test_exposure.py
python test226.py
python test_lift226.py
python test_wireless_ref.py --w226
python test_early_publish.py --w226
python test_clock.py
python test_channel.py
Push-Location rx
python radio45.py
python test45.py
Pop-Location
Pop-Location
python build_driver.py --w228
python test_driver.py --w228
python build_driver.py --w229
python test_driver.py --w229
python build_driver.py --w230
python test_driver.py --w230
.\OrcusH20Config-W230.exe --demo
~~~

离线截图使用 --screenshot out.png --tab 0 到 3。截图强制使用演示数据。详见 [W226 验证记录](../research/W225-LAB/W226.md)。
