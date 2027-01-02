# W240 结果：旧调节字固件持久化（离线）

日期：2026-12-30。**当前 W240/W240B 修复版已构建并通过离线测试，修复版未刷写、未实机验证。** 协议 0x0235，仅鼠标；接收器 1.10 无需更新。最初的 W240（f5b091cd…）已由用户实机刷写，下面的热修复段记录了实机复现。

## 2026-12-30 热修复：W240B 修复 SET 后 PRIMASK 被清除

用户实机驱动 1.24 出现“应用失败：应用后传感器配置或接管状态不符”。检查发现更底层的问题：用户已刷的 W240（HEX `f5b091cd…` / 更新器 `b497c69d…`）在页 8 SET 的 `cfg_set8` 中用 r3 保存 PRIMASK，随后调用 `legacy_save`；`legacy_save` 调用的原厂 `NVM_WRITE` 在拷贝后把 r3 改为奇数 MRAM 地址（`0xE1A72EF` 一类），返回后 `msr primask, r3` 把 PRIMASK 写成 1，**中断被永久禁用**。结果：SET 实际保存成功，但 USB/HID 中断停止，驱动读回超时或读到旧状态，报“应用后传感器配置或接管状态不符”/“诊断读取失败”；设备过一段才恢复（实际由设备自身恢复/复位）。仿真用真实 stock NVM（不 stub）确认旧构建 SET 后 `PRIMASK=1`，NVM 记录仍正确写入。

修复（W240B，协议仍 0x0235）：

- `recipe240.legacy_save` 的 push/pop 增加 r3，保护 cfg_set8 的 PRIMASK 副本不被 NVM_WRITE 覆盖。
- `recipe235.cfg_set8` 用 `push {r3,lr}`/`pop {r3,pc}`（legacy_save 路径）保持调用时 8 字节栈对齐；NVM 写失败改为 `cbnz r0,locked`，也经过 `msr primask, r3` 恢复中断。
- `test240.py` 增加真实 stock NVM 路径：SET 后断言 PRIMASK=0、NVM 记录正确，arm 后仍为 0；legacy=4。
- 实机验证（仅限已刷的旧 W240）：驱动 1.24 读取当前 W240/mode 3/legacy=0x0164 正常；把高 DPI 1→2 后旧固件 SET 成功但驱动报“诊断读取失败”，随后设备长时间无响应；稍后设备恢复并显示 0x0264，说明旧构建能写 NVM 但会在 SET 后禁中断。修复版只做了离线仿真验证（PRIMASK=0），**尚未刷机验证**。

第二轮修复（同日晚上，同协议）：**legacy_apply 写校验**。旧构建的死区/高 DPI 内联写、bank 切换和最终恢复 bank 7 均不检查返回值，run_tab 表写失败也被忽略；仿真注入 (7f,13) 失败后 (0D:4F) 落在 bank 6，坐实“错误 bank 写”风险是“偶发左右反向”的头号嫌疑。修复后每个 bank 切换、run_tab 表写对、最终 bank 7 恢复都检查，任何一笔失败恢复 bank 0（stock mode-0 resting bank）并返回 0，由 `hw_sync_enter` 报 `first_failed (0x12)`；数据值写（06:6B/0D:4F/00:47）仍不检查以适配代码池预算，失败只跳过该值且前面是已检查的 bank 切换。配套：`legacy_load/save` 压缩为半字读写 + 0x5AA5 字异或校验（净省 16+4 字节），`legacy_load` 返回 flags|highDpi<<8 到 r3（保留写 HW+0xA0/A1、保持 r0/r4/r5/r6）；`legacy_apply` 复用 hw_sync_enter 存活的 r6=WR|1；新增 `legacy_guards=7` 故障注入用例锁定中止/部分应用语义。

