# W277 离线验证记录

[使用与回退](README.md)

协议 `0x0258`，配置器 1.58。**未实机验证。**

- 真构建：`build277.py` SHA256 `707cefd3362f5fba6dc03e6f62bc2d0302091da501f263d02e59827f9cfbb161`，pools 总剩余 94B（W276: 10B），最大连续块 64B @0xe0867a8（其余碎片 12/6/4/2/2/2/2）。回收账见 README；分支窄编码包装器逐块校验绝对分支/调用目标，校验中发现并修复 producer `bhs.w #merge` Keystone 误编码（W273–W276 深度≥2 合并跳野地址 0xE10DC72）。
- Unicorn 实执行构建镜像（`test_events277.py`）：getXY 六场景与 W276 全等（4 槽同 token 合并 100/10、HW+140=3；token 变化停合并；未接管单弹；环绕合并；饱和 32767/−32768；单槽不合并）、producer 深度≥2 合并（spare 10,20 + 样本 1,2 → 11,22，HW+136 计数 +1；抬鼠样本不合并）、delivery page4 槽 8/9 = 136|138<<16 与 140、schema movw 0x0258、pools 断言 ≥64B 连续。
- 语义 diff（同文件）：W276 vs W277 归一化反汇编（分支目标映射到块/指令索引、字面量解析、对齐 nop 忽略）83 块一致，仅 8 块不同且均为预期：motion_completion/motion_hard/getXY/hw_start/hw_stop_c（手工瘦身）、hw167_b2（调度合并）、enqueue276（编码修复）、hw167_okcommon（schema 字）。分支窄编码块（hw_arm_a 等）归一化后一致。
- 历史镜像：W253/W269/W274/W276 重建与入库 hex 逐字节一致（git 无 diff；W276 SHA256 `5ef07de7…a7` 不变）。
- 既有测试：test_events276（模型+Unicorn）、test_events274、test_models275 通过。

```powershell
Push-Location ../../research/W277-LAB; python build277.py; python test_events277.py; Pop-Location
Push-Location ../../h20-driver; python build_driver.py --w277; python test_driver.py --w277
powershell -NoProfile -File test_r1_w277.ps1; Pop-Location
```
