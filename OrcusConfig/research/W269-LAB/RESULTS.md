# W269 离线验证记录

[使用与回退](README.md) · [镜像](W269.hex) · [汇总与 SHA-256](summary.json)

镜像 SHA-256 `097b15dcd90e121fac4fac09ae749faf4a4491fd3e6cb9365b1b23f266d73283`；配置器 1.51 SHA-256 `09fde67af427c86134cbbc21c82423725c8b6b16815a9f86bd828f12cb1b1e85`（与 `h20-driver/OrcusH20Config.exe` 及发布目录一致）；更新器 `ORCUS-H20-W269-EDGE-LAB-MOUSE-ONLY.exe` SHA-256 `2a8f4a1cac3e179752eaccbc27af071da77f385d4d1e18057a5aa53b1ef56449`。协议 `0x0251`。

## 结构修复的验证

- `test269.py` 全套通过：`test253.main` 全绿（120 组位移、192 项原厂配方逐字节一致、takeover/feedback/watchdog/realign/repeated_stop/real_pipeline/bench/lift/factory_equal）；交付/排队/沉降 256/256（有线+无线）、2 拍解码停滞 64/64、备用槽保留、捕获等待 3 次。
- `test_events269`：6 场景 × 2 链路 × 128 拍，**全部 128/128 读取、0 丢拍**——含 `wrap`（每拍 CC2 跨越，W268 时代丢拍）、`timeout`（捕获永不到达，仅计诊断 skips=256）、`sporadic`（12 次跨拍，0 丢拍）。投票控制器在所有场景继续运行（votes=126 或 115）。
- `test_kick269`：15 组 kick/优先级/schema（0x0251）通过。
- `budget269`：各相位发布前指令数 × 3 全部低于标称 CPU 周期预算。
- `model269`：10 组合成帧时钟模型稳态空帧/多帧 0。
- `test_wireless269`：524 拍 Crystal E1 回放，522 早边、130 送达、129 接受。
- 驱动：`test_driver.py --w269` 通过；PowerShell `test_r1_w269.ps1` 通过（UI 560-590 往返、应用与轮询守卫）。
- `verify269.py`：镜像/EXE/更新器哈希互检、manifest 包含且仅 mouse、W253-W268 历史镜像重建逐字节一致（W261 有先于本版的 4 字节白名单常数漂移）、`deadline269` 前 96 字节无裸返回、abort263 为 bx lr 桩。
- 守卫字节级检查：`cmp r3,#3; bhi ok` 后跟随 8 次捕获轮询（`movs r0,#8; mov r12,r0` = `08208446`），中止/滑移代码（elastic266）不再存在于镜像。

## 仿真盲区说明

Unicorn 套件此前手动清 EVENTS_COMPARE[2] 并手动锁存 CC5，掩盖了真机上守卫每拍中止的路径——这正是 W266/W267/W268 三版离线全绿而实机 4 kHz 的原因。W269 的守卫改动使该路径在语义上不存在（而非在仿真里不触发），`test_events269` 的 wrap/timeout/sporadic 场景现在直接验证「跨拍与超时下仍 128/128 送达」。

## 复核

```powershell
Push-Location ../../research/W269-LAB
python build269.py
python test269.py
python test_wireless269.py
python verify269.py
Pop-Location
Push-Location ../../h20-driver
python build_driver.py --w269
python test_driver.py --w269
powershell -NoProfile -File test_r1_w269.ps1
Pop-Location
```

未实机验证：主机侧 8 kHz、帧锁定质量、有效标记比例。若刷入后仍异常，采样面板每行（读取/跨拍/跳过/中心 U/参考来源）现在都有明确语义，可直接发回定位。
