# W239 旧传感器调节恢复（CPI 降档 / 平滑 / 死区 / 高 DPI 滤波）

**W239 已离线构建与测试，未刷写、未实机验证。** 协议 **0x0234**，仅鼠标。

## 背景

用户反馈驱动 Advanced Sensor 页的 CPI Downshift、Set-down 平滑、停后抗抖/死区、高 DPI 滤波不可调。原因不是界面丢失，而是 W235–W238 的 R1 页 8 SET 只接受 3 字节（相位、U、增益/门槛），固件不再存储/执行 W226–W233 的旧配置字，驱动因此在 R1 下禁用这些控件。

W239 在保留 R1 SensorLock（W236 控制器、W237 参考处理、W238 重传锚点修复）的同时恢复这些旧调节。

## W239 改动

1. **扩展 R1 页 8 SET 载荷**：前 3 字节仍是相位/U/增益+门槛，后 2 字节为旧调节字：
   - byte 3 `legacyFlags`：bits 2–3 CPI downshift（0 默认、1 修复、2 禁用）；bit 5 Set-down 平滑；bits 6–7 死区（0 默认、1=0x00、2/3=0x3F）。
   - byte 4 `highDpi`：0 跟随 Ripple、1 关闭、2 低、3 中、4 高。
   - 固件存到 `0x230240A0/0xA1`（boot 清零 0x23024000–0x230240AF）；旧值经页 7 w9 低 16 位回读（低字节 flags、高字节 highDpi）。0 负载保持旧行为（不做旧寄存器写）。
2. **arm 时应用旧调节**：`hw_sync_enter` 在 bank 7 成功后调用 `legacy_apply`（仅 W239 且旧调节字非零）：
   - CPI downshift 修复：`00:4E=03, 00:4F=1F, 00:51=03, 00:52=1F`；禁用：`05:44=45`。
   - Set-down 平滑：`0C:4D=02, 18:54=02`。
   - 死区：`06:6B=00`（模式 1）或 `3F`（模式 2/3）。
   - 高 DPI 滤波：`0D:4F=00/80/81/82`（1–4）并在 `00:47=01`；0 跟随 Ripple 不写。
   - 结束恢复 bank 7；任一寄存器写失败返回接管失败（`HW+3=0x12`）。
   - **只检查 WR 返回成功，不逐项回读寄存器值**；因此旧调节实际生效仍需上机验证（与 W226–W233 `cfg_apply` 的逐项读回不同）。
3. **固定传感器 FPS 仍未恢复**：它直接写 `06:53/06:62/07:42`，会和 R1 的 U 动态调节冲突；驱动在 R1 下继续禁用 ForceFPS。
4. **为代码池腾空间**：W239 去掉本地 GET 页 2/3/4/5 处理与分发（及其 page2/stats 代码）；保留本地 GET 6/7/8 与页 8 SET/9/10/15。无线 target 2 GET 仅页 6/7/8。**W238 新增的参考拒绝/全空读计数（页 7 w0/w2/w6/w7）在 W239 中不包含**；W238 的重传锚点修复保留。W239 页 7 恢复 W237 字段布局，w9 改为旧调节字，w10/w11 保持原字段。
5. 驱动 1.21：`SensorCfg.IsR1` 到 0x234；LoadR1 对 W239 读取页 7 w9，回填并启用 CPI Downshift / Set-down 平滑 / 死区 / 高 DPI 滤波；R1 下 ForceFPS、B/C 组、btnTiming/btnStudy 仍禁用；APPLY 经 `PackR1Ex` 发送 5 字节并读回旧调节字验证。SensorLock 页采样后显示 W239 旧调节字。

## 产物

- W239.hex SHA-256 `d74e89c79fb44b89a6c27b0a46c79eea6f91c3a632d064f528aae9a58f1e4241`（`build239.py` 可复现）。
- 更新器：`../../release/W239-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W239-R1-LAB-MOUSE-ONLY.exe`，SHA-256 `ee536dc02da6dde0472d32c1d50ccd9127c07c3ec07a78e6c1b1c924beb1dfed`；`packed_sha256` 等于 HEX SHA，`stock_layout_equal=true`。未运行更新器。
- 驱动 1.21：`../../h20-driver/OrcusH20Config-W239.exe` SHA-256 `764d4f6b4f8ed271279bc31dd1b10f910d0a89e424028a2bcfd7ac6b185efc5d`；已同步 `release/H20-DRIVER-ENDGAME-UI/OrcusH20Config-W239.exe` 与 `OrcusH20Config.exe`。`h20-driver/OrcusH20Config.exe` 因当时正被运行中的 1.20 驱动占用未能覆盖，仍为 1.20；请用 `OrcusH20Config-W239.exe`（或关闭旧驱动后使用发布目录的 1.21）。1.19/1.20 分别保留为 `OrcusH20Config-W237.exe`、`OrcusH20Config-Previous-21831334.exe`、`OrcusH20Config-Previous-54CECF78.exe`。
- 校验：`evidence/verified.json`。

## 离线验证

