# ORCUS H20 8K · ZERO-RESOURCE-AUDIT-E2【独立鼠标资源审计实验】

**这不是 SensorLock 成品，也不是性能优化或 β11 正式固件。没有开启任何 GPIOTE/Event 捕获、传感器曝光控制、SOF/RF 相位闭环、后台IRQ或配置写入。** E2 的目的只有一个：用一次低频只读请求审计原厂软件分配状态，先排除不可用的硬件路径，避免盲目抢占原厂资源及反复刷机。当前实机是用户手动安装并完成一次有效 GET 的 E1。E2 尚未刷写或实机运行。返回的 raw RAM 值不是实际权限、预约、硬件占用或安全独占的证明。

E2 基于已核对的正式 ZERO β10，保留普通功能和原厂诊断；**E2 替换 E1 的实验 GET**，同一 op51 但独立魔数 D8 / schema2 / 长度46，E1 原来 D7 的时间包络请求会被拒绝。β10 正式发布不变，新 E2 不修改接收器、bootloader，不提供额外裸HEX。E2 单次 GRTC 读数是资源快照结束附近的本地上下文时间，不是边沿、曝光、运动/SOF延迟、原 E1 低频电平双时戳包络。

## 文件及安装（用户自行决定；不会自动安装）

- ORCUS-H20-8K-RESOURCE-AUDIT-E2-MOUSE-ONLY.exe：独立实验鼠标 CPURAD 手动 updater。仅 LAMZU ORCUS H20 8K 原厂0.0.1.9、应用USB 37B0:0042 / bootloader 37B0:0043。其他型号不要刷。
- E2-manifest.json、SHA256SUMS.txt：安装器和嵌入 HEX 哈希、离线构建/回归、实际原厂版本及两种独立恢复包校验。
- read-only-tool/obs_e2_reader.py：一次性 E2 只读观测工具；不是驱动、配置器或升级器。
- recovery-e1：上一阶段用户已成功手动升级并完成一次只读实机观测的 E1 的原样恢复 EXE、E1 原 reader 及核对记录；实际从 E2 恢复至 E1 尚未测试。
- recovery-beta7：实际旧版本相容的 β7 原样鼠标恢复 EXE；从 E2 恢复至 β7 尚未在实机测试。

1. 如果现在 E1 基本功能有任何异常，不升级 E2。先备好可用备用鼠标、可靠数据线、不中断供电并记录现有 DPI、回报率、按键/传感器设置。没有实际恢复保证；不能承担风险就保留 E1。
2. 确认是这只 ORCUS H20 8K 有线鼠标，拔除不参与更新的接收器和其他被升级设备；不要更新接收器。关闭其他配置工具。
3. 在 PowerShell 对对应 EXE 执行 Get-FileHash -Algorithm SHA256 -LiteralPath 文件名，和 E2-manifest.json / SHA256SUMS.txt 对照；核对相符才考虑继续。自行运行 E2 MOUSE-ONLY EXE，确认界面是 RESOURCE AUDIT E2 且目标正确，再手动按 Update。未确认不按。更新中不拔线、不关机、不连续重刷。
4. 若 updater PASS，先测试移动、左右键和滚轮，以及有线重新连接；若有异常、重启、丢输入或设备不能识别，立即停止，不运行观测，按恢复说明处理。PASS 不是实机时序/资源安全确认。

## 一次性读取（仅在 E2 安装且正常输入之后）

在已安装原 Python 环境的这台电脑，进入本包 read-only-tool 文件夹，确认该目录的 reader/dependencies 哈希，执行：

    & 'D:\SuperLamzu\.venv\Scripts\python.exe' -B .\obs_e2_reader.py --once

只运行一次。当前 E1 或正式 β10 不应执行 E2 读取；若误执行，固件会拒绝魔数，不自动尝试其他命令。默认不加 --once 不进行 HID 操作。工具先核对原厂 VID/PID、MI_02、usage/65B feature、固件身份/版本/能力，再发送一个明确 op51 请求，读取最多四次同一回复（不重新发送），总超时5秒。任何响应异常、版本不符、nonce/schema/长度不符立即停止，不自动重试或刷写设备。不需要用户重复静止/移动实验，不需要改变任何回报率。

