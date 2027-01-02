# ORCUS / Crystal USB 链路验收工具（主机单次只读）

无需刷机。独立于现有 OrcusConfig、固件和控制面板。没有自动运行、常驻任务、连接重置或设备配置修改。
只识别正常应用模式设备：

- LAMZU ORCUS 鼠标（37B0:0042）
- Crystal 8K 接收器（37B0:0036）

## 使用方法

请在普通权限的 PowerShell 中打开本目录，**自己运行**下列命令：

```powershell
.\USB-Link-Audit.exe --self-test
.\USB-Link-Audit.exe --read
```

不带参数只显示使用方法。--self-test 是纯离线，--read 才进行单次实际 Windows 只读查询。不要提升权限运行，不要修改系统策略。
如果 Windows 精简后缺少接口、权限不足或驱动拒绝访问，结果为 unknown，不升级权限、不改驱动。工具使用同步系统查询，每个目标最多 3 次 PnP 身份观察与 2 次 hub 端口信息读取，无循环或常驻跟踪；遇到系统本身查询无响应，可以关闭该工具。不会改变鼠标或接收器的连接状态。工具不保存任何日志或设备序列号，不上传任何信息。

程序输出 JSON 数组，各含鼠标与接收器结果。返回码 0 至少一个目标成功配对快照，3 两个目标均未确认（已输出具体理由）。--self-test 返回 0 全部通过，2 测试失败。

## 怎样理解结果

- status=paired-active-link-snapshots、speed=high：两次活动端口快照与三次当前目标 PnP 身份一致，系统报告高速 USB2（480 Mbps 总线速率），不代表实际鼠标回报率一定为 8000。
- speed=full：系统报告全速 USB（12 Mbps）。对于 bInterval=1 的 interrupt IN，标准名义服务间隔为 1000 µs；高速则为 125 µs。静态 bcdUSB、配置回报率、USB 端口标称速度都没有用于判断协商速度。
- interrupt_in：已配置普通 USB hub 返回的打开 pipe 的**活动** interrupt-IN 描述符，包含端点地址、单次最大包长、每服务机会事务数、bInterval。declared_nominal_period_us 只对 bInterval=1 的 FS/HS 给出，**不是实测 IN token 或端到端延迟**。
- classification=hs-and-mouse-template-match：已配置的有线鼠标 PID、配置值1、恰好一条 8B interrupt IN、与本地 stock/W134 实际模板字段 07 05 81 03 08 00 01 匹配。hub EX 仅给打开 pipe 列表，不提供 pipe→HID interface 的明确归属，所以只称“模板匹配”，不是已证明的 active-mouse-interrupt-in。若 Windows 分配了其他地址或多个 8B IN，则只报告 link 状态，不宣布鼠标端点匹配。接收器仅报告自身 USB 协商速度与开放端点；绝不据此确认鼠标无线链路、射频相位或 SensorLock。
- connection_epoch 是本次有效连接身份的 SHA-256 比较标签。对同一目标，在前后两次独立运行之间标签变化，旧记录不可继续比较。只保留比较标签，不输出原始 PnP 设备实例、序列号、hub 路径、原始到达/移除时间或 USB 地址。它不是对连续连接的绝对认证：Windows PnP 时间戳更新可能延迟，查询不是原子操作。即使两端标签相同，也**不能**证明两个快照之间从未断连。因此工具不生成 capture_epoch，也不伪造 ARCH-WIRED-LAB/audit.py 所需的 active-mouse-interrupt-in 证据。
- unknown：未能配对普通活动连接；例如设备缺失、同 PID 多个设备、PnP 属性缺失、两次 USB 地址、速度、配置、端点列表不同、重连历史变化、普通权限打不开 hub。拒绝比较，不补写旧值。

## 为什么比现有 Read-OrcusUsb.ps1 多做一次验证

原脚本已有目标 hub 只读查询，但输出 speed_code 与端点信息时没有将身份与生命周期跨检查。新工具使用 Windows CfgMgr32 的指定 VID/PID present-only 枚举、原厂正常 PnP 父 hub/端口、LastArrivalDate 及可用的 LastRemovalDate，再比两次设备描述符数值/已配置速度、USB 设备地址、普通 pipe 描述符。只打开父 hub 的标准接口，desiredAccess=0，唯一的 IOCTL 是 SDK 定义的 IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX（FILE_ANY_ACCESS 的只读端口信息）。未读取字符串描述符、用户 HID 输入、厂商命令、固件或安全相关接口。不枚举其他 VID/PID 的设备资料，不使用管理权限，无任何写设备调用。若返回 USB3 描述符或不认识的速度码则未知，避免把 EX 的 USB2 速度上限误作 USB3 当前速度。

依据：
- [Microsoft CM_Get_Device_ID_List](https://learn.microsoft.com/en-us/windows/win32/api/cfgmgr32/nf-cfgmgr32-cm_get_device_id_lista)
- [Microsoft 设备地址属性](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/devpkey-device-address)
- [Microsoft DEVICE_REGISTRY_PROPERTY](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/ne-wdm-device_registry_property)（USB 设备地址属性为 port number）
- [Microsoft IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/usbioctl/ni-usbioctl-ioctl_usb_get_node_connection_information_ex)
- [Microsoft USB_NODE_CONNECTION_INFORMATION_EX](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/usbioctl/ns-usbioctl-_usb_node_connection_information_ex)
- [Microsoft USB_ENDPOINT_DESCRIPTOR](https://learn.microsoft.com/zh-cn/windows-hardware/drivers/ddi/usbspec/ns-usbspec-_usb_endpoint_descriptor)
- 本机 Microsoft Windows SDK 10.0.26100.0 的 usbioctl.h（1-byte pack 的 35B header、11B USB_PIPE_INFO）、usbiodef.h（USB_GET_NODE_CONNECTION_INFORMATION_EX=274）、cfgmgr32.h、devpropdef.h、devpkey.h；此前 ARCH-WIRED-LAB 的两个固定 SHA 鼠标镜像描述符解析证据。

## 验证和边界

本版已用本机 .NET Framework 4.8 的 C# 编译器生成原生 Windows 控制台 .NET 程序，并实际执行 --self-test 与无参数入口。查看 SELFTEST.log / SHA256SUMS.txt。源文件 USB-Link-Audit.cs 可审阅；32 个模拟用例测试 HS/FS、两种 PID、端点差异、缺失、歧义、拔插、重连、地址/父接口/配置/速度漂移、非法数据、Opaque tag 的稳定性与更换。开发过程中 **0 次实机查询**，未运行 --read，因此仍未确认用户当前设备连接、系统接口权限、实际延迟或 SensorLock。可由用户安全地手动启动上述只读检查。

重编译示例（源与 exe 均在本目录，普通权限）：
```powershell
& "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /target:exe /out:USB-Link-Audit.exe USB-Link-Audit.cs
.\USB-Link-Audit.exe --self-test
```
