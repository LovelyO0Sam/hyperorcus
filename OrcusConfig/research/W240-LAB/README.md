# W240 旧调节字写入固件 MRAM

**当前源码/W240B 修复版仅离线构建与测试，未刷写、未实机验证。** 协议 **0x0235**，仅鼠标，Crystal 接收器无需更新。最初的 W240 已由用户实机刷写并实测确认了下面的 PRIMASK 问题。

**2026-12-30 热修复（W240B，两轮）**：最初的 W240（HEX `f5b091cd…` / 更新器 `b497c69d…`）在 SET 后把 PRIMASK 恢复值保存在 r3，但 `legacy_save` 里的原厂 `NVM_WRITE` 会把 r3 改成奇数 MRAM 地址，`msr primask, r3` 因此把中断禁用，导致 APPLY 后驱动报“应用后传感器配置或接管状态不符”/“诊断读取失败”，鼠标一段时间不响应。第一轮修复让 `legacy_save` 保存/恢复 r3，`cfg_set8` 用 `push {r3,lr}`/`pop {r3,pc}` 保持栈对齐，并在 NVM 写失败时也走 PRIMASK 恢复路径。**第二轮修复（同日晚）**为 `legacy_apply` 补上 bank 切换/表写/最终恢复的全量返回值检查，失败恢复 bank 0 并报 0x12，消除“错误 bank 写”（偶发左右反向的头号嫌疑）。**请刷当前 W240B 更新器（EXE `a5738433…`）；不要使用旧 W240 `b497c69d…`/`bca69703…` 更新器或旧 HEX `f5b091cd…`/`c35f08cf…`。** W240 协议仍是 0x0235，驱动 1.24 不变。

## 目的

W239 的 CPI Downshift、Set-down 平滑、停后抗抖/死区、高 DPI 滤波（2 字节旧调节字）只保存在 RAM `0x230240A0/0xA1`，启动清零，因此重启后回到默认。W240 把旧调节字写入鼠标 MRAM 扩展槽 `0x1A72E0`，在固件启动时读回 RAM，在 arm 时校验并写传感器寄存器；不再依赖驱动重放。W236 控制器、W237 参考处理与 W238 重传锚点修复保留；仍不带 W238 的页 7 诊断计数。

**注意**：W240 只持久化这 2 字节旧调节字；R1 的相位、U、增益、门槛仍是易失参数，需要驱动按原方式设置。W240 启动后只把 NVM 值载入 RAM（页 8 w11 可见），真正写传感器寄存器仍在 arm（进入 mode 3）时发生。

## 协议

- 65 B Feature。有线 target 0 长度 8，无线 target 2，GET 长度 8，无线 SET 8 长度 16（其余尾零由中继裁剪规则保留）。
- 私用页只保留 **页 8**（GET/SET）、arm 页 10、stop 页 9；保留无线 SET 15 的长度行为。
- 页 2/3/4/5（原有代码池裁剪）和新增去掉的页 6/7 GET 均返回拒绝（A3）。页 11 也拒绝。
- 页 8 十二个字：w0 相位/周期基值/增益+门槛；w1 mode/status；w2 读数/帧计数（HW+4）；**w3 接受参考（HW+0x60）**；w4 busy；w5 miss；w6 hit；w7 积分/残差；w8 U/strong_run/boost/gap；w9 序号/来源/待消费/最近 END 相位；w10 解码数；**w11 旧调节字**（低字节 flags，高字节 highDpi，HW+0xA0）。
- 页 8 SET：`[14]` 相位、`[15]` 周期基值 U、`[16]` 增益|门槛，`[17]` 旧调节 flags、`[18]` highDpi。驱动 1.24 对 0x0235 始终发 5 字节；**3 字节 SET 会把未发送的 flags/highDpi 尾字节（通常 0）一并保存**，不要用 3 字节 SET 配置 W240。
- 旧调节字：byte3 bits 2–3 CPI downshift（0 默认 / 1 修复 / 2 禁用）；bit5 Set-down 平滑；bits 6–7 死区（0 默认 / 1=00 / 2、3=3F）。byte4 highDpi 0–4（0 跟随 / 1 关 / 2 低 / 3 中 / 4 高）。

## MRAM 持久化

