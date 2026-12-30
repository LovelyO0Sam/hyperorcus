# W158 · W134 普通源消息 8 字节逐字节展开（仅源级/虚拟CPU参考）

## 实质新增：普通 wired motion 每份8B源消息复制减少15条虚拟执行指令

W134 已有 W112 的 SPI 前-CS acquire 优化与私有16B report record init、W127/W131/W134 的固定16B环复制/peek及私有motion FIFO改进；这些不重复做。另查到早期 W5 6B SPI TX buffer 快速清零在现版确实不存在，但 W118 README 明确说明它因缩短已保留的 CS→START 裕量而**有意排除**。因此本次**不恢复 W5**，不改 SPI 初始化/时钟/CS/START、普通115µs默认、PLL、硬件或传感器设置。

新的独立热点在原厂普通 source→heap message 已成功分配、尚未发布到源FIFO的位置：正常的 wired movement report 是8B，现版仍调用原逐字节循环 memcpy；不同于已优化的后段16B环复制。原厂 W134 此普通源复制 callsite 与原厂逐字节相同；共享通用 helper 完全不改。参考方案仅对这个 source copy call 中固定8B长度用展开的 byte load/store，非8仍走原 helper。无新的运行态数据、内存分配、源 owner、ring、事件格式或协议。源分配、成功/拒绝判断、复制完成后原 FIFO publish、原 consumer、原 free、正常 transport 路径全部原样执行。源级概念如下（不是可刷补丁）：

```
// only the existing ordinary source-message copy site, after original allocation
if (length == 8) {
    output[0]=input[0]; output[1]=input[1];
    output[2]=input[2]; output[3]=input[3];
    output[4]=input[4]; output[5]=input[5];
    output[6]=input[6]; output[7]=input[7];
} else {
    original_byte_forward_copy(output, input, length);
}
// original FIFO publication unchanged
```

虚拟 Thumb 参考刻意保留每次 **byte read→对应 byte write** 的先后顺序、宽度及语义（不是无对齐保证的 word/halfword load/store，不将所有读放在写以前，不假设不存在重叠，不改变为 memmove）；保留通用 helper 返回时原 volatile r0-r3 最终值、callee-saved、SP/LR、APSR NZCVQ/GE、BASEPRI/PRIMASK。原8次迭代计数/分支和不必要保存/恢复是可移除的 CPU 指令。数据地址和实际 input→destination byte access order 与原 CPU 回放相同；未发布私有 heap message 的生命周期未改变。不会修复原报告环归属/滚轮/丢弃已知 bug，也不因更快 source copy 而声称改变数据新鲜度统计。

## 结果（同一 W134 明文实际已知普通软件路径的虚拟CPU差分）

| 范围 | 场景（基准和参考各回放） | 结果 |
|---|---:|---|
| 纯原 native copy helper / reference | 440 | 152 固定8B，288非8；0/1/2/4/7/8/9/15/16/17B，四对齐偏移、相同/重叠地址，NZCV/中断屏蔽fixture；任何一例的最终128B缓冲、逐次数据区读取/写入地址/大小/值、最终寄存器/flags 均相同 |
| 实际 W134 mode4 ordinary wired | 24 | XY正负极值/0，wheel -127/0/+127，按键未按/按住；22个正常8B源消息，2个无动作无消息；原始 motion producer→FIFO→原 worker→源heap/FIFO→USB报告ring→真实软件端点及原 completion，最终报告/队列/flags相同 |
| 失败、重试及普通控件 | 5 | 真正的 normal 源/USB allocation拒绝、原 software endpoint gate拒绝，后续合法输入重试；普通 direct press及release type2，断连拒绝再配置；相同输入结果、copy ABI 和原队列状态 |
| 队列与生命周期 | 4 | 24槽回绕、两个普通26份输入满环情况（保持既有原merge政策/缺陷）；native source heap实际254份消息容量、下一次自然分配失败（未进入复制）、原get/free后同地址重新获得、全部正常fixture释放；原结果相同 |
| 无线对照 | 10 | 原实际 mode4 RF worker 的正常 payload 边界，包含原软件模拟接受/拒绝、正负XY/wheel和静止；不进入修改参考的source copy site，计数、payload、普通数据状态均完全相同，物理RF传输/ACK未测 |

合计 **483 个场景/每种路径**，440个独立 helper 差分 + 43个实际普通W134软件链/控制场景。两次输出 JSON SHA 一致。

实际普通8B source copy 动态虚拟 call-boundary hook 计数从39→24，差额**15条**；每个含一份正常motion source消息的完整场景总虚拟执行数也准确减少15，含两份为30。全scenario净减和copy调用次数完全一致，没有其他路径偷省操作。保留原字节访问宽度与相同的内存读写顺序（对 overlap fixture亦相同），避免把“字节级等价”偷换成“总线/对齐肯定可用”。

**明确取舍：** 这个最小单调用点的 guarded reference 在非8B经过原 helper 前多2个判断/1条跳转，即+3条指令；原普通release的1B源消息有这个微小的虚拟开销，直接 press路径不调用这个辅助复制，RF正常路径也无变化。如果后续要求任何非8B都零附加指令，应在合法源级构建中只专门化已知固定8B普通源入口并保留原通用路径，不能假称当前这版无回退代价。现阶段参考没有已验证的新代码放置/flash空间，56B 只是独立虚拟参考的尺寸，**不是目标固件地址或已验证可插入空间**。不以历史代码洞推导可用资源。

理论按256MHz、每条指令仅1周期做数量级换算，15条≈0.0586µs；不是实际耗时/时延下限或真实收益，无法宣称用户能单独感知。其价值是高频正常软件路径确定少掉循环与栈保存，既有输入协议和正常数据顺序不变，绝对不通过缩短传感器总线必要等待提前START。软件最低延迟仍需与其他已证安全CPU热点及正确报告owner累积改进，不将本结果夸张为SensorLock/FrameSync。

## 复现与边界

本目录 `python -B audit158.py`。真实原厂 ordinary native 指令在现有 W134 虚拟运行时执行，源 copy call 边界的**虚拟** scratch 函数代替仅用于测试；没有改写原 firmware image 中任何字节、生成 target HEX/BIN/updater/可刷件、读取设备或物理MMIO，无新权限、安全保护或资源改动。外部物理传输、普通 descriptor allocator/free、调度仍是明确 fixture；无线仅软件原 RF dispatch边界，没有真实RF。没有实际硬件延迟、物理 USB/传感器行为或真实输入丢失频率测量。保留已知原报告/轮/button correctness缺陷，不能把字节优化当它们已修复。建议如果根继续做，先解决合法源级放置/ABI/全文件校验、尽可能避免非8B额外判断成本；**本轮不生成/刷写任何固件候选**。
