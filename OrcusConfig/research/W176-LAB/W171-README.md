# ORCUS ZERO H20 W171 · 动态 PERIPHCONF 读取页（修正 ORCUS 表地址）

基于 W170。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。默认关闭，正常原厂路径不变。
本版只修复只读 `grant` 页：ORCUS 实际 PERIPHCONF 表地址是 UICR 给出的 **0x0E1FF800 / max 0x100**，
不是 HyperDrako 的 0x0E1FE000/0x200。W168 旧 grant 页硬编码 0x0E1FE000，因此其 FNV `0x1A387EB9`
和槽位读取并非 ORCUS 实际表内容，需要本版重新读取。

## 本版改动

- `grant` 页（GET magic 0x7f51）改为从 UICR 0x0FFF806C 动态读取表基址：
  读取 `0x0FFF8068/6C/70`、`0x2F88F980/984`、对实际表前 174 项计算 FNV-1a、读取表+0x570（条目 174..177）。
- 为腾出代码空间移除 `snapshot` 页（page0）；`probe`（page2）、`stats`（page3）、`arm`/`feed`/`stop` 保留。
- 保留 W170 的 Nuitfanee 同步配置握手、CC3=16D+36、feed 样本投递、W168 启动初始化与 SPI 硬恢复。

## 当前设备已确认（来自用户 W168 只读输出）

- IronSide `0x1602000E`（22.2.0+14，与 HyperDrako 已验证条目 174 的版本相同）
- UICR PERIPHCONF：`enable=0xFFFFFFFF address=0x0E1FF800 max=0x100`
- 探测：DPPIC133 CHEN 置位前后均为 0x00 → 当前没有任何 DPPIC133 通道授权。

## 下一步

刷入 W171 后运行：

```text
python w167_diag.py grant
python w167_diag.py probe --yes
```

把新的 `grant` 输出（实际表 FNV、槽位 174..177）发回；确认槽位 174..179 全为 0xFFFFFFFF 后，
下一版将实现带精确 FNV 门禁的三阶段 PERIPHCONF 写入（174 CH0 → 上电 → 175 CH1 → 上电 → 176 CH2），
每阶段单独验证并支持失败回滚，不自动重置设备。

## 回归

`test167.py` 通过：普通运动 768、硬恢复 16、bench 忽略 1、硬件页 5（动态 grant 页 FNV/槽位、page0 移除、probe）、
bench 6、启动初始化 2、随机 RAM 回退 2、feed 3。