- `python -B test239.py` 通过：`recipe_equal=7, auto_start=8, controller=270, motion_gate=4, watchdog=1, register_guards=27, repeated_stop=50, takeover=6, wrap_stats=8, route_order=5, realign=9, diagnostics=3, factory_equal=192, ordinary=768, hard_recovery=16, bench_guard=1, hw_pages=7, reinit_cmd=2, bench=6, boot_init=2, random_state_fallback=2, hw_feed=7, real_pipeline=4, sync_fail=1, legacy=2, sha256=…`。
  - `legacy=2`：flags=0xA4（降档修复 + 平滑 + 死区 2）、highDpi=3 时，arm 后伪传感器寄存器 00:4E/4F/51/52、0C:4D、18:54、06:6B、0D:4F、00:47 均为预期值且 bank 回到 7；页 7 w9 回读 0x03A4；旧调节字全零时完全不写这些寄存器。
  - `hw_pages=7`：GET 页 2/3/4/5 在 W239 上拒绝，6/7/8 返回 0x0234。
- `python -B test_wireless239.py` 通过：12 组驱动 1.21 的 schema 564 R1 载荷经中继裁剪进入真实 Thumb；另注入 5 字节旧调节载荷（`14 5A 01 A4 03`）后页 7 w9 回读 0x03A4；ACK 合成 524 拍、送达 130、接受 129。
- 驱动：`test_driver.py --w239` 通过；`test_r1.ps1` 通过 10 组 R1 UI 用例（含 schema 564 的旧调节控件启用/禁用门控）。
- 回归：W238/W237/W236 重建 SHA 分别仍为 `0914de0d…`、`dc79f934…`、`c9200cb3…`。W236 regression 另行复跑通过。
- `rf237.py` / `analyze_rf.py` 接受 0x0234（页 7 w239 布局）。

## 未验证与回退

W239 未上机：旧调节寄存器的实际效果、与 R1 运动的交互、无线 SET 5 字节载荷经真实接收器中继、长时间稳定性均待验证；旧调节只检查 WR 返回，不读回寄存器。W239 去掉了 GET 页 2/3/4/5 且未包含 W238 诊断计数，需要这些诊断时请回退 W238。W239 仍未证明 SensorLock。

上机由用户手动运行 `../../release/W239-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W239-R1-LAB-MOUSE-ONLY.exe`；保留 W238/W237/Previous/Recovery/原厂 1.10。刷后用 `OrcusH20Config-W239.exe`（1.21）确认协议 0x0234、mode 3；在 Advanced Sensor 页调节 CPI Downshift / Set-down 平滑 / 死区 / 高 DPI 滤波，APPLY 后由 SensorLock 页确认旧调节字与 mode 3。异常时停止实验，断电重连并可回退 W238/W237/原厂。

## 驱动 1.22 修复（2026-12-30）

用户实测 W239 应用后驱动 1.21 报“应用失败：应用后传感器配置或接管状态不符”。原因是 APPLY 后读回的 `SensorCfg` 只来自页 8，`LegacyFlags/LegacyHighDpi` 为 0，而 `MatchesR1` 对 W239 比较界面上的非零旧调节字。实际写入已由 `WriteR1` 通过页 7 w9 回读验证。驱动 1.22 在 APPLY 后追加读取页 7 w9 回填再校验，W239 固件/更新器不变，无需重刷。1.22 EXE：`h20-driver/OrcusH20Config-W239-1.22.exe`（发布目录 `OrcusH20Config-W239.exe`/`OrcusH20Config.exe`），SHA-256 `8fc255b500b9de4212bfbe87e1c4856a3fa380134c244d3878f3e505255725ad`。`test_driver.py --w239fix` 与 `test_r1.ps1` 10 组 UI 通过；1.21 保留为 `release/.../OrcusH20Config-Previous-764D4F6B.exe`。

## 驱动 1.23：开机后自动恢复上次 W239 设置（2026-12-30）

用户报告 W239 开机后 CPI Downshift、Set-down 平滑、死区、高 DPI 滤波恢复默认。确认原因是 W239 旧调节字只在 RAM `0x230240A0/0xA1`，boot 清零；R1 相位/U 参数同样易失，原厂非易失存储/保存 worker 仍未确认。

驱动 1.23 在 W239 APPLY 成功后保存 `phase/U/gain/run/legacyFlags/highDpi` 到 `%APPDATA%\OrcusH20Config\w239-preset.txt`；下次连接 W239 若设备值与保存值不同，则自动 `SensorStop → ReadSensorCfg 确认 mode 0 → WriteR1(5 字节) → SensorArm → ReadSensorCfg/页7 w9`，状态栏显示“已自动恢复上次 W239 设置”。应用默认旧调节（flags=0、highDpi=0）会删除保存文件。固件和更新器未改，无需重刷。

1.23 EXE：`h20-driver/OrcusH20Config-W239-1.23.exe`（`h20-driver/OrcusH20Config.exe`、`OrcusH20Config-W239.exe` 与发布目录同步 1.23），SHA-256 `c2dcf9b52be0a5d9925c16e05e77b7f01dec6342c0acf8afea2caf7cfcfbf447`；1.22 保留为 `release/.../OrcusH20Config-W239-1.22.exe` 与 `OrcusH20Config-Previous-8FC255B5.exe`。

**限制**：这是驱动侧恢复，需要驱动处于运行并连接鼠标；没有运行驱动直接开机时，固件仍用默认值。真正脱离驱动的断电保存需后续确认安全 NVM 区域与保存函数后再做新固件。
