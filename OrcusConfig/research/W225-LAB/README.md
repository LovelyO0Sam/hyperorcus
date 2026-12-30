# ORCUS H20 W225（鼠标）/ Crystal R43（接收器）

实验固件，**未实机验证（physical_tested=false）**。基线为 W223/R43（320 MHz 启动时钟、W221 无线参考闭环、W222 配置页 8；W223 细节见 `../W223-LAB/README.md`）。W225 仅改鼠标固件，接收器继续使用 R43。

当前最新对照候选为 **W230**（协议 `0x022A`）：在 W229 的 `07:40` A/B 和无线页 8 修复上，把 B 槽改成完全不写 `07:40` 的 C 组，用于判断纯固件触发到底来自 bit0 上升沿还是写动作本身；详见 [W230.md](W230.md)。W229（协议 `0x0229`）保留为 A/B 对照和无线配置修复版本；W225/W226/W227/W228 的镜像与文档保留用于对照。

本目录同时提供一份本地社区实验构建的 W225/R43 固件更新器，位于
[`release/W225-R43-1.10-CUSTOM-UPDATER`](../../release/W225-R43-1.10-CUSTOM-UPDATER/README.md)。
它使用官方 1.10 更新器的打包 API 重建载荷并替换更新器副本的 `HSTXVI01` 资源，设为
`IsFactoryProduceMode=0`（Lab 模式，需要显式点击更新）。鼠标包为 W225 CPURAD；接收器包为
CPUAPP-1.10 + 当前 R43 CPURAD。该构建用于本地实验，副本未做数字签名，尚未连接硬件验证，
请按实验固件流程评估兼容性。生成入口为 `Build-W225-R43-Updater.ps1`，不会运行生成的更新器。

## 目标：xbabtech smoothing 文章所述 set-down 平滑

参考 https://xbabtech.com/blog/smoothing/ ：PAW3950/PAW3955 在放下（set-down）后约 450 ms 内默认使用高帧数平滑，文章称可通过未公开的 "smoothing-disable" 与 "set-down 缩短" 寄存器降到 2 帧 / 约 12 ms；**这些寄存器的 page/offset/value 作者只在 Discord DM 提供，文章未公开任何寄存器值**。PAW3955 由 Discord 成员 panDAHLING 数据确认同样存在 0.45 s set-down 平滑。

因此 W225 不猜测 xbabtech 的未公开寄存器，只实现 ORCUS 仓内已有证据支持的一项：

- `0C:4D` 与 `18:54`：ORCUS 原厂 15 组配方轨迹中两者始终同值（0x02/0x10/0x13/0x27/0x90，启动值 0x90；见 `REGISTER_LATENCY_RESEARCH.md`、`release/beta10/Orcus-registers.csv`）；SDK 中 High Performance / Low Power / Office 用 0x02，Corded 用 0x90；hyperdrako 分析称 `0C:4D` 是 set-down 相关寄存器、0x02 是原厂 reduced 值。
- 模式 1（"修复"）在 arm 时写 `0C:4D=0x02`、`18:54=0x02`，每次写入后通过原生读 stub 逐项读回校验；任一步失败则走原厂 `0xe07f348` 回放恢复并返回 0xA3（`HW+3=0x14`）。
- **不写 `0D:4F`（Ripple_Control）**：该寄存器仍由原厂 page 1 op 0x0A 控制，驱动里是单独的 "Ripple Control" 项。

## 相对 W223 的改动

