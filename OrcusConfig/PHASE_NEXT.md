# ORCUS ZERO β10 后续 · 未发布的相位验证与改进

范围：本地 OrcusConfig 源码 + 已匹配 β10 清单的三份 HEX。以下工具离线运行，不打开 HID、不修改设备、不生成可刷固件。β10 安装包及官方恢复文件仍保持原样。

## 1. 修正测量模型

- `phase_loop.py` 现在将每个 SPI 开始时刻、传感器帧完成时刻、报告交付截止时刻分开。读取时选择**已经处理完毕的最近真实帧**，提前读到旧帧不等同于错过 USB 报告；只有 SPI/RF/提交链无法赶上截止时才使用更早的一次读取。稳态模型允许 t=0 前的历史帧。
- 引用 XBAB 的 28 µs 处理、5 µs SPI、4 µs 提交、43 µs 无线作为固定**假设**。8K USB / 20kfps 下，有线提前 9 µs 与 110 µs 的平均帧年龄分别为 62.5 与 162.5 µs，P99 分别为 75 与 175 µs；这两种提前量都没有按模型错过读取交付时隙。真实 ORCUS 的每段耗时、运动到报告延迟仍未知。
- `phase_trace.py` 输出参考完整率、边沿覆盖率、边沿数直方图、按每窗边沿数分组的序位相位及多边沿谐波相位。单边沿集中度只有在所有参考区间均有效、每窗恰有一个边沿且至少两个窗口时才输出；有条件分组结果仍不能证明相位锁或帧来源。
- `phase_observe.py` 按独立确认的样本标识关联传感器/SPI、RF 和 USB，避免把最近事件当同一个包。缺失、重复、顺序错误单独计数，不掩盖在有效路径延迟里。

## 2. 可重复的有线防错候选（不是正式固件）

当前 `wired.py` 在 SOF 微调中只异或 16 位 SOF/SPI 计数，检查两者是否变化。若两个 SOF 配一个 SPI、一个 SOF 配两个 SPI，时间戳字段仅留下最后一次，仍可能误接受相位、改写 CC0。不能根据该合成输入推断实机发生频率。

`phase_guard.py` 是显式、纯内存的候选验证：以当前真实 β10 源复现三份发布 HEX 后，只在已有有线同步控制器中试验独立的 16 位模差，要求两个计数**各恰好增加 1**。跨回绕有效；拒绝多事件歧义，使用已有的无 SPI / 等待 SOF 处理及恢复路径。有效单次配对、正常缺失、禁用控制和无线行为保持原样。此检查仍不能证明两事件来自同一真实物理帧。

执行：
```powershell
D:\SuperLamzu\.venv\Scripts\python.exe -B phase_guard.py
```

本次结果：288 组独立指令级仿真，128 组与旧路径的状态及 MMIO 完全一致，160 组拒绝歧义计数（旧实现中 128 组错误接受）。原全部候选验证通过，包括 48 组有线相位、660 组接收器 STATE6、1080 组 SOF 回调和 7 组 IRQ。CPUAPP 与 CPURAD 接收器镜像均逐字节不变；现有已证实鼠标代码池仍剩 30 B，最大连续 14 B。**只验证功能，不推导微秒收益。** `phase_guard.py` 没有接入默认 stage/build、没有输出实验 HEX 或替换 β10 安装包。

## 3. 对应样本的共同时间基准

`phase_observe.py` 的 CSV 需要：
```csv
time_us,event,epoch,clock_id,sample_id,slot,target_slot
0,sof,trial,scope,,100,
100,spi_start,trial,scope,one,,101
108,spi_end,trial,scope,one,,
120,usb_submit,trial,scope,one,,
125,sof,trial,scope,,101,
132,usb_report,trial,scope,one,,
250,sof,trial,scope,,102,
```

命令：`python -B phase_observe.py phase_observe_example.csv --transport wired --common-clock`（附带 CSV 全为合成示意）。无线链增加 `rf_tx,rf_rx`。可选 `decode`、`frame`，只有独立核实的真实帧标记才能记作 frame。`usb_report` 指含对应样本的真实总线传输，不是仅观察 USB 回报间隔或控制器提交。

