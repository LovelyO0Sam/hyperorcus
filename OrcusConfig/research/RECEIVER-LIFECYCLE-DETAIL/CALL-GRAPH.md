# 接收器普通 USB lifecycle 新增调用图

固定原厂普通代码，不是生产补丁。地址用于对应已有明文。N=虚拟CPU执行，S=局部静态，B=边界明确为桩。

    ordinary app registration 0x0e0b381e/3820 (S)
       -> ordinary registration 0x0e0bf61c (N, mutex B)
          -> context 的空 callback 字段 = 0x0e0b3605
    ordinary lower software lifecycle publication branches (S)
       event3: set ordinary suspended state bit; publish 3
       event2: clear ordinary suspended state bit; publish 2
       other known event0/1, configuration5
       -> 0x0e0bf648 ordinary publisher (N)
           if callback exists:
               0x0e0b6f8c queue event (N, pool/wake B)
                   acquire a node; copy context + event value
                   append FIFO; request ordinary work wake
       -> 0x0e0b6efc ordinary event consumer (N, work schedule/free B)
           if initialized ordinary context:
               unlink one event
               call registered callback(context, message)
               release event node
               if nonempty: request next ordinary work wake
       -> 0x0e0b3604 application normal USB event handler (N)

Observed high-level app states, initial mode2 and class ready:

    event3 pause-like:
       saved_mode = mode            # actual order before duplicate test
       if mode == paused:
           return                   # repeated event overwrote prior state
       if ordinary class ready:
           enter ordinary gate 0x0e0b267c
               on first 0->1 transition: clear notification and ordinary busy
           post ordinary follow-up software message
       mode = paused(3)

    event2 resume-like:
       if mode == paused:
           if saved_mode != paused:
               if ordinary class ready:
                   clear gate/latch 0x0e0b26bc
                   post ordinary follow-up software message
               else:
                   follow existing mode-specific ordinary branch
               mode = saved_mode
       # saved paused -> no mode restore

    event1 remove-like:
       if stack enabled: existing stack-disable boundary
       update ordinary mode
    event0 ready-like:
       if stack disabled: existing stack-enable boundary
       update ordinary mode
    event4 reset-like:
       move ordinary configured-like mode to mode1
    event5 configured-like:
       on observed mode1->mode2:
           set existing config notice; clear ordinary motion busy
           mode = 2

These branches do not directly pop/report or reset ordinary ring metadata in the tested app callback path. Physical stack cancellation is an explicit boundary; so is the follow-up software message consumer beyond the identified ordinary queue.

    on ordinary gate-transition follow-up:
       0x0e0bb370 post to previously identified ordinary message queue
       -> 0x0e0b2a94 existing consumer
       -> 0x0e0bb424 ordinary queue get
       -> mixed dispatcher 0x0e0bdaf0 (UNEXAMINED; do not cross into it)
    if old ordinary completion arrives while app motion busy == 0:
       existing generic class completion -> ordinary app completion 0x23001838
       normal pending ring head remains (in explicit fixture)
       later ordinary worker can offer same pending bytes again
       # real descriptor validity/cancel/host delivery not known

Suggested host-independent software contract (not implemented firmware):
- A repeated pause keeps the first previous state. A genuine restore uses that preserved state, not the paused sentinel.
- Use transition completion to distinguish not-submitted, canceled-with-proven-nondelivery, delivered and ambiguous. Unknown delivery must not automagically consume or resend reports.
- Clearing application busy alone is not a verified retirement or cancellation event. Preserve normal report ownership/order until a proved normal retirement/cancel. Old and new connection episodes must be distinguishable before accepting late completion as belonging to a new owner.
- Avoid silently discarding ordinary release/wheel/delta on overflow/reconnect. If transport resets and exact delivery cannot be known, report ambiguity rather than fake an input sequence.
- No deployed modification is justified until real ordinary driver and downstream follow-up state/cleanup can be established. This file is functional documentation only.
