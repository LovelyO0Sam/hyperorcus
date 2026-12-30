# ORCUS ZERO H20 W169 · 硬件触发样本投递（feed）+ W168 修复基线

仅供非商业研究，基于 W168（已由用户实机验证鼠标功能正常）。W169 仅修改 37B0:0042 有线鼠标
CPURAD；接收器不改（R38/原厂）。未刷机、未上电测量；W169 在 W168 基础上仅新增默认关闭的
硬件触发样本投递模式，不改变正常原厂路径。

## 相对 W168 的新增

- **feed 模式（SET op 0x7a magic 0x7f5a）**：与 `arm` bench 相同的 TIMER131 + DPPIC133 三路由 +
  SPIM130 硬件片选 P0.07 + IRQ421 分相切换，执行 `C0 41 / C0 40 / 16+FF×8` 9 字节读；每帧完成时
  校验 RXD/TXD AMOUNT 均为 9，然后调用原厂运动解码回调 `0xE07EEE1(rx+1, 8)` 把 8 字节样本送入
  原厂运动队列，由正常 USB 报告路径发出。仍需要至少 3 个可置位 DPPIC133 通道，未授权时状态码 3 拒绝。
- `stop`（magic 0x7f59）恢复原厂 SPIM130/TIMER131/CS/GPIO/busy，与 bench 共用安全清理。
- 保留 W168 的启动初始化（0xE0805EA 清零状态区+魔数 0x57313637）和全部魔数保护；
  保留 SPI 硬恢复（第 64 次失败机会完整复位 SPIM130）。
- 诊断工具 `Tools/w167_diag.py` 新增 `feed` 命令；`arm` 仍只记录样本不投递。

## 限制（仍未完成完整硬件 SensorLock）

1. 完整 SensorLock 需要传感器内部帧捕获相位控制（`07:40`/`07:42` 等逐帧写入语义）与逐帧曝光
   反馈；W169 只验证“硬件触发 SPI 读取 + 样本进入报告队列”，**未写传感器 07:40/07:42**，
   也未证明每报告恰好一帧或曝光锁相。
2. 需要 DPPIC133 至少 3 个通道授权；原厂 ORCUS 大概率未授权，先用 `grant` / `probe` 读取。
   本固件不写 PERIPHCONF。
3. 9 字节读中的 `C0 41/C0 40` 对 PAW NEXT I 的实机语义未确认，可能停帧；测试前确保可断电恢复。
4. 接收器硬件 SensorLock 尚未生成刷写包，见 `RECEIVER-HW-SENSORLOCK.md`。

## 使用

```powershell
python w167_diag.py snapshot
python w167_diag.py grant
python w167_diag.py probe --yes
python w167_diag.py feed --yes     # 仅当 probe >=3 通道；先确认鼠标可恢复
python w167_diag.py stop
```

## 回归

`test167.py` 通过：普通运动 768、硬恢复 16、bench 忽略 1、硬件页 8、bench 6、启动初始化 2、
随机未初始化 RAM 回退 2、feed 3（验证仅 mode=3 且 amounts=9 时调用解码回调，bench 不投递）。