- 使用 16 字节槽 **`0x1A72E0`**。stock 1.10 原厂 profile 读/写块为 `[0x1A7000,0x1A72D0)`（长度 0x2D0：读调用点 `0xE07398A`，写调用点 `0xE0736A8/0xE073724`），所以 `0x1A72C0` 仍在原厂 profile 块内，不能用作扩展槽。ORCUS 0.0.1.9 源码把 `0x1A72D0` 用作 PERSIST 扩展；W240 使用其后的 `0x1A72E0`，下一个已知原厂 owner 为 `0x1A8000`。只读写本槽，不碰原厂 profile、`0x1A72D0`、接收器或固件升级区。
- 使用的原厂函数是 **stock 1.10** 的 `NVM_READ=0x0E0735C4`、`NVM_WRITE=0x0E0735E0`，参数 `r0=offset, r1=buf, r2=len`，返回 0 成功。它们分发到内存映射 NVM 后端（`0x0E0847E4/0x0E08480A`，通过 `0x0E088668` 拷贝）；`NVM_WRITE` 要求 offset、buffer、length 16 字节对齐，本配方的 `0x1A72E0`/`0x230240B0`/16 满足。`ORCUS/mouse.py` 中的 `0x0E07359C/0x0E0735B8` 是 ORCUS 0.0.1.9 基线地址，在本 stock 1.10 镜像是不同代码，**不能使用**。
- 记录实际布局（16 字节，无 magic）：`[2]=legacyFlags`、`[3]=highDpi`、`[4]=legacyFlags^0xA5`、`[5]=highDpi^0x5A`。其余字节不由本配方写入（正常启动清零的缓冲区中为 0）。
- 读取校验：`NVM_READ` 返回 0、两组互补字节（`[2]^0xA5==[4]`、`[3]^0x5A==[5]`）与 `highDpi<=4` 全部通过才接受；否则保留现有 RAM 值（启动后为 0，即默认）。
- 保存：5 字节 SET 先把旧调节字写入 RAM `0x230240A0/A1`，再调用 `legacy_save` 写 16 字节记录；`NVM_WRITE` 返回非 0 时 SET 返回拒绝。注意 RAM 在保存前已更新，保存失败的 SET 被拒绝后如果仍被 arm，RAM 值可能生效到下次断电（见限制）。
- 启动：`hw_init` 在清零 RAM、恢复默认参数后调用 `legacy_load`，因此**开机后页 8 w11 立即显示持久化的旧调节字**；`legacy_load` 保存/恢复 r0、r3，不改变原厂启动钩子的返回值。
- arm：`legacy_apply` 再次调用 `legacy_load`（重新读 NVM），若 flags/highDpi 非零则写传感器寄存器；记录缺失或校验失败则跳过写入。
- PRIMASK：`cfg_set8` 进入临界区前用 `mrs r3, primask` 保存中断状态；修复版 `legacy_save` 的 push/pop 包含 r3（NVM_WRITE 会用 r3 做拷贝地址），且 `cfg_set8` 的 `push {r3,lr}`/`pop {r3,pc}` 保持 8 字节栈对齐；NVM 写失败通过 `cbnz r0,locked` 也执行 `msr primask, r3`。仿真验证真实 stock NVM 写路径返回后 PRIMASK=0。问题版 `f5b091cd…` 在此处会留下 PRIMASK=1。

## arm 时寄存器写

旧调节字为 0 时跳过全部写入；否则按 W239 相同序列：

- Downshift 修复：07F→0；00:4E=03、00:4F=1F、00:51=03、00:52=1F。
- Downshift 禁用：07F→5；05:44=45。
- Set-down 平滑：07F→12；0C:4D=02；07F→24；18:54=02。
- 死区：07F→6；06:6B=00（1）或 3F（2、3）。
- 高 DPI（1–4）：07F→13；0D:4F=00/80/81/82；07F→0；00:47=01；结束恢复到 bank 7。

**与 W239 的差异（2026-12-30 晚更新）**：W240 现在与 W239 一样检查旧调节写入：每个 bank 切换、每个 `run_tab` 表写对和最终 bank 7 恢复都验证返回值，失败即恢复 bank 0（stock mode-0 resting bank）并报 `first_failed (0x12)`，不再出现“bank 切换失败后写到错误 bank”的半写状态。数据值写（06:6B、0D:4F、00:47）仍不检查以适配代码池预算，失败只跳过该值，且前面是已检查的 bank 切换。`legacy_load/save` 已压缩为半字读写 + 0x5AA5 字异或校验；`legacy_apply` 复用 `hw_sync_enter` 序言存活的 r6=WR|1；故障注入用例见 `test240.legacy_guards`。实际效果与失败行为仍未实机验证。

## 驱动 1.24

- `SensorCfg.IsR1` 扩展到 0x0235；R1 名称显示 W240；SensorLock 页头改为 W235–W240，旧调节四项在 0x0234/0x0235 下可编辑。
- 对 schema>=0x0235，`R1Reference()` 读页 8 并规范化成旧页 7 数组：`r[1]=w[2]`（帧计数）、`r[3]=w[2]`（变化检测）、`r[5]=w[9]`（序号/来源/待消费/END 相位）、`r[8]=w[3]`（accepted）。`R1LegacyWord()` 对 0x0235 读页 8 w11；0x0234 仍读页 7 w9。
- `MeasureR1` 对 0x0235 不再把 w3 显示为“错误”，改为“接受参考”；旧调节字从页 8 w11 读取；不调用页 7 诊断。
- W240 下停用驱动 1.23 的主机侧自动重放/自动覆盖（`w239-preset.txt` 仅对 schema 0x0234 保存与恢复），避免主机预设覆盖固件 NVM 中的旧调节字；**W240 的旧调节以固件 NVM 为准**。打开驱动后旧调节数值来自固件启动载入的页 8 w11。
- 固定传感器 FPS、B/C 组、有线采样/8K 同周期实验在 R1 下仍禁用；ForceFPS 会与 R1 动态 U 冲突。
- 文件：`../../h20-driver/OrcusH20Config-W240-1.24.exe`（`OrcusH20Config-W240.exe`、`OrcusH20Config.exe` 与 `release/H20-DRIVER-ENDGAME-UI/` 同步）。SHA-256 `90d79a81273223966489f2d5dd004ca566edc6b2db4b5f01fb42af8d1511a0f9`。

