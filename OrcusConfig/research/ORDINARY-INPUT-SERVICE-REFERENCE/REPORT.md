# 统一 Ordinary Input Service 参考

## 使用

在此目录运行 `python -B verify_service_reference.py`。本机 PATH 未发现 clang/gcc/cl，复用已审计 Python 而非引入工具链或翻译多份重复模型；Python 3.13.16 验证。现有兄弟目录中的 W160、WHEEL-IDLE-OWNER-REFERENCE、RECEIVER-RATE-TRANSITION-REFERENCE、ORDINARY-REPORT-LAB 参考源码以 SHA pin 直接导入复用，迁移文件夹时须同时保留这些依赖，不另外拷贝或改写旧引擎。全部纯离线 Python 标准库，不是驱动、固件或真实传输。

## 合并而不重新造 owner

- `OrdinaryInputService` 包含唯一 `UnifiedOwner`，复用既有 `QualifiedTransport` / `Reference` 的有界FIFO、精确报告+attempt所有权、ready拒绝与terminal/生命周期方法。没有同时维护 receiver `OrderedOwner` 的第二条队列。
- 新 ingress planner 同一序号域接收两种普通来源：已证明普通逻辑 wheel/motion/buttons，或调用方已经接纳并确认的不可变8B report。后者保留全部8字节、signed wheel -128..127、signed XY 及不透明尾部，不合并、不重编码，不把已接纳零report误判为零运动而丢弃。来源自己须保证同一物理事件只使用一种表示，不能同时提交原始逻辑事件和其已组装report。只接受已知5键 mask；不推断 opaque bytes 的物理意义。
- 普通 wheel 脱离 motion callback 独立成为报告，低/零XY不双发。队列满不丢后续输入，拒绝事件仍由源保留；阻挡后继ordinal插队，重复最近同事件只确认已有owner。诊断历史额外使用有界deque，而累计attempt/delivered数不因旧诊断滚出减少。
- 调用者提供真实资格已知的 `Opportunity(epoch,generation,serial,kind,ready)`。高率8K有一个可撤销的独立ready credit，不凭新输入/phase marker生成；低率1K/2K/4K复用现有8/4/2的slot divisor，只有资格确认的实际slot计数，过期/忙/空/拒绝均消耗到期机会、不积攒、不补跑。500Hz仅已证有线UI合法、无同样的共享receiver时序证据，不猜加除数。
- 只有经确认的有效Hz变化更新rate generation，撤销旧ready与slot partial；transport epoch、已排输入、已经在途的attempt都保留。相同Hz选择不重新定相，过时代次机会无效。terminal独立使用精确epoch+report+attempt，不偷偷产生下一次ready。旧明确拒绝立即保留同一FIFO头；暧昧acceptance/terminal保持隔离，必须有独立合法的精确确认，绝不自动重发。
- 控制切换只在源停入且neutral时开始，同一owner有序drain后才建立新epoch。Abrupt断连若仍有未决/待发报告，保留并明确拒绝 finish；不把未知当已取消，不自动跨epoch重发或丢弃。每次入口必须由一个串行事件循环调用，重入被拒绝，这不是RTOS锁或通用线程安全库。

## 三组整合因果回归

1. 不依赖motion callback的 wheel→拒绝→8K到4K切率→精确旧attempt终态→signed8B混合report及后继按钮释放保序→有界背压/重试。6 attempt/4正确交付，无剩余。合成已接纳8B含非零不透明尾2字节，完全保留（不是实物报告格式新增解释）。
2. 正常干净生命周期→新epoch同payload→旧terminal/旧ready不影响新owner；撤销一次高率ready后，后续wheel不能凭自身新建ready。3 attempt/3交付。
3. 低率空机会不积攒，暧昧acceptance跨切率隔离，真实语义匹配term后新ready才发送；后续abrupt仍保留1份已拥有旧report并拒绝新epoch。3 attempt/2交付/1明确保留；诊断容量2，累计attempt3不误作丢输入。

同时通过旧W160 8测试、Wheel idle owner 10测试及receiver rate transition 5测试。两次新回归JSON一致。独立maintenance/轮轴的既有absolute cadence小检查不额外产生发送。未做任何物理 timing 测量。

## 部署边界

`Submit` 是已有普通 adapter 的同步结果/模拟分类（accepted/definitely not accepted/ambiguous），本参考没有实现真实提交装置；不能从任意整数硬件状态猜测分类。原 ORCUS 尚未证明可复用独立ready、同一不可变报告owner、具备精确attempt/terminal身份、可靠source retention及跨rate正常服务generation。旧的原厂FIFO/USB mutex/完成回调等只证明通常API语义，不提供这些额外契约。若真实driver只异步返回、会重用descriptor或不能区分送达与未送达，需要另行受支持的标准普通adapter契约，不能直接移植。没有真实设备、未知资源、安全保护或任何固件/刷机操作。