1. 私有配置页 8（GET/SET 魔数 0x7f58，schema 0x0225 不变）flags 新增 **bits5-6 = set-down 平滑模式**（0 原厂、1 reduced；2/3 在 SET 时拒绝）。`cfg_set8` 校验改为 `flags < 0x40`（`lsrs r2,r0,#5; cmp r2,#1; bhi cfg8_bad`）。
2. `cfg_sensor_apply` 在 ForceFPS / Downshift 之后执行 `cfg_smooth` 循环：查表 `cfg_smooth_table = [0x0c,0x4d,0x18,0x54]`，写 `7f` bank → 写 `0x02` → 调 `0xe06db50`（`RD|1`）读回 1 字节到栈上并校验等于 2 → 结束后恢复 bank 7 与 ForceFPS 的 `07:42`。
3. 为在碎片化代码池中放下新增逻辑：
   - `cfg_get8` 删除 w3（降档目标 CPI）与 w4（时序 U/S/F），只返回 w0（flags | fpsId<<8 | mode<<16 | status<<24）、w1（fpsHz）、w2（40000），共 60 字节。**w3/w4 在 W225 中不写，回复缓冲可能残留上一页 GET 的内容，驱动不得依赖。**
   - `cfg_sensor_apply` 重排：Thumb `cbz/cbnz` 只能向前跳 126 字节，原来的 `cbz r0,cfg_ok` / `cbz r0,cfg_fail` 被 Keystone 静默截断成错误目标（`cfg_ok` 被编码到函数中部，flags==0 时会执行到无效指令）。现改为：开头 `cbnz r0,cfg_work; movs r0,#1; b cfg_out`；早期写失败经 `cfg_fail_early: b cfg_fail` 中转；`cfg_smooth` 因 `cfg_set8` 已限制 bits5-6 ∈ {0,1}，用 `lsrs r0,#5; cbz r0,cfg_restore` 即可。
4. `firmware.py` 构建输出改为 `W225.hex`（原从 W223-LAB 复制后仍写 `W223.hex`，会覆盖参考镜像）；`test_clock`、`test210`、`test_copy8`、`test_early_publish`、`replay215`、`audit214` 同步改为对比 `W225.hex`，`W223.hex` 保留为 W223 参考（SHA `f8df5f...`）。

## 产物与验证

- `W225.hex` SHA-256 `3c1c1cbe729f370144f89eab90b32cd73d04eb5fdf317f9a89fe50948160ee85`（未自动刷写；接收器仍用 `rx/R43.hex`）。
- 新增 `test_smooth.py`（`test_smooth.json`）：
  - `page8`：默认 w0=0、w1=8000、w2=40000；SET `[0x02|0x04|0x20, 7]` 后 `HW+0x7d=0x26`、`HW+0x7e=7`，回读 `w0=0x26|7<<8`、`w1=15000`；拒绝 `[0x40,0]/[0x60,0]/[0x80,0]/[0x0c,0]/[0,13]`；SET `[0x04,0]` 清平滑位。
  - `stock_apply`：模式 0 时 arm 不写 `4d/54`。
  - `smooth_apply`：模式 1 时 arm 后 `0C:4D=2`、`18:54=2`，写入序列 `(7f,0c),(4d,2),(7f,18),(54,2),(7f,7)`，读回记录含 `(0x0c,0x4d,2)` 与 `(0x18,0x54,2)`，结束 bank=7。
  - `combined_apply`：ForceFPS(15000)+Downshift 修复+Smoothing 同时生效，写 `00:4E/4F/51/52`、`06:53/62`、`07:42`、`07:40`。
  - `smooth_fail`：读回值不符或 `4d` 写失败 → 0xA3、`HW=0`、`HW+3=0x14`、bank=0、原厂回放 1 次。
- 全套 23 项回归（`regression.py`，含 rx 3 项）通过。

## 未验证 / 风险

- 未实机；`0C:4D`/`18:54=0x02` 对 PAW3955 实际 set-down 平滑的效果未测量，只是采用 ORCUS 原厂已有 reduced 值。
- 非 xbabtech 文章中的完整 smoothing 修复（其未公开寄存器值不在仓内证据中）。
- 官方 1.10 更新器不包含 W225；可使用本地构建的 W225/R43 更新器，或按既有开发流程手动刷入 `W225.hex`。厂商未提供 W225 专用签名升级器或 ZIP 包；该实验构建不改变这一来源边界。
- `physical_tested=false`、`exposure_lock_verified=false`、`wireless_phase_loop_verified=false` 继续保留；不自动刷写、不打 ZIP、保留 `Recovery/` 与 `Previous/`。

## 附：单文件驱动

`OrcusConfig/h20-driver/OrcusDriver.cs` 是独立 WinForms 单文件配置器；发布物 `release/H20-DRIVER-ENDGAME-UI/OrcusH20Config.exe` 只有单个 EXE。驱动本次同步修复了读取原厂布尔开关时未带 `|0x80` 导致 Tracking 等开关每次刷新被清零/回读永远关闭的问题，并新增 Set-down 平滑选项（W225 能力探测）。详见 [h20-driver/README.md](../../h20-driver/README.md)。
