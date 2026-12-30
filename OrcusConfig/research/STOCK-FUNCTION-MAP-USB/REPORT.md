# STOCK-FUNCTION-MAP-USB：ORCUS ZERO 原厂 0.0.1.9 普通 USB/HID、配置及生命周期子系统

## 一、范围与覆盖口径

对象：用户持有 ORCUS ZERO 的本地、既有可读 0.0.1.9 CPURAD image（SHA-256 a79c4593…ad7ed），与 W134（345e7f4c…06620）作同范围静态比对。只讨论普通 USB/HID、公有用户设置和普通连接/挂起/恢复。从既有可复核普通局部代码及历史离线回放整理，**不是完整可编译高级语言源码，也不是整个鼠标固件反编译完成**。无实机、无固件改写、无新资源/设备操作、无大范围指令扫描。不分析厂商私有负载、配对、密码、加密/鉴权、签名、升级、访问控制、特权资源或保护机制；未识别的整个区域留 unknown。

本轮新增且独立复核：

|覆盖对象（有限集合）|结果|未覆盖|
|---|---|---|
|已识别的 3 个真实 HID class 对象，FS/HS descriptor list|3/3 class、6/6 模板数组、3 份 report descriptor（91 / 163 / 20 B）直接解析，stock/W134 全部相同|真实主机已分配接口编号、端点地址及枚举后的描述符未读取|
|公共 HID 字段/包形态|1 个鼠标 report、6 个辅助 report 类型/ID 组合、1 个 Feature 封套共 8 种已公布描述符形态固定；两类 vendor auxiliary report 与 Feature 内容保持 opaque|各种报告真实发送频率、辅助按键功能驱动和厂商自定义数据意义未知|
|普通代码入口/回调目录|32 项，22 项有精确限定 span 并比较 stock/W134 字节一致，去重后共 1492 B 源字节；10 项仅有已有运行入点/边界证据，不猜完整函数长度|32 是已收录入口/块/veneer 数，既非完整函数数也非系统覆盖百分比。整份 image 的函数分母未知|
|已知 W140 普通用户设置|14/14 已白名单化的设置项族，另有普通 sensor 类型 read；既有 W140 保存的 29 种操作组合、每镜像192个正常配置事务、6镜像合计1152，配置 RAM/回复/调用保存次数一致|此轮仅核对旧证据，未重跑。实际硬件调参、非易失持久化、设备重启结果未验证|
|普通应用连接、挂起/恢复|已知普通 disconnect/connect/configure 应用事件，及已测试的 suspend/resume/wake 局部行为已整理|完整连接/电源有限状态机、实际休眠时序、物理 USB 取消、sensor/radio reconciliation、非典型路径未知|

证据等级：
- D：本地限定静态字节/结构或已知普通指针证据。
- B：既有实际原生 Thumb 普通路径离线回放，含明确的外部 fixture。不是实机观测。
- B-boundary：原生路径到已知普通服务边界，内部不在研究范围。
- H：过去实机记录；本轮不新增、不拼接版本测量。
- U：未证明；不可据此声称支持或强制改造。

`catalog.json` 是32项结构化函数目录，包括地址、限定 span 或 null、普通输入/输出、证据来源、排除范围。 `audit.py` 仅接受固定两份镜像，在已知 ordinary class/descriptor 指针和已有有限代码区段检查，标准 HID 短项解析和相等比对；没有写设备或对未知函数穷举。 `evidence.json` 为实跑结果。

## 二、USB/HID 接口与报告数据形态

### 1. 三类配置对象及速度模板（本轮 D）

|静态 class 对象|类别|FS list → endpoint 对象|HS list → endpoint 对象|公开 HID report 形态|
|---|---|---|---|---|
|0x23006ff4|Mouse，HID subclass1/protocol2|0x2300701c → 0x230079ef|0x23007008 → 0x230079f6|8 B Input（无显式 report ID）|
|0x23006fb8|Auxiliary：consumer/system/keyboard + opaque vendor envelopes，subclass1/protocol1|0x23006fe0 → 0x230079aa|0x23006fcc → 0x230079b1|report ID 1/2/3/4/5 Input 数据分别2/1/8/8/8 B；ID3 Output 数据1 B|
|0x23006f7c|配置 Feature envelope，仅按 HID 标准解释长度|0x23006fa4 → 0x23007965|0x23006f90 → 0x2300796c|64 B Feature（无显式 report ID），内容排除|

