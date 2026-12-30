# W121：外部光学 + USB 同时基离线分析工具

**只有数据解析器，不是固件、驱动、采集器或 SensorLock 实现。** 需后续实际外部仪器记录；不读取 HID、不自动运行任何设备命令，不访问网络。

此前 scope104.py / W63-V3-DPLL-LAB/optical_audit.py / W87-R37-DOT-REVIEWED/optical.py 能分析假定共钟的 SPI/MOTION/光学序列，但没有强制测量 provenance/校准门槛、实际 USB 微帧计数比、连续相位漂移和带独立参考的重锁时间。W121 仅补全这部分，不替代已有电气 SPI 分析。

## 用法

在本研究文件夹运行 Python 3：

    python -B analyze.py example_metadata.json example_edges.csv

或者：

    python -B analyze.py capture-metadata.json actual-edges.csv -o new-report.json

指定的输出文件必须不存在，以防覆盖现有报告。校准条件不足仍会输出仅限原始观测的报告及阻断原因；无效文件结构返回退出码 2 和失败报告。语法/文件检查通过仅表示数据可处理，退出码 0 并不表示实验通过。

回归：python -B -m unittest -v test_analysis 。38 项纯合成测试（含 W120 10,080 个已评分微帧、少/多脉冲但平均比仍为 1、16k/20k、变帧率、实际非理想 SOF、周期相位回绕、长漂移、捕获间断、不确定边界、独立参考重锁、错误校准与单位）通过。没有实际 ORCUS 测量数据。

## 输入格式

复制 capture-template.json 为新文件；模板刻意未知/阻断，不可把示例中合成校准值当实测。

CSV 必须恰有表头 segment_id,timestamp,event：

    experiment-1,1000,usb_sof
    experiment-1,21250,optical_pulse
    experiment-1,91000,usb_in
    experiment-1,92000,usb_data
    experiment-1,126000,usb_sof

此示例仅描述格式，绝非实机；example_metadata.json、example_edges.csv 和 example_report.json 是明确合成的可运行案例。

- time_unit 必须 ns / us / ms；时间统一转为整数 ns（例如 1.250 us 可接受，1.2505 us 不接受）。同一 segment 内时间必须按仪器实际采集顺序单调、已经由仪器正确解除计数回绕；不根据倒序数据猜测回绕次数。不同 event 同一时间允许，同 event 同时间重复时无法判断，直接拒绝输入。**每个真实连续采集窗口单独命名**，segment_id 的顺序必须与元数据一致。不会跨两次仪器采集或内部丢包拼接。250,000 事件上限，超出需按实际连续窗口分文件，不能假装仍是一次连续捕获。
- optical_pulse：一个经过校准选点的光学发射脉冲标记。不能把曝光末端、MOTION、SPI CS 或 USB 事件改名填入。必须对同个光脉冲固定只取一个边沿、重心或已校准光学标记。
- usb_sof：外置高速 USB 2.0 总线分析器实际解码的硬件 SOF/微帧时间，连续相邻应约 125 μs。不是由 8k 标称频率人工生成、Windows Raw Input、W119 GET 时间或 USB 完成调用时间。
- usb_in、usb_data（可选）：同一硬件时钟上正确鼠标/接收器 HID 端点事件。只有 USB_target 内明确给出端点和独立捕获过滤证据才列出每微帧计数，**不会假定每个 DATA 与上一光脉冲对应**。
- motion_start / pause_end（可选）：独立的实际运动参考/暂停结束标记，必须同一时钟并具有校准不确定度才计算观测到的恢复。非用户目测时刻、宿主事件或固件内部推断。

### 元数据必须如实填写

