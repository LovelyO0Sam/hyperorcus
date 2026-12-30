# ORCUS 普通电量响应、充电状态及休眠设置关系

## 1. 先核对现有普通控制面板究竟展示什么

`control-studio-v3/NativeProtocol.cs` 中，旧普通控制面板读取一个两字节 `battery` 结果，并用“长度=2，第二字节≤100”确认已有普通鼠标回复可用。在旧 `ReadNative` 中这个检查属于读配置前后的普通状态确认，不是周期性的电量监控。`NativeCheck.cs` 的例子始终返回 `[0,80]`，是旧的 mock，不是实机电量日志。`NativeSnapshot` 与 `NativePage.cs` 不保存或展示 battery、charge 字段。

当前 W140 的 `FactoryProtocol.cs` 与 `FactoryForm.cs` 同样没有电量/充电显示字段。W140 的睡眠选项是已知合法秒数设置，并非显示硬件当前正在休眠。不能将旧普通状态检查误称为 W140 实时电量、充电显示或休眠检测。

## 2. 新确认的普通原厂 battery GET 软件语义

stock/W134 普通 battery GET route `e072180` 原始指令逐字节一致，确有两个独立缓存源字节及 100 上限检查；没有证据支持将第一字节命名为充电状态。其普通代码可读为：

```
ordinary_battery_status_reply():
    if not existing_opaque_validity_service(): reject
    percent = cached_percentage_byte
    if percent > 100: reject
    status = cached_first_byte  // physical meaning unknown
    return two_bytes(status, percent)
```

第二个字节的 0–100 范围与已有 UI 源码普通电量用法一致。这里“cache”只表示这条原始普通路径在已有 gate 返回后读取两个 RAM 字节，不证明底层服务何时更新、实际值的物理来源或 freshness。只执行上面 ordinary getter，已有 gate 全程明确 stub，真实内部电源/ADC/PMU、设备命令、硬件服务均未执行、未分析。拒绝时不把剩余请求缓冲当有效回复；模拟内层成功未走实际传输封装。

真实普通指令回放的示例（均为**虚拟 RAM fixture**，不是实机电量）：

| 虚拟来源条件 | 已知普通 gate fixture | 结果 |
|---|---:|---|
| first=0, percent=0 | 1 | 两字节[0,0] |
| first=1, percent=1 | 1 | [1,1] |
| first=0, percent=20 | 1 | [0,20] |
| first=1, percent=50 | 1 | [1,50] |
| first=0, percent=80 | 1 | [0,80] |
| first=1 或0, percent=100 | 1 | 各自有效上限 |
| 虚拟缓存 percent=101（不合法状态） | 1 | 拒绝 |
| 合法 percent=0 或50 | 0 | 拒绝 |

第一字节不经该 ordinary getter 的额外转换，且与第二字节上限独立。示例0/1不代表已证充电/未充电，也不意味着只有两个枚举值。Gate 允许条件未查明，不能将拒绝直接解释为鼠标休眠、电量耗尽或充电状态；旧 host 只能显示无法确认可用回复这一事实。正常读取本身除已有 opaque gate 外无另一个普通调用，没有修改两缓存字节或当前配置数据；**不证明 opaque gate 内部不更新状态**。

## 3. 与普通 sleep / input latency 的证据分界

前一项 `STOCK-IDLE-LIFECYCLE-DETAIL` 已验证合法 user Sleep 60/300/600/900/1200/1500 秒普通配置、普通 timeout tick 转换和有限虚拟重臂/恢复链路。该研究还区分普通无线 motion/滚轮驱动刷新请求、静止零XY和无 decoded callback；没证明物理 sleep/wake。现有明确普通证据没有将电量 byte、第一状态 byte 或某个低电阈值绑定到这些输入/恢复任务。

新增对照：两个合法 profile（3200 DPI fixture），一档存60秒、一档900秒；普通 profile 1→2→1 选择后，各自合法 GET 仍是自己的休眠设置，在相同虚拟 battery cache + gate 条件下 battery reply 一致。每组分别使用[0,80]和[1,20]，无 profile/sleep 字段变化。这里没有执行实际休眠和充电行为，不能推断低电量以后不会降帧率/回报率、不会触发休眠或改变 wake latency。

| 事项 | 当前证据 |
|---|---|
| 电量界面候选整数 0–100 | 普通缓存返回范围与旧源码使用确认；不是校准测量 |
| 第一字节是否 charging | unknown；不能猜0=放电/1=充电 |
| 百分比计算（线性/查表、舍入、滞回） | unknown，无已知普通可读入口 |
| 采样、缓存更新时间/数据 age | unknown；请求到达或旧 source 检查不是采样计时 |
| 低电量与自动关机、回报率或传感器模式关系 | unknown；未证明额外普通应用入口，不追未知功耗硬件 |
| 合法 sleep timeout 设置 | 已有普通 profile 与 native 软件证据；与电量所有者未建立因果 |
| 实物充电/低电量时真实输入延迟 | 无实测 |

## 4. 复现结果 / 交付

- 8 个既有合法来源 pin；5 个 scoped ordinary route/公共回复片段在 stock 与 W134 一致，其中 battery GET 是本研究的新普通 route，不是5个新独立函数。
- 每镜像10个原始普通 getter 情况，另3组合法 profile/sleep 选择、6个 GET 对照；两镜像相同、两次运行 JSON 一致。原 factory UI 的旧 `battery` 状态检查和 mock 只做静态源证据，不启动 UI 或联机。
- 无 charge status 新协议、低电量优化或固件候选可安全推出；不扩大分析到未知硬件。若将来普通控制面板新增经支持的只读 battery 页面，应把未经物理确认的第一状态字节保持 unknown，电量刷新失败显示不可用而不是0%、不承诺实时电量；当前无新 UI/firmware 发布。

入口 `python -B verify_battery_status.py` 只读原厂/W134 和已知合法来源。独立证据及索引保留，未访问设备、未知硬件资源、安全权限、保护、配对鉴权、加密签名，也未生成固件、刷机或变更旧文件。