普通类初始静态 interface number 均为0，endpoint 初始地址均为0x81、interrupt IN、bInterval=1，鼠标 maxPacket=8，另外两类 maxPacket=64；速度对象独立，初始 HID descriptor 内 report length 为0。不能把初始化模板当作枚举完成后真实接口编号、端点地址或 report length。既有 `W152-LAB/audit152.py:32–59` 用三份原注册参数（各91/163/20 B）跑过普通 class 注册及 speed-specific 软件配置列表，未执行物理总线枚举。因此此处能证明逻辑拓扑、不能从重复 endpoint 模板推出活动端点冲突。真实 USB 速度/端点清单必须单独看 `release/USB-LINK-AUDIT`（用户须自行运行，仍不保证活动 pipe 的 interface 归属）。

### 2. 鼠标标准 Input report（本轮 D）

按 USB HID 1.11 Report Size/Count，从已知 report descriptor 逐项解释（bit offset 不含 ID）；与 W157 普通报告输出观察一致：

|byte offset|公开含义|位宽及范围|
|---:|---|---|
|0|按钮 1–5，另三位填充（constant）|5×1 bit，0/1 +3 bits padding|
|1|纵向滚轮|signed8，相对值，-127…127|
|2–3|X|signed16，相对值，-32768…32767|
|4–5|Y|signed16，相对值，同上|
|6|横向滚动 Consumer AC Pan|signed8，相对值，-127…127|
|7|无已定义 Usage，语义未确认|8 bits，descriptor 声明逻辑0–1；不假定为可利用空闲字节|

注意：纵滚原始 HID 数据为 signed8，与 W148 Windows RAWMOUSE 的带符号 16 位 Windows 滚动单位不同；两者不能直接等同、不能从原始报告字数反推物理刻度。辅助类 ID1 是媒体消费者数据16 bit，ID2 是 system control 3 bit + 5 bit 填充，ID3 是键盘数据64 bit 与 LED output 8 bit；有显式 ID 的 USB report 长度会额外增加 1 B。根据报告描述符可确定这些形态，却未证明普通键盘/媒体/LED 路径在当前模式下实际启用。辅助 ID4/5 及配置 Feature 的数据内容未作解析。

配置类的 Feature 数据长度64 B、无显式 ID；Windows HID API 的 buffer 另外提供 report-ID 字节，无 ID 时为0，故既有 W140 Windows 侧普通设置缓冲区65 B 与此公开封套一致。**不是两种不同物理包长度，也不意味着可泛化访问所有厂商功能。**