- capture_kind：synthetic / reference_board / orcus_external，device 和 capture_source 为真实来源描述。此工具不能认证自己填写的值，诚实标注来源。synthetic/reference_board 永远不能产生 ORCUS 曝光候选。
- clock：same_domain=true 需要独立共同硬件时基验证（两个 clock_id 相同、给出 common_clock_evidence、usb_sof_source=hardware_usb_sof）。仅同步开始时刻或 PC 系统时钟不同步，保持 false。
- calibration：参考脉冲、方式及日期，经遮光对照、原始波形、无削顶、门限时差/光强漂移以及共时基误差校准。optical_event_definition 取 leading_edge / trailing_edge / pulse_centroid / calibrated_optical_marker，并记录 edge_extraction_evidence。所有 ns/Hz 字段按字段名单位，不随 CSV time_unit 变化。optical_offset_ns 是已校准的有符号光学链路延迟，应用公式 true_relative_optical_time = raw_optical_time - offset；负偏移允许，但不能凭目标相位拟合偏移。relative_uncertainty_ns 是包含采样分辨率、门限时间漂移、offset 和共时基误差的保守相对不确定度，不得填理想仪器标称值代替实测。
- W120 的工程门槛在 W121 中保守固定：实际光学采样至少 20 MSa/s（间隔 ≤50 ns）；最短实际脉冲至少 10 个采样点；有效链路带宽 ≥5 MHz；信噪比 ≥10、无削顶；相对不确定度 ≤500 ns 且不低于合计量化分辨率的一半。慢探头可以做周期初筛，但本工具不会跨时钟作微秒级相位推断。
- segments：start/end 是**真实采集起止**（与 CSV 时间单位相同），continuous 表示两通道在这整个段记录持续且无已知丢采样，role 取 active / reference / idle / pause_mixed / unknown。只有明确连续、活动的 active 和 reference 纳入活动总体；静止/低功耗/混合暂停分开。已知死区或无连续保证的段只能报告事件数，不能当完整连续区间。
- exposure_mapping：默认 unverified；只有独立授权资料/校准证明同一设备、指定光标记与每次曝光一一对应时，才可填 independently_verified、one_pulse_per_exposure=true、相同 device 和 marker_definition、optical_role=exposure_start/exposure_end/exposure_centroid，以及可复核 evidence。**没有映射时光相位仍可统计，但曝光候选始终为 false。** 已有 MOTION/光学假设不可填成 verified。
- 重锁使用预先确定的 reference_phase.fraction_of_microframe（0≤值<1，source 为独立基线），或先于重锁段拍摄的 reference_segment_id（role=reference，至少 200 个合格稳定单脉冲微帧），不能从未来/同一待验证段回填最合适相位。外部 marker 需 external_marker_evidence、相同 external_marker_clock_id、实际 external_marker_uncertainty_ns≤500；否则 not_evaluable。

## 读懂报告

- phase_metrics_allowed=false：存在共时基、校准、分辨率、波形等门槛问题。光周期（连续段内原始时间差）只能作初筛，不能给 USB 相位、微秒延迟或正面结论。
- bin_counts 相邻实测 SOF 间隔按实际时间评分；偏离名义 125 μs 超过 ±2.5 μs 或超出有效光学记录边界时排除，光标记在 SOF 边界 ±相对不确定度内归属不明确也排除。显示 0/1/2/... 光脉冲直方图、比值、连续空/多脉冲段时长，first_20_non_single_intervals 是定位异常的前 20 个区间。即使总比值=1，也可能存在同数量少/多脉冲；报告必须看直方图。空光脉冲位不等于已证明丢曝光，光学检测损失、休眠或工作条件变化仍为解释。
- circular_phase 使用每个干净的单脉冲微帧实际间隔的归一化相位，圆周平均、集中度、名义 125 μs 标尺上的绝对残差 P95/P99。相位接近 0/1 可正确回绕，不用普通算术均值。drift 仅对同段相邻的合格单脉冲微帧展开相位，缺口、非一对一、记录边界、半周期歧义时停止；展开步的回绕不是物理曝光丢帧。
- 预先固定的正面光相位标准：至少三段连续活动记录共 10,000 个合格微帧（明确不是拼成一次无间断长记录），每个评分微帧一光脉冲，无缺 SOF/模糊归属或声明活动但不连续的记录；P99 圆周残差加不确定度 ≤2 μs，单个连续段相位展开全幅加两倍不确定度 ≤4 μs，拟合总漂移加两倍不确定度 ≤2 μs，且无明显短/长光间隔（相对已观察中位数）。这些为 W120 的保守**工程测试判据**，不是 PixArt 或 XBAB 官方标准。缺口/校准不全归为阻断而非武断传感器故障，实际观察到偏离列为反例。光相位符合不代表曝光锁定。
- relock 仅报告 marker 后首次观察到 8 个连续合格且匹配独立基线的微帧，以及最后一个确认完整微帧时刻。计入联合不确定度，遮挡的边界或缺失 USB 事件不跨过去推测恢复；报告的是首次**观察到的**连续匹配，不识别真实控制器第一次回锁时刻。
- 即使 exposure_phase_candidate_only=true，也仅是基于用户提供、未由软件外部认证的同一设备独立映射与合格观测的待验候选。SensorLock_verified、ORCUS_hardware_verified、physical_latency_measured 始终 false；本工具不把最近光脉冲配给 USB 包，不能比较 XBAB 的 37/80 μs 对应帧物理延迟。

reference-board-only.json 记录 W120 核实的 HyperDrako 另一块板的原始提交及既有拟合统计；它没有完整校准的 USB SOF 同时基流，不能作为 W121 合格实测或 ORCUS 证据，不重建假时间戳。实际需要仪器后续按 W120 方案采集。
