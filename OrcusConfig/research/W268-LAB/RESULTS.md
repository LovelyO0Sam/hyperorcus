# W268 离线验证记录

[使用与回退](README.md) · [镜像](W268.hex) · [汇总与 SHA-256](summary.json)

镜像 SHA-256 `541c61c408f18dbd9a59c7a55c1311c213e492f6a73fd56cce7c5042f7ac720e`；配置器 1.50 SHA-256 与 `h20-driver/OrcusH20Config-W268.exe`、`OrcusH20Config.exe` 及发布目录一致；更新器 `ORCUS-H20-W268-EDGE-LAB-MOUSE-ONLY.exe` SHA-256 `477352a1cdd9288ec16a961ceec46c20fa42d6a5541f19db0f532481b54943b0`。协议 `0x0250`。

## 结构修复的验证

- `test268.py` 全套通过：`test253.main` 120 组位移、192 项原厂配方逐字节一致、takeover/feedback/watchdog/realign/repeated_stop/real_pipeline/bench 全绿；W268 交付/排队/沉降 256/256（有线+无线）、2 拍解码停滞 64/64、备用槽保留、捕获等待 3 次。
- `test_events268`：6 场景 × 128 拍全部 128/128 读取、0 丢拍。
- `test_kick268`：15 组 kick/优先级/schema（0x0250）通过。
- `budget268`：各相位发布前指令数 × 3 全部低于标称 CPU 周期预算（门控单独模式新预算：仅位移+U 写相位）。
- `model268`：10 组合成帧时钟模型稳态空帧/多帧 0，固定 U 对照仍显示环有效。
- PowerShell `test_r1_w268.ps1`：UI 560-590 往返、应用与轮询守卫通过；`test_driver.py --w268` 通过。
- 历史镜像：W253-W267 镜像级逐字节一致（HEX 文本编码差异不计）；W261 存在 4 字节协议白名单常数漂移（0x7820014f→0x6820014d，0x024f 支持引入时的范围扩宽），先于本版存在。
- 镜像中 `07:40=0x41` 停启写不再存在：门控单独模式与自适应模式共用标记描述符（`recipe268.TX` 无条件重指向）。

## 复核

```text
W268-LAB:  python build268.py / test268.py / test_kick268.py / test_events268.py / budget268.py / model268.py
h20-driver: python build_driver.py --w268 / python test_driver.py --w268 / test_r1_w268.ps1
```

未实机验证：主机侧 8 kHz、帧锁定质量、有效标记比例。投票目标带内重定位（防潜在破坏性 0x07 标记读吃帧）需要实机标记数据后另行发版。