参考：[USB HID 1.11（Report Descriptor）](https://www.usb.org/sites/default/files/hid1_11.pdf)、[Microsoft HIDP_CAPS](https://learn.microsoft.com/zh-cn/windows-hardware/drivers/ddi/hidpi/ns-hidpi-_hidp_caps)、[Microsoft HidD_GetFeature](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/hidsdi/nf-hidsdi-hidd_getfeature)（只解释标准缓冲区约定）。

## 三、普通函数调用图（角色名为研究标签，不是原厂符号）

    普通 USB 软件初始化
        0xe0832aa  controller software state
        │             (物理初始化为外部边界)
        ├─ 0xe082d1c + 0xe077504 callback/context binding
        ├─ 0xe08271e register HID class/report descriptor
        │   → 0xe0824b6 select FS/HS array
        │   → 0xe082086 attach registered class to software config list
        └─ 0xe082c8a enable wrapper / 0xe082a30 endpoint software record
            (驱动/物理 enable fixture)
    
    并行 USB software SOF
        0xe07835c scoped IRQ software event origin (仅静态)
          → 0xe077294 post type5 → 0xe0772dc driver worker
            → 0xe081a80 iterate ordinary classes → 0xe0824a6 wrapper
                Mouse SOF 0xe080596 returns; auxiliary/config callouts null
    
    上游普通 report producer/owner (另见 ARCH-WIRED-LAB)
        → 0xe082684 HID ordinary submit boundary
          → 0xe082bac software controller enqueue wrapper
            → 0xe08326a existing endpoint queue
              ║ electrical IN / completion not measured
            known completion software event type6 → 0xe077294 → 0xe0772dc
              → 0xe082000 class selection → 0xe0824ec HID completion
                → 0x23004ea8 → 0x23002c5c mouse app completion 
                → original driver descriptor released via 0xe075f94
    
    应用生命周期（独立于 raw USB software type5）
        0xe0733ac ordinary application lifecycle event
        ordinary input lifecycle:
          0xe06dee8 suspend owner / 0xe06defc reset and resume
          0xe08048a ordinary report-ring reset boundary
        ordinary wake:
          0xe0734d4 recognized normal recovery wrapper
          → successful/permitted return → 0xe06df14 software input gate/time mark

0x2300… 是本地已知普通 copied-code veneer/应用函数位置，静态证据通过原厂已识别的 RAM copy 映射回原镜像，未现场读取 RAM。符号名表达已证的职责，**不代表完全重建 ABI、实现或调用者集合**。父项目其他普通传感器、SPI、运动、按钮滚轮 producer 路径见 ARCH-WIRED-LAB 和各自研究目录，避免在本目录重复。已知普通完成的 report owner 歧义见 W154（不在此修复）。

## 四、普通用户配置接口到应用

原厂可读镜像中，既有 W140 普通配置的 frozen offline differential 已证两个已知 handler 入点（0xe071fe8、0xe070c70）对以下有限用户功能正常响应和配置 RAM 更新；保存请求只确认抵达既有调度边界 0xe0737f4，不分析其内部。除了这些普通用户公开设置以外，其余分支未研究、不可声称处于目录覆盖内。

|用户功能族|普通已覆盖数据|物理边界|
|---|---|---|
|配置档|1–3、当前活动档读取/选择|真实跨 reboot 持久化、其它可选配置未知|
|Polling|500/1000/2000/4000/8000 的受支持设置选项|即使 UI 为8000，USB2 HS/FS、host IN token 和内部115 µs 采样计时分别是不同量|
|DPI 阶段 / DPI 表|活动档索引、现有 1–5 档 X/Y 配置；W140 UI 普通写入允许50–50000，现有档数保持；未分离 XY 时写入需相等|真实 CPI、传感器原始分辨率、档位实际应用均未测|
|LOD|已确认 sensor 类型下5档原厂预设|绝对实际高度、0.1 mm 自由调整未知，不可因标签精度宣称物理精度|
|六个布尔选项|直线修正、原厂 Motion Sync、Ripple、Hyper、独立 XY、Tracking 原厂模式|“Motion Sync”不是硬件曝光闭环；Ripple 不是公开已证0平滑|
|角度|原厂 -30…30°预设范围|实际角度作用和精度未测|
|休眠|已支持的1/5/10/15/20/25分钟配置|设置值本身不能证明实际电源休眠、唤醒路径及延迟|
|快速按键|两个原厂快触槽的普通布尔选择|实际按压及去抖/速度行为未测|

以上是14个普通用户设置族（DPI 阶段与表分列、六开关分列）。读取 sensor 类型是辅助识别，不算写入族。注意 W140 用户界面显示的 DPI/Lod/Rate/配置档是已读回的配置数值，并非物理传感器输出。旧 W140 按相同名义 rate 值时可免去重复写入，这是主机语义，不证明原厂两种不同编码内部完全等价。完整原厂菜单和未覆盖命令缺少可靠公开证据，留 unknown。

主机 W140 的普通交互高层逻辑（不是原生反编译）：
```text
读取明确的普通配置：
    核对唯一当前连接 / 版本
    读取活动档及现有受支持字段
    验证数值、档位和两端一致性
    普通快照成功 → UI 才能编辑
设置某一选项：
    用户明确确认该设置
    重新读取并比对旧快照；设备/配置状态变化则不沿用
    已相同的受支持值 → 不重复写入
    原普通设置操作仅一次；发生不确定结果则重新读取，不自动重发
    完整读回显示当前配置
设备/窗口生命周期变化：
    清空快照；关闭/取消阻止尚未开始的操作
    已经开始的单次调用未必能取消；读回前结果未知
```
W140 host 代码是已知可读应用自身，不等于原厂固件。W148/Quality1 只是独立的主机输入验收，不是传感器/射频测量。相关文件 `research/W140-LAB/FactoryForm.cs:138–248`、`FactoryProtocol.cs:177–249`、`OperationGate.cs`、`release/CTRL-QUALITY-AUDIT`。

## 五、正常连接、休眠和恢复的已覆盖行为

原普通 application lifecycle 与 raw USB driver 事件使用不同通道，二者出现相同 event number 无法混用。W153 既有断开、连接、配置普通通知序列，在原生普通状态下分别得到 mode0/connected0、mode1/connected1、mode2/connected1；物理 disable/enable 保留明确已有成功 fixture。W152 的同 mode2 配置通知没有独立普通 submit、没有清掉旧 ring；同 mode2 的软件 wake wrapper 在已供给正常 driver 返回0/-11时设置普通 source gate/time mark，-19时不置；这不保证真实物理设备已从 suspend 唤醒或正在按 USB 时隙服务。

W151 的普通 input owner 挂起与恢复：
```text
suspend(owner):
    原有线程挂起语义；普通 report ring 保留
resume(owner):
    先复位既有普通 report rings，再恢复原线程
    仍在 source FIFO 的等待者/消息，不等价于全部清空
    不把 ring 空位自动当作新消息事件
recognized normal wake:
    走原普通 driver recovery 入口
    仅在既有正常返回条件下置 source gate/time mark
    不凭 wake 或 SOF 自动重放未发送的普通 report
```
既有已等待 source FIFO 的线程状态2→0x12→2，同时 report ring 深度3→3→0；FIFO 等待者保留（W151 的原指令回放夹具）。另一受控顺序中线程持有尚未消费的原普通消息，resume reset ring 后仍可能恢复该消息并正常送入新 ring；实机发生率、host是否已收到旧报告和取消顺序未知。

所以“重新连接后 UI 能看到设备”或“内部 mode2”既不是采样相位重新锁定证明，也不是普通报告队列 epoch 已换新的证明。正确的下一步证据要区分：主机枚举状态、软件配置通知、应用线程状态、在途 USB descriptor、普通源 FIFO、真正 USB 完成，以及实际传感器工作态。当前不能声称完整硬件 SensorLock。

## 六、可复核文件及剩余项

```powershell
python -B audit.py
```
输出只包含标准 mouse/auxiliary HID report shape、vendor report envelope 长度、限定 span 的 SHA256 和有限覆盖指标。未解码私有负载；没有原始固件数据输出，也未执行既有重型回放。证据源均列于 catalog；优先：
- `research/ARCH-WIRED-LAB`、`research/W152-LAB/audit152.py`、`research/W153-LAB/audit153.py`、`research/W154-LAB/REPORT.md`
- `research/W151-LAB/REPORT.md`、`research/W140-LAB/native-differential.json`
- `phase_usb_submit_lifecycle.py`、本地明确可读 ordinary 3 个 HID 描述符。
- 上述链接的 HID 标准仅用于解释 USB 普通公共格式，不能代替 ORCUS 内部实现证据。

下一步尚未具体确认辅助普通键盘/消费控制报告的生成/释放者、主机活动 USB 描述符映射、真实连接/电源生命周期、硬件延迟、自身普通设置实际持久化。超出正常公开功能或未知边界保留 unknown。不可因32项入口目录和公共报告形态已核对而宣称已完整反编译。