修复后产物：W240.hex / W240B.hex SHA-256 `21997f2b4568d879945b24b38a832076a0a8fea8b5521a08c0adb3fbfbc7f58d`；W240 更新器（重建）SHA-256 `c8af5bcc40439e47b4cf8c6be0a62fee1882f46d405c6f39108f46ca853e69a7`；**推荐 W240B 更新器** `release/W240B-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240B-R1-NVM-LAB-MOUSE-ONLY.exe` SHA-256 `a57384339d2dd17cb9e4851b54351add23ddff2991e6ca217dcd9e60a47612a8`。驱动 1.24 不变（`90d79a81…`）。旧 W240 更新器 `b497c69d…` 与首轮重建的 `bca69703…`、W240B 更新器 `95ce4f44…` 均不含写校验修复，不要再使用；旧 W240 HEX `f5b091cd…`/`c35f08cf…` 不要刷。

## 结论

W240 把 CPI Downshift、Set-down 平滑、死区、高 DPI 滤波的 2 字节旧调节字写入鼠标 MRAM 扩展槽 `0x1A72E0`（16 字节）。固件启动钩子 `hw_init` 读取并校验记录后立即载入 RAM `0x230240A0/A1`（页 8 w11 可见）；arm（进入 mode 3）时 `legacy_apply` 再读 NVM 并写传感器寄存器。断电重启后不再依赖驱动重放旧调节字。R1 的相位/U/增益/门槛仍是易失参数。

## 关键证据与边界

- **stock 1.10 镜像分析（本机 `DEEPSEEK-STOCK-LAB/v1.10/inputs/mouse_cpurad.hex`）**：`NVM_READ/WRITE` 封装在 `0x0E0735C4/0x0E0735E0`，分发到内存映射 NVM 后端 `0x0E0847E4/0x0E08480A`（读/写以 `0x0E088668` 拷贝；写要求 offset/buffer/length 16 字节对齐）。原厂 profile 读/写块是 `0x1A7000` 起长度 `0x2D0` 字节（读调用 `0xE07398A`、写调用 `0xE0736A8/0xE073724`），即 `[0x1A7000,0x1A72D0)`；`0x1A72C0` 仍在原厂块内。
- `ORCUS/mouse.py`、`superlamzu/target.py`、`superlamzu/settings.py` 与 `ORCUS/advanced_checks.py` 属于 ORCUS 0.0.1.9 基线：该基线把 profile 范围视为 `[0x1A7000,0x1A72C0)`，并把 `0x1A72C0`/`0x1A72D0` 用作扩展；它使用的 NVM 地址 `0x0E07359C/0x0E0735B8` 在 stock 1.10 是不同代码。W240 未采用这些地址，改用 stock 1.10 的 `0x0E0735C4/0x0E0735E0`；槽选在 `0x1A72D0` 之后的 `0x1A72E0`（下一已知 owner `0x1A8000`）。
- W240 只调用 stock 1.10 的 NVM_READ/NVM_WRITE 读写本槽，不修改原厂 profile 区（含 `0x1A72C0`）或 `0x1A72D0`。后端是直接内存映射拷贝，不需要初始化/等待 worker；这由函数实现证明，物理介质持久化仍需上机确认。
- 记录实际布局：`[2]=flags`、`[3]=highDpi`、`[4]=flags^0xA5`、`[5]=highDpi^0x5A`；无 magic，其他字节不在本配方写入。`legacy_load` 检查 NVM_READ 返回 0、两组互补和 highDpi<=4。
- 启动钩子 `hw_init` 挂在原厂 `0xE080656`，晚于原厂配置加载路径（`bin/source` 中 ORCUS 的 `orcus_queue_init` 挂 `0x0E0805EA` 且已调用 NVM_READ）。该时序为源码证据，未硬件实测。`legacy_load` 保存并恢复 r0/r3，开机钩子返回值不变。
- W240 保留 W238 的重传锚点修复（`dup_fix=True`），但**不含 W238 诊断计数**。页 2/3/4/5/6/7/11 全部拒绝，只保留页 8、arm 10、stop 9 与无线 SET 15 行为。
- `legacy_apply` 写传感器寄存器时不再检查逐项 WR 返回值（表写、0D:4F、00:47、恢复 bank 7 都忽略返回值）；只检查 NVM 读取/记录校验和 SET 时的 NVM_WRITE 返回值。实际效果未实测。
- 保存失败时 RAM 已先更新。驱动在 SET 被拒绝后不会 arm，但其他主机工具若继续 arm，可能让 RAM 值生效到断电。