- 必须在外部用同一校准时间基准采集，或先经过独立时钟校准；`clock_id` 与 `--common-clock` 是声明，不自动校准。每轮重连/计数重用分开 epoch；SOF 的 14 位序号应先展开，不能直接把回绕的裸序号当递增 ID。
- 提交 `sample_id` 需要明确对应证据；若 RF 重传、两个样本并入一包、ABS 恢复或聚合 HID 无法一一对应，不能通过邻近时间猜测。工具会拒绝一个 ID 的重复阶段，报告排除原因和完整样本比例。
- `target_slot` 只有实际调度证据可确认时填写。实际 USB 所在微帧只在两相邻原始 SOF 都连续且周期吻合时推断。正负偏差表示相对已知目标；并不直接证明丢包，也不把 SOF 边界当成主机 IN token 的真实截止点。
- SHA、原始 CSV、测试设置、DPI、模式、回报率、静止/移动状态、采集时钟和时间精度应一并记录。比较完整率、漏时隙率及各段 P50/P99，不能只挑成功样本的最小值。

## 4. 两条相位环路必须独立建立

现有代码可作为观测候选：

| 阶段 | 本地代码证据 | 可观测量与限制 |
|---|---|---|
| USB 有线 | `wired.py` USB 入口 0x0E078374 | DSTS 帧号及 ISR 时间；不是总线 IN 时刻 |
| 运动 SPI | 0x0E06DCB8 DMA 启动、0x0E06D7D4 完成路径、0x0E07EEE0 解码 | 已处理运动的读取阶段，不是曝光；线程回调还有排队 |
| 鼠标无线 | `bin/source/ORCUS/mouse.py` SLOT 0x2300444C 与 `mouse_abs.py` FRAME 0x230043A8 | 本地 slot 相位；RF 包可能包含两次运动采样，ABS 可累计 |
| 接收器无线 | `receiver_abs.py` FRAME 0x23001F04、`schedule_checks.py` STATE 6 0x23002C12 | 原厂时隙调度；尚无 USB SOF 相位反馈数据路径 |
| 接收器 USB | 0x0E0B7CDE–0x0E0B7CE8 存 DSTS 14 位帧号；USB 分流 0x230019F2 | 可作 USB 参考及提交候选；SOF TIMER START 入口仍未证实，禁止强启 |

第一条：对端 RF→USB 相位。先证明 DONG 接收实际报告与目标 USB 微帧的标识关联，找到可靠同域时戳或经校验的时钟转换，然后观测 RF 相位与 USB 微帧偏差。若原厂 RF 时隙已经以接收器为主时钟，需实测鼠标是否随其相位变化；若没有，就必须另证可用的双端反馈语义。现有双样本和 ABS 数据占用都不是可随意复用的遥测位。只从一对 SOF/slot 计数相减不能建立无线闭环。

第二条：传感器曝光→SPI。先证明一个候选信号反映每一帧曝光/就绪，且不只是非零运动或 SPI 读清的状态；再确认有支持的曝光相位执行器和安全调制窗口。原厂 U/slow/fast 配方只证明能够设置名义帧率，不证明运动热路径可实时改写。任何闭环原型都应先验证写入保护带、相位限幅、失锁/停帧恢复与各档低功耗状态，保持默认关闭。两个方向都缺真机证据，不在未知寄存器、未用定时器或 RF 字段上猜测。

### 新发现：两端既有的 GRTC 原生读取路径

当前 β10 三镜像静态核对并在 Unicorn 中运行原生函数：

