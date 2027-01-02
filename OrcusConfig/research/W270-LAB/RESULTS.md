# W270 离线验证记录

[使用与回退](README.md)

协议 `0x0252`，配置器 1.52。**未实机验证，未在本机完成镜像构建**：仓库 source-only，原厂 `DEEPSEEK-STOCK-LAB/v1.10/inputs/mouse_cpurad.hex` 缺失，`build269.py`/`build270.py` 在本机均报 FileNotFoundError，完整镜像构建与 Unicorn 全套（test269/events/kick/budget/model/wireless、历史镜像逐字节对照）跑不了，需在有原厂 hex 的机器上复核。

## 根因证据（W269 代码静态对照）

- `recipe269.py` 守卫 `check269`：捕获戳 +48 越过比较值时走 `count269` 只增 HW+82，随后返回；`hw167.py` `hw_advance` 无条件把标称比较值写入 publisher。过期比较在 TIMER 上下一周期才触发 → 相位链两拍一读、精确 4 kHz、抖动极小。
- `recipe269.py` `wrapped`：只调 `rescue266` 改写 CC0，辅助相位（r3=1..3）比较原样发布；跨拍后已过期的辅助比较同样滑一整周期，且 wrap 随即每拍落在辅助相位内自我维持。
- `recipe264.py`：TARGET=1628、投票偏移钳制 ±5×36，TARGET 上限 1808；晚 dummy END（约 1865）到下一 CC0 发布截止（约 2030）仅约 165 tick，标记地址→dummy 窗口 252 tick 减传输。`budget269.py` 的离线预算只数指令数×3 周期、假设 57 tick 传输 + 16 tick 服务，不含 ISR 入口延迟、PRIMASK 段、跨时钟域捕获轮询的真实延迟——离线全绿的盲区。
- 未改项及理由：深度 2 队列（`recipe267.producer` 满丢弃）与原厂 msgq 合并可解释尾部间隙后突发，但加深需新槽位与 consumer 改写、池空间未知，且不产生结构性精确 4 kHz；看门狗 `stall208` 16 tick≈2 ms 与最大间隙 2.08 ms 吻合，但它只在 END 停顿时介入，缩短阈值有误重启风险；07:42 写已隔拍限频；0x07 标记读是否吃帧未实机确认，不动。

## 本机已跑的验证

- `test_events270.py`（纯逻辑相位链模型，无 hex/Unicorn）：复现 W269 过期发布锁（TARGET=1628、慢性 ISR 延迟 210 tick/END 时 128 拍仅 43 读；late address 单次 spike 丢拍），W270 在 TARGET∈{1448,1628,1736}、慢性延迟 ≤150 tick/END 时 128/128 读且拍序连续，spike 场景不丢拍；极端延迟 240/320 tick 时 W270 仍优于 W269（64 vs 26）但链长超周期、不能全保。模型同时表明：慢性延迟 ≤150 tick 时 W269 也不锁——若实机截图确为 W269，则单 END 延迟需达约 180 tick 以上，或另有队列/主机侧机制，采样面板跳过计数可区分。
- Keystone 独立汇编新守卫片段：`deadline270` 220 字节、`rescue270` 24 字节，均汇编通过；`edge264` clamp=3 与 clamp=5 同尺寸（立即数差异）。
- `python -m py_compile` 全部改动 Python 文件通过；`git diff` 自查只含 W270 相关文件。

## 待构建机复核（池空间风险）

`deadline270` 比 `deadline269`（180 字节）大 40 字节，代码池碎片化且本机无 hex 无法验证 alloc 是否成功；守卫在 `_bench` 中分配较早（slew/stall/deferred 之后、advance/isr/arm 之前），但仍须构建确认。若 alloc 失败，取舍顺序：先拆分 late/wrapped 尾块为独立小块，其次去掉 wrapped 的哨兵检查（6 字节，代价是哨兵+跨拍时改写到 1680 的标记噪声），最后才考虑缩减救援逻辑。历史镜像 W253–W269 应逐字节不变（`recipe264.install` 默认 clamp=5，旧版接线只增 tuple 成员）。

## 复核（有原厂 hex 的机器）

```powershell
Push-Location ../../research/W270-LAB
python build270.py
python test_events270.py
Pop-Location
Push-Location ../../h20-driver
python build_driver.py --w270
python test_driver.py --w270
powershell -NoProfile -File test_r1_w270.ps1
Pop-Location
```

未实机验证：主机侧 8 kHz、jitter/delta 尾部、帧锁定质量、有效标记比例、TARGET 钳制收窄对投票跟踪的影响。