## 离线测试

`python -B test240.py`（exit 0）：

| 项目 | 结果 |
|---|---:|
| recipe_equal | 7 |
| auto_start | 8 |
| controller | 270 |
| motion_gate | 4 |
| watchdog | 1 |
| register_guards | 27 |
| repeated_stop | 50 |
| takeover | 6 |
| wrap_stats | 8 |
| route_order | 5 |
| realign | 9 |
| diagnostics | 2 |
| factory_equal | 192 |
| ordinary | 768 |
| hard_recovery | 16 |
| bench_guard | 1 |
| hw_pages | 9 |
| reinit_cmd | 2 |
| bench | 6 |
| boot_init | 2 |
| random_state_fallback | 2 |
| hw_feed | 7 |
| real_pipeline | 4 |
| sync_fail | 1 |
| legacy | 4 |
| legacy_guards | 7 |

补充：

- `legacy_test` 第一段：init_hw 仅 stub NVM 一次（无记录），页 8 SET `[20,90,1,0xA4,3]` 返回 A0；记录写入 `0x1A72E0`，`[2..5]` 为 `A4,03,A4^A5,03^5A`；页 8 w11=0x03A4；arm 后 fake sensor 寄存器为 downshift 修复 `(0,4E/4F/51/52)=(3,31,3,31)`、平滑 `(12,4D)/(24,54)=(2,2)`、死区 `(6,6B)=0x3F`、高 DPI `(13,4F)/(0,47)=(0x81,1)`，且 bank 回 7。`legacy_guards=7`：bank 13/dsfix 表/恢复 bank 7 失败 → 0xa3+0x12、无错误 bank 残留写、bank 0（(7f,0) 失败时停在 bank 7，属文档边界）；smooth 表 (0x54,2) 失败 → 中止；数据值写 (06:6B)/(00:47) 失败 → 良性部分应用，arm 成功且 bank 一致；无 stock replay。
- 第二段：新模拟 RAM（断电）保留 NVM 记录；`hw_init` 后立即断言 `HW+0xA0=flags`、`HW+0xA1=3`（开机载入）；随后不发送 SET，只 arm 仍写同样寄存器并通过；页 8 w11 回读 0x03A4。
- 第三段：默认无记录（NVM stub 返回 0）启动/arm 不写任何旧调节寄存器；页 8 w2/w3 等正常。
- `boot_init=2`：验证启动钩子 selector 清除状态、magic、FF01/0x70，以及非 2 选择器不清除；NVM stub 保证开机 `legacy_load` 不进入仿真等待循环。
- 哈希：`test240.json` 记录 `sha256=21997f2b4568d879945b24b38a832076a0a8fea8b5521a08c0adb3fbfbc7f58d`。

`python -B test_wireless240.py`（exit 0）：

```json
{
  "sha256": "21997f2b4568d879945b24b38a832076a0a8fea8b5521a08c0adb3fbfbc7f58d",
  "compiled_payloads": 12,
  "legacy_payload": "00000002100116007a01000000587f145a01a403000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
  "frames": 524,
  "delivered": 130,
  "accepted": 129,
  "legacy_word": 0
}
```

- 编译版驱动 1.24 生成 6 种 schema（560–565）的 12 组 R1 载荷（每种 run/gain 组合），经 relay bit-exact 后页 8 回读相位/U/增益；协议 0x0235。
- 5 字节旧调节载荷 `PackR1Ex(565,20,90,1,40,0xA4,3)` 经中继：页 8 w11=0x03A4。
- 页 2/3/4/5/6/7/11 GET 被拒绝（163）；页 8 GET 成功。
- Crystal R45 Thumb ACK 注入：524 拍，送达 130，接受参考 129（w3=delivered-1），w9 来源=2，w2=524；无页 7 后旧调节 w11=0。
- 反向检查：修改回包 nonce/相关字节会被 `rf237.parse` 拒绝；仅用 `rf237.parse8_240` 解析 W240 页 8 新布局。

