# W152 无后继普通输入时的独立USB重试来源核对

**结论：已在限定的原厂/W134正常同模式路径确认三类可能的独立驱动不会唤醒之前提交失败的普通报告。** 没有发现可以直接为W150提供已有space-ready重试的完整机制，不出候选，不改任何定时，不访问实机/物理MMIO或修改固件。以下均是普通软件事件、原生代码和明确的外部USB/传感器边界 fixture；不是物理SOF、采样、停帧或实测延迟。

## 1. 原厂真实软件 SOF 服务路径已经走通，当前鼠标SOF用户钩子为空操作

W69 已知原厂SOF IRQ 分支（原厂/W134一致）确认 bit8，保存原frame number，并生成12B普通USB driver软件事件type5。仅据该原厂指令构造准确的软件事件，**从原厂已识别的 post-SOF callback 开始离线执行**；没有执行该原始硬件 IRQ/MMIO 段。软件事件实际放入原厂独立 USB driver 固定事件队列，真实 driver线程读取。有限范围源码审计清楚区分普通 type5 软件事件与物理完成：

- driver worker 在type分派前会处理已有的完成描述符列表；实际列表非空时，任一driver event（包括SOF）可能间接处理**已经发生的物理完成**。这并非独立重试。
- 初次分配失败或驱动接受队列失败时，模型没有在途描述符，已有完成列表实际为空。我们不虚构完成通知。
- type5 经原厂 driver worker 的普通 class-list 迭代到每个已注册 HID class 的 SOF wrapper。使用原厂鼠标、另两HID类的固有类对象、原始描述符和原注册API；在虚拟软件配置对象中选择原厂FS/HS已有列表（状态configured，配置ID1）。原软件事件callback绑定来自原 init 源码。Mutex和实际bus speed外部边界为明确fixture，不运行设备初始化。
- 三个 HID class的真实wrapper链均执行。鼠标的最终SOF用户回调是 `bx lr`，仅返回；另两类用户SOF callback为NULL。这不是假设class driver无钩子，而是原厂真实已注册回调表和原生运行结果。
- 原厂/W134、FS/HS fixture、初始 driver allocfail/enqueuefail，共8组，各处理8个原生软件SOF事件。旧报告 ring始终1、busy0、在途0；源 FIFO、整个report ring、稳定缓冲及驱动事件序列均未改变。无普通FIRST/submit/source-append/wake调用。实际每个SOF均被消费，遍历三类，即总64个软件事件、192次class wrapper、64次已注册鼠标空操作callback。

因此该正常软件SOF不是空环/无描述符失败时的既有普通报告重试。不推断物理SOF频率或host IN token行为。

## 2. 普通已配置8K mode4 定时与零运动回调不等于新报告事件

沿用W149已证原厂mode4普通定时路径、8K配置 divider1，执行实际原厂 report selector（已验证普通timer IRQ调用目标；此次只调用selector，绝不写timer/peripheral）。真实SPI启动只保留已知启动尝试边界；实际原生 motion producer/worker 处理普通合法零XY、零wheel/flags fixture。已知初始失败后的 driver fixture设为可接受。

两个镜像、两种提交失败、三个已有合法回调模型status字节，共12组；每组16个普通selector事件、16次零位移callback、每8次原厂维护调用。原profile选择的现有可选maintenance标志直接读原始虚拟初始化数据为0（没有猜测设置或修改，激活后的路径不在测试范围），真实 inactive maintenance branch完成。总192个原生selector事件、192个原生零位移回调、24个正常inactive maintenance调用，均没有形成普通USB源消息、首次提交/重试或实际USB完成。report ring仍旧1，in-flight0，源FIFO空。

每组同样做强正确性正对照：第17个选择机会产生普通非零XY(5,-3)，实际 native mode4 motion worker通过原厂消息分配/append发出新源事件。原普通consumer循环执行后才重试旧wheel+1报告，旧→新报告顺序可通过原生completion在虚拟USB边界验证。没有手工造FIRST、直接发送或把静止运动当作物理停帧。

可确认**这些正常空闲回调不是独立重试源**。不覆盖真实按键/滚轮变化（它们是新输入）、激活的其它可选maintenance支路或未知实际callback调度。不能将16次模拟回调误当16个曝光帧，也不能由fixture推算真实等待多久。

## 3. 同mode2的已有软件恢复路径无独立普通重试

原厂普通用户class消息callback另有application配置事件5，不同于前面的raw SOF type5；对当前mode2的同状态普通配置通知执行已有注册callback，不改变report ring或提交状态。已知普通恢复wrapper调用原 driver remote-wake边界后，接受正常返回0/-11的路径仅设置已有普通 source gate和软件时标；其他普通错误（-19测试）不置gate。源队列、旧环、稳定缓冲、busy/在途均不变，没有普通submit或source-wake。真实driver recovery调用和USB生命周期变化未执行。

两镜像×两种初始失败×三种正常driver返回fixture=12组，原厂与W134结果一致。这里没有硬件控制操作，只是原有纯软件wrapper和明确driver返回值。更全面 suspend/resume 的原始report ring清空及source FIFO owner保持已经由W151独立核对，此处不重新做不同模式实验。

## 4. 范围及去留

W151 已证明普通消息peek/get/heap保留基础存在但报告空位不唤醒对应FIFO；W152进一步排查最自然的现有周期服务候选，没有找到在原普通同模式、无已完成描述符、无后继输入的失败恢复条件下自动重试的驱动。正常SOF可能排空已经完成的descriptor，正常新输入可触发重试，但不能拿它们代替待owner所需可靠通知。物理USB驱动/IRQ、其它动态回调、active optional maintenance、其它非覆盖类事件及实际设备状态仍未知；有限审计不构成全程序/实机不存在其它来源的绝对证明。

因此维持W150/W151的安全结论：目前没有可直接复用完整命令/通知/epoch合同的已证来源，不整合数值补丁，不添加未知资源、调度忙等或持续自动服务，不改变115µs。若将来找到真实普通独立重试源才重新评估，没有继续无限模拟的价值。

复现：`python -B audit152.py`（stdout JSON）。两个原始镜像分别审计并比较完全一致，W69/W149/W151输入哈希固定，重复结果一致。12个普通相关原始代码范围原厂与W134逐字节相同；没有生成可部署固件、没有实机IO或刷写、未修改他人研究文件。

