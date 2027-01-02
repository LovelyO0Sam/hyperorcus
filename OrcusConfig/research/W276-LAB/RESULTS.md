# W276 离线验证记录

[使用与回退](README.md)

协议 `0x0257`，配置器 1.57。**未实机验证。**

- 模型 `test_events276.py`（W275 停滞剖面+token 翻转，固件精确语义：接管门控/同 token 连续/ssat）：status 间隙227/突发899/年龄p99=5/max=17；drain276 227/0/5/17，合并额外槽 899，位移 80000/80000 守恒，跨 token 合并 0；未接管与 status 全等；无停滞时合并 0 次；饱和界 int16。
- Unicorn 实执行构建镜像：getXY 六场景（4 槽同 token 合并 100/10、计数清零、HW+140=3；token 变化停合并余 2 槽、下一 get 合并 token5 对；未接管单弹；环绕合并；饱和 32767/−32768；单槽不合并）、delivery page4 槽 8/9 = 136|138<<16 与 140、schema movw 0x0257。
- 真构建：`build276.py` SHA256 `5ef07de719161d13e591df505188cee06ef8c936112cb1c0d18ce896ceee91a7`，pools 总剩余 10B（碎片 2/4/2/2）。块体积：getXY 76→172（drain +96）、dequeue276 50、enqueue276 52、merge276 52、pend418 14、deadline276 260、edge276 376、delivery264 46。
- 历史镜像：W253/W269/W274 重建与入库 hex 逐字节一致（cmp）。
- 既有测试：test_events274、test_models275 通过。

```powershell
Push-Location ../../research/W276-LAB; python build276.py; python test_events276.py; Pop-Location
Push-Location ../../h20-driver; python build_driver.py --w276; python test_driver.py --w276
powershell -NoProfile -File test_r1_w276.ps1; Pop-Location
```