## 驱动与工具

- 驱动 1.24 `OrcusH20Config-W240-1.24.exe` SHA-256 `90d79a81273223966489f2d5dd004ca566edc6b2db4b5f01fb42af8d1511a0f9`，同步到 `h20-driver/OrcusH20Config.exe`、`OrcusH20Config-W240.exe` 和 `release/H20-DRIVER-ENDGAME-UI/OrcusH20Config.exe`、`OrcusH20Config-W240.exe`、`OrcusH20Config-W240-1.24.exe`。
- 1.24 变更：`SensorCfg.IsR1` 扩到 0x0235；页 8 规范化为旧页 7 参考数组（`r[1]=w[2]`、`r[3]=w[2]`、`r[5]=w[9]`、`r[8]=w[3]`）；`R1LegacyWord` 对 0x0235 读页 8 w11；`MeasureR1` 将 w3 显示为“接受参考”而非“错误”，旧调节从 w11 读取且不调用页 7 诊断；SensorLock 页/状态/说明适配 W240。
- W240 下主机侧 `w239-preset.txt` 自动保存/重放**不启用**（仅 schema 0x0234 使用），避免驱动用主机旧值覆盖固件 NVM。固件 NVM 是旧调节字的权威来源。
- `test_driver.py --w240` 通过；`test_r1.ps1` 通过 12 组 schema 560–565（有线/无线）UI 用例，含旧调节控件在 564/565 启用、W240 页 8 参考映射断言。`rf237.py` 接受 0x0235 并新增 `parse8_240`。
- 修复后 W240 更新器 `release/W240-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240-R1-NVM-LAB-MOUSE-ONLY.exe` SHA-256 `c8af5bcc40439e47b4cf8c6be0a62fee1882f46d405c6f39108f46ca853e69a7`（每次重建 salt/IV 变化，EXE 哈希随构建变化，载荷 HEX 一致）；**推荐 W240B 更新器** `release/W240B-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240B-R1-NVM-LAB-MOUSE-ONLY.exe` SHA-256 `a57384339d2dd17cb9e4851b54351add23ddff2991e6ca217dcd9e60a47612a8`；两个更新器均内嵌 `21997f2b…` HEX；manifest 的 `packed_sha256` 与最终 HEX SHA 一致，`stock_layout_equal=true`，`hardware_validation=not performed in this build`，`automatic_flash=false`。**未运行更新器。**
- 旧版本重建摘要未变：W239 `d74e89c7…`、W238 `0914de0d…`、W237 `dc79f934…`、W236 `c9200cb3…`。W239/W237/W238/W236 离线测试通过（W235 的 `test_host235.py` 重建偶发触发既有 Keystone 分支宽度重定位保护，属跨进程非确定性，与 W240 改动无关；W240 构建多次一致）。

## 仍需上机确认

1. 手动刷写 W240 后读取鼠标协议 0x0235/mode、页 8 w11 与四项旧调节实际寄存器效果。
2. 设置并 APPLY 后断电，重新上电/拔插，确认页 8 w11 在未 arm 时就显示持久值（`hw_init` NVM 读取生效），arm 后寄存器恢复。
3. `0x1A72E0` 在原厂 NVM 介质上的物理持久化、与 `0x1A72D0` 及 `0x1A8000` 的长期兼容性，以及 `hw_init` 时机调用 stock NVM_READ 的实机安全性（后端为直接内存映射拷贝，但未上机）。
4. 无线真实 Crystal 中继下的 5 字节 SET/NVM 写入和长时稳定性。
5. 回退路径：异常时停止实验、断电重连，手动使用 W239/W238/W237/原厂 1.10。以上不等于 SensorLock。
