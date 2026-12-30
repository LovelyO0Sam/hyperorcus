# ORCUS 普通 mode 标识、运行描述符与合法其它模式证据边界

## 结论

本次没有证明另一个可合法启动、可输入真实 decoded data 的 ORCUS mode1/2/3。历史 W134 已安装读回中的 sensor=4、配置回报率8000Hz，W145 已证其普通描述符与运动 producer/launch。没有重新跑 mode4，没有在虚拟CPU强制其它 mode 或伪造 valid decoded input，没有真实设备访问、未知服务或固件操作。**新增静态事实：普通内部 cap 标签、普通 sensor GET 的运行态字段及定时分派不是同一个概念。**

### 1. 普通源级分派中三种不同含义

| 已确定 ordinary 证据 | 精确的程序语义 | 不能推出来的结论 |
|---|---|---|
| 内部 mode tag（`e0728c4` 的1/2分支、`e0730bc` cap判断） | 在共同软件 divider/counter 清零后，传入1/2的已存在静态分支仅设置内部标签并返回；**mode2 cap数学判断仅读此标签** | 不代表用户 UI 当前 sensor=2，也不建立合法 mode2 传输/采样 |
| 普通 sensor model GET（新明确 route `e07181c..e07182e`） | 读的是另一运行态配置字段，0拒绝，非0作为 ordinary model结果；正常 W134 以前从该类普通 GET 读到4 | 不能把内部 cap tag 当该返回值；不存在合法替换其它 sensor 的证据 |
| 定时报告 selector（`e072a7c` 已知段） | 软件 divider到期后检查运行态描述符是否存在、其 launch callback 是否非空；若具备，调用 existing launch | 不根据内部 cap tag直接选择其它 sensor，因此缺描述符 fallback 不能当 mode1/2/3 已经成立的正常数据路径 |

原厂和 W134 完全相同的另两处静态分支：

- 普通 initializer 的比较值1/2/4中，4走已知 mode4 描述符安装路线；其它非1/2/4参数不走该安装，返回值1也不足以代表模式初始化成功。尤其没有看到这里存在可独立初始化 mode3 的合法普通路径。
- 已知 partial rebind 也只有4才安装该原厂描述符；其他参数只通过共用计数状态处理后返回，不能推导它们使用什么真实传感器、是否依赖另一阶段或保留上一状态。

先前 `STOCK-MOUSE-FUNCTION-DETAIL` 已证 mode2标签条件数学 cap=30000，其余该条件分支=40000。这里新增的是同一标签与用户 sensor model GET 运行态字段明确**不相同**，而不是再做一个无合法具体硬件来源的 mode2 测试。没有对 mode2 模拟物理 CPI、输出报文或补造合法配置。

### 2. 合法普通用户设置及实际来源

当前 W140 合法 rate SET 范围明确为500/1000/2000/4000/8000；旧 getter 兼容解释的其他 rate codes 不证明它们仍允许该 ORCUS 合法设置或独立新模式。普通 LOD 设置对实际 sensor identification=4门控。旧 Studio V3 的 `m.Sensor=2` 出现在拒绝不匹配 LOD 的 **mock 负例**，不是实物支持另一个 sensor/model 或 mode2 的记录。W145 的已知正常 mode4 producer及 descriptor 证明仍有效；人为缺 descriptor 的旧负例不能提升为其它 mode 的合法输入来源。

W145 之前已有4个普通 init/rebind调用点，本次只核对调用前的参数来自软件寄存器或已有状态值、非明确硬编码其它合法 mode；不追未知参数来源或硬件识别过程。之前 Tracking flag route 的 mode-service/返回值比较也无法证明其枚举与此内部 tag 相同；该支路保持未验证边界。**未确认普通用户开关能安全让这份已证固件进入 mode1/2/3。**

### 3. 不重复生成其它 mode 假模型

合法前提缺失时，本研究停止：

- 不强制 mode 值、不清除/替换现有 descriptor、不借旧空 descriptor fixture 制造貌似 normal motion fallback。
- 不猜未知传感器/物理资源或其它型号的数据、不同采样/回报 owner 或调度策略。
- 不声明非mode4 更低延迟、更精准、能支持完整帧同步或能实机稳定运行。

要继续此路线须已有明确普通公开配置合法性、同一 ORCUS 硬件实测普通模式识别/运动样本契约，以及正常初始化/生命周期和 descriptor 所有权证据；目前没有。优先保留此前已证 mode4 的普通正确性及软件低延迟工作，而非为模式号造新版本。

## 复现

`python -B verify_ordinary_mode.py`：10个此前普通证据 SHA pin，5个对应普通静态片段逐字节一致，4个已知普通参数调用锚点相符；既有 W134 安装记录仅提取已知配置和 sensor4事实，不复制其它用户设备信息。两次结果一致。未作 native 模式执行（含 mode4）、无新虚拟输入、无设备、未知硬件/资源权限、保护鉴权、加密签名、固件生成或刷机。新增普通 GET route 和三状态命名差别，未声称其它完整独立模式函数。