## 操作

1. 用户手动运行 **W240B** 更新器 `../../release/W240B-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240B-R1-NVM-LAB-MOUSE-ONLY.exe`（修复版）。保留 W239、W238、W237、Previous、Recovery、原厂 1.10。**不要使用旧 W240 `b497c69d…` 更新器。**
2. 打开驱动 1.24，读取鼠标，确认协议 0x0235。SensorLock 页应显示固件启动时从 NVM 读到的旧调节字。
3. 设置相位/U/增益/门槛与四项旧调节，勾选允许接管并 APPLY。固件把 flags/highDpi 写入 MRAM，随后 arm 进入 mode 3 并写传感器寄存器。
4. 断电/重启（或拔插鼠标）后重新连接：固件启动时自动从 NVM 载入旧调节字到 RAM（页 8 w11 可见）；进入接管（mode 3）时由固件读取 NVM 并写寄存器。R1 相位/U/增益/门槛仍需在驱动中重新 APPLY。
5. 只读确认：`../W237-LAB/rf237.py 4`（接受 0x0235，页 8 专用；`rf237.parse8_240` 提供 w3 accepted / w11 legacy 字段）。异常时停止实验、断电重连，可手动回退 W239/W238/W237/原厂。

## 复现与测试

```powershell
python -B build240.py
python -B test240.py
python -B test_wireless240.py
# 驱动目录
python -B build_driver.py --w240
python -B test_driver.py --w240
powershell -NoProfile -File test_r1.ps1
```

- 修复后 W240.hex / W240B.hex SHA-256 `21997f2b4568d879945b24b38a832076a0a8fea8b5521a08c0adb3fbfbc7f58d`（含 PRIMASK 修复 + legacy 写校验，两轮）。
- 修复后 W240 更新器 SHA-256 `c8af5bcc40439e47b4cf8c6be0a62fee1882f46d405c6f39108f46ca853e69a7`；**推荐 W240B 更新器** `a57384339d2dd17cb9e4851b54351add23ddff2991e6ca217dcd9e60a47612a8`（salt/IV 每次重建变化，EXE 哈希随构建变化，载荷 HEX 一致）。
- 驱动 1.24 SHA-256 `90d79a81273223966489f2d5dd004ca566edc6b2db4b5f01fb42af8d1511a0f9`。
- `test240.py`：legacy=4（5 字节 SET 写 16 字节记录；断电新 RAM 启动后 hw_init 立即载入 HW+0xA0/A1；arm 写寄存器；默认零记录跳过；真实 stock NVM 写路径后 PRIMASK=0 且 NVM 记录正确）；legacy_guards=7（bank 切换/表写/最终恢复失败 → 0xa3+0x12、无错误 bank 残留写、恢复 bank 0；数据值写失败 → 良性部分应用）；`boot_init=2` 验证启动钩子返回值与状态清除；`hw_pages=9` 验证页 2/3/4/5/6/7/11 拒绝、页 8 为 0x0235；`factory_equal=192`、`ordinary=768`、`hard_recovery=16` 等全通过。
- `test_wireless240.py`：12 组界面 R1 载荷（schema 560–565）、5 字节旧调节载荷经中继、524 拍/送达 130/接受 129、页 8 w2=524/w3=129/w11 回读；页 2/3/4/5/6/7/11 拒绝。
- `test_driver.py --w240` 与 `test_r1.ps1` 12 组（schema 560–565，有线/无线）通过；W236–W239 重建 SHA 分别仍为 `c9200cb3…`、`dc79f934…`、`0914de0d…`、`d74e89c7…`。

## 未验证与回退

- **未刷写、未实机验证**：MRAM 槽 `0x1A72E0` 的物理持久化、断电保持、原厂 NVM 驱动在 `hw_init` 时的可用性、四项旧调节的实际效果、长期稳定性都未实测；槽位安全性基于现有源码（profile 区与两个已用扩展槽边界），不是硬件证明。
- 记录无 magic，只靠互补字节与 highDpi 范围；不可靠的部分写入/介质故障可能留下未被校验发现的值。校验失败会跳过，回到 RAM/默认。
- SET 保存失败时 RAM 已更新；被拒绝后若仍被 arm 可能临时生效至断电。驱动不会在被拒绝后 arm，但其他主机工具需注意。
- W240 去掉页 6/7 诊断和页 2–5 GET，且旧调节写寄存器的 WR 失败不再逐项检查；需要这些诊断请回退 W238/W239。
- 仍不是 SensorLock；RT/无线实际每报告帧数、零多帧与主机时序未证明。