- 鼠标 CPURAD `0x0E07B010`，直接调用点 `0x0E07A34E / 0x0E07A3C0 / 0x0E07B162 / 0x0E084E06`。
- 接收器 CPURAD `0x0E0B9E54`，直接调用点 `0x0E0B91BE / 0x0E0B9230 / 0x0E0B9FA6 / 0x0E0C1A82`。
- 都从 `0x5F99C770` 使用 LDRD 读取两个 32 位字，拒绝 high 的 `0xC0000000` 标志，取低 20 位作为高计数值，与 [Nordic nRF54H GRTC HAL 的 SYSCOUNTER 读法](https://github.com/nordicsemi/nrfx/blob/5822caf07442042310103c391dd91cbcaaaa1beb/haly/nrfy_grtc.h#L150-L157) 及 [1 MHz indexed counter 读法](https://github.com/nordicsemi/nrfx/blob/5822caf07442042310103c391dd91cbcaaaa1beb/haly/nrfy_grtc.h#L362-L383) 一致。原生函数对忙/溢出标志会反复读取，不适合直接放入 8K 中断。进一步扫描接收器 CPUAPP/CPURAD 的 START 地址常量、相邻 MOVW/MOVT 构造及直接分支仍没有找到 `0x0E0B1B90` 的入口；这不等于排除运行时或 DPPI 启动。
- 新增 `phase_grtc_probe.py`：在两端各用 4 组有效值 / 3 组持续无效标志测试原生例程与单次、不等待的 Thumb 候选。有效值完全匹配，无效值保留输出并返回失败，均不写 GRTC；候选只读取一对字。原生忙标志在 80 指令仿真限额内不退出。32 字节候选超过现有鼠标最大连续代码池 14 B；接收器未证明可用分配。没有把它安装到 IRQ，也不分配 RAM 或启用 TIMER。
- 价值：可研究用**单台接收器已存在的 GRTC 计数源**分别观测 USB SOF 与 RF 包，到达相位不再必须依赖未找到 START 入口的 TIMER131。仍要证实运行态 GRTC 可用性、采样精度、中断延迟、数据身份和资源空间；鼠标与接收器各有独立 GRTC，不能直接相减两端裸计数。

离线命令：`D:\SuperLamzu\.venv\Scripts\python.exe -B phase_grtc_probe.py`。这不是实际时基同步或 SensorLock；没有设备 I/O，未生成或修改 HEX。



## 5. 最小真机研究门槛（本轮未执行）

1. 先采集当前已稳定运行的官方或已确认版本，禁用实验改写。确认鼠标实际传感器型号及板上可安全访问的已有 MOTION/同步候选测试点。准备对应原厂恢复文件及备用鼠标。
2. 同一基准记录候选 MOTION、SPI CS/SCLK 和独立光学帧标记（可用足够带宽的外部光电探测，需验证具体发光信号代表曝光）。静止/持续移动、固定轮询下改变已知受支持帧率、固定帧率下改变轮询；只有在静止也有真实帧时钟而且变化独立于 SPI 才确认逐帧来源。
3. 若要确认无线相位，使用同一基准的鼠标 SPI、已识别 RF 发收包以及接收器 USB 总线 SOF/IN。实际 USB 连接为 High Speed 时观察 125 µs 微帧；不使用操作系统 MouseTester 曲线代替曝光或无线空口时刻。若只能采集部分通道，报告明确写缺失而非猜测。
4. 使用同一物理运动及相同 DPI/帧率/回报率验证候选控制的前后 P50/P99/最大间隔、每窗帧数、完整率、错过目标微帧；额外验证静止起步、睡醒、断连、丢包、切档。没拿到这些证据前，不承诺和 XA25/Kunai 一样快，也不自动刷写。

参考：[XBAB SensorLock 开发者说明](https://xbabtech.com/blog/sensorlock/)，[XBAB 时序说明](https://xbabtech.com/blog/firmware/)，[Hyperdrako 原项目](https://gitlab.jaceee.dev/open/hyperdrako)，[Scyrox V6S 的独立研究归档](https://github.com/ChuJianXx/v6s-research)，[nRF54H20 设备树](https://github.com/zephyrproject-rtos/zephyr/blob/main/dts/vendor/nordic/nrf54h20.dtsi)。不同硬件的 37/80 µs 不是 ORCUS 的实测或保证；引用资料不授权照搬未知寄存器写入。


## 6. 后续纯软件研究：原厂 RF 执行器与最小 GPIO 观测
见 [PHASE_SOFTWARE.md](PHASE_SOFTWARE.md)。真实原厂及 β10 指令已证明 0xAA 伸长/恢复通道，同时复现了 sticky pending 导致重复校正及普通队列误删；未发现 SOF 到执行器的完整生产者。已在 Python 模拟 owner 下结合真实 Thumb 路径完成 3×4000 个合成时隙闭环对照，P99 相位误差 1.650–1.675 µs。此为模拟而非实际传感器/USB 延迟。另核对原动态 SPI 读点为 RAM getter，找到原厂 0x9D selector1 的 GPIO 只读诊断，具备以后不拆机、不刷写的 MOTION 候选初筛途径。新增 phase_stock_probe.py、phase_rf_closedloop.py、phase_gpio.py、phase_servo.py 与回归；27 个 test_phase 单测通过。默认固件与实机仍未改变。
