# 原厂普通 profile 默认模板及切换恢复语义

## 1. 找到真实普通默认模板的来源（不是旧 mock）

旧 Studio V3 曾提供一个明确普通有线“恢复当前配置”选项，其本地测试 mock 写死了1000Hz、LOD1.0、三档 DPI (400/800/1600)、sleep600秒和所有 flags off；原先 `stock-native-audit.py` 明确没有验证 actual default-data initialization/完整 profile reset。现在 W140 的合法 ordinary UI 刻意拒绝 reset，并无执行真实 reset 的必要。

沿这个**历史已有普通 UI route**做限定静态核对，stock/W134 `e0721e4..e072202` 的首个普通模板复制边界使用每个 profile 对应的只读源模板、已知普通配置目标及233-byte stride，调用 W158 已证的普通 byte-copy helper。我们仅确认此首个 boundary 和此前明确为普通设置字段的源字节，**不执行整个 reset、不执行其 full profile copy、不读取未知字段、不进入后续未确认服务**。不分析实际存储、权限、任何保护路径。

因此下表是原厂/现 W134 镜像中被旧普通 reset route 引用的**已确认源模板字段**，不是实机当前值、不是经过全 reset 后的最终值或初次开机状态。3个 profile 的已知字段逐字节一致，两镜像一致：

| 已知普通设置 | 此模板值 | 证据限制 |
|---|---|---|
| DPI档位 | 400、800、1600、3200、6400（X=Y） | 五档；非物理 CPI 校准 |
| 当前选中 DPI 档 | 第2档，800 / 800 | template选中stage，不代表整机active profile |
| 回报率 | code1，普通 UI=1000Hz | 不是实测轮询率、不是当前 W134 8K 配置 |
| LOD | code1，普通 UI=1.0mm | 非物理距离测量 |
| Mouse Motion Sync | **1（普通 UI on）** | 不能认作完整 SensorLock/曝光锁定 |
| Angle Snap | 0 | 普通 UI flag off |
| Ripple control | 0 | 非证明 sensor 内部全部平滑为0 |
| Hyper / Separate X/Y / Tracking | 均0 | 普通 UI 对应 flag，物理模式未确认 |
| Angle | 0 | 普通 signed 角度设置 |
| Sleep | **60秒** | 普通 timeout 配置，非实测休眠 |
| Rapid slots 1/2 | 0 / 0 | 普通 flags，不证明实际按键 latency |
| ordinary X-only correction | 0 | 已知普通内部变换字段，不是 W140 用户可见独立设置 |
| 普通四个 debounce/continuation timing bytes | **0 / 2 / 20 / 20** | 顺序为 pre-press、pre-release、post-press pending、post-release pending；非实测 |
| 独立 ordinary curve 档表/缓存 flag | unknown | 不在首个 ordinary profile copy 范围；后续 reset 未执行 |

按已经确认的 ordinary 软件 timeout 转换公式，四个 button delay bytes 名义分别产生0、63、625、625 tick（若以31250 ticks/s换算约0、2.016、20、20 ms）。零表示该软件阶段没有新增 timeout，**不是实际点击零延迟**；两个20是已知 post-accept pending/continuation 而非每次按下先等待20ms。Rapid 的真实触发和物理边沿到报告延迟仍须验证。

这也纠正旧 Studio V3 mock 的三个实质差异：真实已确认 template 是5档而非3档、60秒而非600秒、Motion Sync 普通 flag=1 而非0。此前虚拟默认1600 CPI fallback也不是该模板当前800DPI。**旧 mock 值不应作为厂家默认依据。**

## 2. 普通选档和软件缓存清理的区别

测试只把上表中已证明的普通字段逐项装入**虚拟 profile2**，不是执行 reset、不是作用到用户设备、不是复制整个 template。原厂现有合法13条 GET 均读到这些字段；sleep/rate/flags/Rapid 等不执行真正硬件应用。两套对照：

### A. 45000 DPI 过 cap 轴 residual，切换到模板800

- 已知普通 native fixture profile1 45000/45000，数学轴 scale ratio X/Y=9/8，产生 carry +1/-1；普通 delay cache 合法样例从独立已知 fields 形成1/3/5/7。
- 普通 `select(2)` 改 selected profile 后，合法 ordinary GET 已读到 rate=1000Hz、Rapid=0/0；但是旧 ratio/carry 与 delay cache **没有在选档 prefix 一起清除**。这个 GET 不是硬件生效证据。
- 只运行前述已验证的 `ordinary_profile_apply_prefix`，到普通 DPI callback 后停止：请求800/800，ratio1/1、scale disabled、carry清0/0。原厂与 W134 相同。这个 prefix 还未更新 button delay cache。
- 单独调用已有普通 delay cache copy helper 后，四个缓存 bytes 变为模板0/2/20/20。没有证明实际完整 profile apply、reset 或 IRQ 中间不会出现异步窗口；没有操作运行中的 button state/pending queue，不重复过去 W146/普通按键恢复研究。

### B. 按住普通 temporary DPI override 时切换到模板800

既有普通 temporary DPI helper 将有效设置为45000/20000，切换到模板 profile 后，已知 ordinary apply prefix **仍**采用此临时覆盖，驱动边界请求 cap 后40000/20000（ratio9/8、carry0）。明确调用已经确认的普通 override clear helper 后，才读回正常 effective 800/800、scale disabled。这里只验证既有普通软件 helper，未物理按压/松开映射按键或触发真实 reset。

这证明“从某个默认表读到800”与“当前有效输入确已800”不同，尤其是持有临时 DPI 的普通路径。切换生效与按钮缓存、普通 report 生命周期都有独立边界；不能通过硬断临时状态或修改低层资源来假装重置完成。

## 3. 未证范围及建议

- 独立 per-profile curve table/cached flag 不在首个已证 profile template copy 的目标范围，故不能证明默认 curve disabled、真正 reset 清 curve 或全部平滑为0；也不能证明后续 reset 不清它们。仅静态确认普通表/缓存位置相互独立，不遍历后续未知 reset 服务或额外读取未知数据。
- 此模板不包含已证明的整机初始 active profile 设置；没有执行 reset，未进入实际保存任务或介质，既有 `STOCK-PROFILE-SAVE-DETAIL` 已区分 RAM 值、dirty global work request、NVM完成。实际重启/readback和值、不同版本或用户保存的个性化信息仍 unknown。
- 普通模板 default rate=1000Hz + Motion Sync on，并不是最低延迟配置的建议，也不代表当前已刷 W134 设置。真正普通输入 latency/稳定性继续看可重复实测；不把假设的 reset 当修复。当前 W140 继续禁用 factory reset，已有普通读回最可靠；不新增未经验证重置指令、硬件操作或固件候选。

## 4. 复现

9个既有普通来源 SHA pin；5个 scoped 普通 code 片段一致；3个合法 profile template 中只取此前已知8组字段，不以全表长度或全固件反编译比例衡量，未知字段未读取。每镜像13个合法 ordinary GET、2个选档/override 原生 CPU 对照，均等价，重复JSON一致。`python -B verify_profile_default.py` 不执行 reset、实际设备、真实介质/flash、未知资源/权限、保护/鉴权/加密/签名或固件生成/刷机。