结果保存精确的 46B payload_hex（无序列号或路径）及解析值，便于复核。关注：

| 返回项 | 含义 |
|---|---|
| dppic130_raw (软件 GPIOTE130 域分配位图)、dppic132_raw (GRTC 域)、dppic134_raw (TIMER132/133 域) | 非原子的本核心原厂程序分配状态，不是 SPU 所有权 |
| grtc_free_mask_raw | 原厂 GRTC 软件分配位图，合法启动集合仅0xE080：CC7/13/14/15，实际启动已有原厂时间系统调用，不能占用初始集合 |
| p0_08_native_metadata_raw | 原厂 pin 描述半字，非硬件 GPIOTE channel 占用字段，不猜该字段其余语义 |
| gpio_dir / pin_cnf | 只读已在 E1 实测过的 GPIO 方向及输入配置；此前 bit8=0、PIN_CNF=0x0C（输入、上拉、SENSE/CLOCKPIN关闭） |
| grtc_after_read | 52位本地计数器的单次有效读取，busy/overflow拒绝；非边沿、非延迟 |
| host_request_ms | 包含主机固定等待的请求耗时，非运动/输入延迟 |

### 如何判断下一步

- 如果 DPPIC130 或 DPPIC132 软件位图的 bit3 已清，当前已验证的原厂 GPIO→GRTC 软件分配路线没有候选；停止推进该路径，不抢用已有通道。
- 如果 GRTC free mask 无有效位，停止该路径。如果显示全量 0xE080 而仍宣称已初始化，或位图超出已验证的集合，停止并复核版本/初始化时序。
- 如果 DPPIC134 bit3 已清，独立对应计数资源方向也没有该候选；即使三个域的 bit3 均空，原厂软件分配器的两个独立跨域申请仍会互相竞争。必须另证安全扇出，不能直接把两个相同通道编号捆绑。
- 如果 GPIO 配置与 E1 实测不同、pin metadata 表明已有回调/控制、读出不一致或版本不符，停止审计、先复核原厂占用。不能自动修改 GPIO。
- 若所有软件位图条件通过，只得到进一步研究的必要候选，**仍不等于实际控制权限或安全可用**。GPIOTE channel/CC/桥路/SPU归属、实际独占、计数与捕获一致性、signal 是否曝光帧，仍需分别证明。旧 GPIO 5Hz 已确认与有效表面运动相关，但不等于曝光帧。

## 手动恢复

若 E2 出现异常，停止读工具并关闭配置器，确认有线设备仍能识别。选择 recovery-e1 中原样 E1 恢复包（回到上一次实验接口），或 recovery-beta7 中已知旧版本恢复包（回到此前实机相容的版本）。核对 SHA256 后，如果用户决定恢复，通过同款原厂手动 Update 流程操作。不要混刷 receiver；设备无法识别、不能进入正常更新流程或失败，不要尝试未知 bootloader/连续重刷；使用备用鼠标并联系 LAMZU 官方恢复/售后。原厂工厂模式包不建议随意使用。E1、β7 的恢复**只经过包完整性/身份核验，不承诺实机恢复成功**。

## 离线证据的边界

E2 resource_timed 已在真实匹配的 β10 镜像上内存构建并通过24项直接 Thumb 请求回归，旧 E1 magic 拒绝、坏长度/nonce/magic/目标/profile/SET拒绝、三种状态中途变化拒绝且恢复请求成功；只读已明确的几个 RAM 字和 E1 已在实机证实可访问的 GPIO DIR/PIN_CNF/GRTC SYSCOUNTER。没有访问 GPIOTE、DPPI 控制器、SPU 的 MMIO，也没有调用原厂资源分配器。零MMIO写，RAM只写原命令包和栈，直接路径栈最高48B，相对 E1 多16B（实机水位尚未测）。原厂配方96组和ABI42组回归、原厂 GPIO GET4组、1/2/4/8k wired 和 RF 调度仿真，以及只读 reader 解析测试通过；接收器镜像字节不变且未打包。普通功能时序仿真未见额外定时操作，但这并不证明实机最低延迟/稳定性。研究详情见项目 PHASE_EDGE_NEXT.md。