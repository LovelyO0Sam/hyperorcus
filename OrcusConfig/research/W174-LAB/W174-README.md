# ORCUS ZERO H20 W174 · 授权未生效的只读诊断（启动报告 / SPU133 扫描 / DPPIC 对照探测）

基于 W173。仅修改 37B0:0042 有线鼠标 CPURAD；接收器不改。schema 保持 `0x0166`。
本版**只读**：不写 PERIPHCONF、不提供 grant 命令；仅 `probe` / `ctrl` 会临时写 DPPIC
`CHENSET` 后立即 `CHENCLR`（自恢复）。

## 背景

W172/W173 实机已确认：PERIPHCONF 条目 174/175/176 已持久化为
`0x5F9A0680/0x00030100`、`0x5F9A0684/0x00030100`、`0x5F9A0688/0x00030100`，
但断电重启后 `probe` 的 DPPIC133 CHEN 仍为 `0x00`、无可置位通道，鼠标正常枚举。
需要区分三种情况：

1. IronSide 实际拒绝了条目，但 ORCUS 可能配置了回退镜像所以鼠标仍枚举；
2. 条目被接受但 DPPIC133 通道仍未授予；
3. 探测访问本身有问题（地址/别名/寄存器）。

## 本版新增页面（全部 GET magic `0x7f50+page`）

- `read`（page1）：同 W173，UICR / IronSide 启动报告摘要 / FNV / 条目 174..176 六字。
- `probe`（page2）：同 W173，DPPIC133 CHENSET 0xFF / CHENCLR 0xFF 自恢复探测。
- `boot`（page3）：读取启动报告 `0x2F88F980` 的 12 个字：
  `+0x00 magic, +0x04 version, +0x08 extra, +0x14 recovery, +0x24 urot,
   +0x28 UICR error type, +0x2C..+0x40 description`。
  若 `+0x28 = 4` 且描述含条目号 174/175/176，说明 IronSide 拒绝了 PERIPHCONF 条目。
- `spu`（page4）：扫描原厂前 174 项中寄存器落在 `0x5F9A0000..0x5F9A05FF` 的条目，
  返回数量与前 5 对（寄存器/值），用于确认 ORCUS 的 SPU133 布局与 HyperDrako 是否一致
  （预期 `0x5F9A0508/510/514 = 0x00030130`）。
- `ctrl`（page5）：对照探测 DPPIC130/132/133/134 的 bit0：
  分别返回“探测前 / CHENSET bit0 后 / CHENCLR bit0 后”的 CHEN；
  若 bit0 原本已置位则完全不触碰，避免干扰原厂通道。
  预期：DPPIC130/132/134 的 bit0 可置位，DPPIC133 为 0；若全部为 0，则说明探测访问方式有问题。

## 操作步骤

1. 刷入 `Mouse/ORCUS-H20-W174-MOUSE-ONLY.exe`（仅鼠标）。
2. 依次运行并把全部输出发回：
   ```text
   python Tools/w167_diag.py read
   python Tools/w167_diag.py probe --yes
   python Tools/w167_diag.py boot
   python Tools/w167_diag.py spu
   python Tools/w167_diag.py ctrl --yes
   ```
3. 不要执行任何写入或刷写其它固件。

## 离线回归

`test174.py` 通过：普通运动 768、硬恢复 8、diag 6（read/probe/boot 正常与拒绝示例/
spu 扫描/ctrl 四控制器含预置位保护/DPPIC133 已授权场景）、启动初始化 2；
192 项原厂配置事务与 stock 一致。
`W174.hex` SHA-256：`4f1d474da53bab3fbf7b38e2fc48c776c78e4aa98b2f14145e10e880b37ccceb`；
`ORCUS-H20-W174-MOUSE-ONLY.exe` SHA-256：`08e0cbe0d86703660fac318f6f45f4a86312815a70c1a248cbc63611d0876fbf`。
