# AUDIT356 — 队列 Unicorn 随机差分（纯测试）

12000 组随机 produce/consume 对真实 W293 镜像
（idle282/enqueue289/merge284/dequeue276）与独立
Python 模型逐 op 比对：深度、first/spare 槽、非运动
XY 清零、合并饱和、合并计数（半字回绕）、屏障计数
（字节饱和 255）、空闲探针计数、消费者输出与 lift
清零。全部一致。固件不变，池 33B/8B。
