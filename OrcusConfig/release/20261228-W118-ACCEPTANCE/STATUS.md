# W118 鼠标实机部署 2026-12-28 08:16 UTC+8

W112 基线经用户确认通过、无卡顿。W125 窗口记录 59625 包，X/Y 38729/26860，五键各一对，异常及未释放均为零。用户授权刷入 release。
交流供电在线，唯一 37B0:0042，状态页 0x0112。重建 HEX 和发布目录 33 项、回退目录 6 项校验通过。使用 release/20261228-W118-ACCEPTANCE 下 W118-HOTPATH-QUEUE-WIRED 的鼠标更新器，SHA256 1a93348149a7f7fdccd90d849e2e4bd24f0a62a678ba30611302de1d29c1b78a。
确认 W118 BUTTON AUX WIRED 与 37B0_0042 后仅点击一次 Update。观察 Bootloader Mode、Verify、PASS / Update Finished / 100%，已关闭升级器。
0042、0036 及各接口状态 OK。W125 状态页 0x0118 map OK，Read118 status 独立读回见 installed-20261228.csv。W126 只读工具确认配置档 1、8000 Hz、档位 1、3200 × 3200、sensor 4、sleep 1500、speed 3 与刷前相同。未写设置、未刷接收器、未变更安全权限。
W118 尚待真人移动与五键复验。没有测量物理延迟、无线稳定性、曝光或 SensorLock。

--- 刷入前历史记录 ---
# W125–126 交接 2026-12-28
基于 Qiye-Theideamaker / https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig ，仅非商业研究。

## 设备和版本
Windows 有线 37B0:0042 与接收器 0036 枚举正常。W125 --status 实机核对唯一 MI_00、MI_02 状态页 nonce、0x0112 和 W119 资源状态门限。后者不证明新硬件通道可用。W126-LAB/ReadOnly.cs 在修改设置面板前对 W123 的读取路径增加只允许 GET 的限制并实读 W112，配置档 1、8000 Hz、单档 3200 × 3200、sensor 4、sleep 1500、speed 3。均为配置读数。未发送设置 SET，未运行更新器、改接收器或权限。W110 未发现同名目录，依据 OVERNIGHT 的 W110 摘要。W119 检查可能混入其他设备，改用 W125 前台有线 Raw Input。实际按键、移动和主观卡顿仍需本人反馈。

## 上游核对
通过 git ls-remote 和锁定版本源码对照。只阅读，未导入其固件。
- [HyperDrako dev](https://gitlab.jaceee.dev/open/hyperdrako/-/tree/54d2896430812595195869ed84557678c38374e3) 与 W109 的 dev 相同。plan/75 记录重启校准失效、模式表覆盖周期、返回写入当槽混入旧事件和写入时间参照的修正。plan/78 的启动补报可能造成双报，故停顿后不补发旧位移。plan/77 为 8k 草案。
- [PureSync](https://github.com/shaiuxx/WLMouse-Beast-X-V2-PureSync/blob/14ae0b6806671271c35418093a5432686d6583fe/README.md) 把传感器、无线恢复、硬件 MotionSync 分开。其他设备说明中的重锁速度不作 ORCUS 验收标准。
- [OpenV3](https://github.com/Qiye-Theideamaker/ViperV3Pro-OpenConfig/blob/83d39592ba45c50eeee487c1078d1dcd03a5ed6c/OpenV3Pro/openv3_stage3.c) 使用专用边沿捕获。[V3 工具](https://github.com/qimosakuyu/ViperV3ProFirmwareTools/blob/a075e552975f452791a0de5c3b0c19247c747b81/framesync_v3p.c) 对恢复失败保留待恢复状态，未确认 Bank 0 前隔离 burst。[V4](https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig/blob/25a23e46e89bdbb69df43b937f9a7a954e717882/README.md) 的训练面向 Focus Pro 50K Gen-3。三者均未确立 ORCUS 调相接口。

## 新证据与决策
python -B scripts.py 比对三份锁定 HEX。每镜像 28 个非空入口组合 × 三个固定模拟读值。相同输入时原厂与 W112、W118 的有序 SPI 操作、页、地址和值完全相同，原厂调用点地址可因代码位置不同而变化，W112 和 W118 连调用点也相同。各读值分组内均为 14 种序列，07:42 不同的 99 对入口组合中，排除页选择后至少还有 4 个其他寄存器的写入序列有差异。没有一对能仅靠 07:42 区分。重复入口和模拟读值不是独立测量。详见 scripts.json。无法以整套预设的行为差异确定周期值单独作用，更不证明曝光起点或在线安全调整。
原有 6B 回调、MOTION、SPI 起点、主机到达均无逐曝光映射。W107 的空闲 CC 与 SDK 非安全列表无交集，未尝试启用 DPPI3。独立验证需 W120 同时基光学/USB 记录和曝光映射，无线还需同钟 RF 参照、确认接收周期及丢包。若模式切换、停帧或重启，旧相位与周期校准必须失效，恢复要有新曝光证据，不能用重放旧位移填补。未实现该硬件闭环，未加入推测性写入。
 
## 交付与回归
stage125.py 重新构建 W118 HEX、比对 SPI 和发布回归 JSON、校验并拷贝已验证的更新器和回退目录到 release/20261228-W118-ACCEPTANCE，不生成 ZIP。W118 为原版本，保留 W113 队列取消保护和私有记录初始化优化。124 单测、1475 生产者比较、2304 type3、512 普通与 48 取消恢复、320 SPI、96 生命周期和 36 交错为离线结果。未测物理延迟。W115/116 未合并。
W126 原厂面板修复 DPI 草稿和读回额外变化检测，134 mock 检查通过，复跑 W123 原厂处理器差分 576 次。未实机验证设置写入与持久化。
下一步先 W125 手动检查 W112，正常且供电、正确目标和回退可用才进行鼠标更新。升级后重新读版本、对照配置、重复同一手工检查。不要把启动成功记为运动或同步通过。

