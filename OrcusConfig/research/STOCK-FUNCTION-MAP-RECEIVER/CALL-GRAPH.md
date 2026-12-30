# 原厂接收器普通 functional call graph

以下为已知正常业务语义的高层伪代码，非完整 C 反编译或可直接烧录源码。地址为固定原厂明文；普通动态边界和 R38 状态见 catalog.json、README。所有调用仅限普通已接受 HID 输入及普通USB报告。省略其它类别/未知分支以及所有不可公开分析或排除的层。

## 普通消息→8K ring2→提交→完成

    ordinary startup 0x0e0b27f8
       -> reset_six_rings 0x0e0bcf8a
          -> ring_init 0x0e0b2b28 (0..5)
       -> normal worker entry 0x230019bc (startup pointer 0x0e0b2878)

    already accepted ordinary local report
       -> normal worker 0x230019bc / wait 0x230019c8
          -> FIFO get (ordinary veneer 0x23003960 -> 0x0e0bb67c)
          -> rate_mode 0x23001cd4 -> divisor helper 0x0e0b2b78
             if divisor != 0: alternate_push 0x23001ce2
             else: ordinary 8B adapter 0x230018bc
                    -> ring push 0x23001bc0:
                         if full: return 0
                         else copy ordinary internal 16B record, publish indexes
                    -> if accepted: ordinary notification 0x0e0b270c
          -> release source message via 0x23003970 -> 0x0e0c27ea
          -> ring2 first service 0x23001a0c
             -> peek 0x23001c50 and ordinary busy check
             -> stage persistent 8B payload
             -> submit 0x23001e9c -> HID class dispatch 0x0e0bf8d6
             -> remaining worker checks omitted -> FIFO wait

    ring push returns false and worker still releases source:
       documented ordinary loss condition under full ring; no source retry recorded.
       See ORDINARY-REPORT-LAB for prior separate native cases.

    Stock first-service ordering:
       peek before busy check.
    R27 source patch:
       busy check before peek (old duplicate head already addressed).
    R38 exact program image:
       no matching locally accessible clear HEX -> source-record lineage only.

    ordinary app completion 0x23001838
       if direct-completion flag:
          clear direct flag + busy; do not pop ordinary ring2
       else if ordinary busy:
          retire prior ring2 head via 0x23001c98
          peek next 0x23001c50
          clear/reacquire busy and submit next persistent report
       otherwise:
          no known ring retirement

## Real ordinary HID class registration/submit/complete

    normal class registration 0x0e0b3794
       -> dispatch 0x0e0bf8dc -> register native 0x0e0bf7a6
       if already active: refuse registration
       else: store validated original callback table and descriptor metadata

    registered ordinary motion callback table 0x0e0c30f0
       slot +0x00 -> ordinary readiness 0x0e0bcfe6
       slot +0x18 -> normal IN complete 0x0e0bd040
       slot +0x20 -> ordinary software SOF 0x0e0b35a8

    normal submit class dispatch 0x0e0bf8d6 -> native 0x0e0bf842:
       if not active: refuse before allocation
       descriptor = allocate(payload)    # ordinary boundary stub
       if no descriptor: return refusal
       result = enqueue(descriptor)       # ordinary driver boundary stub
       if explicit refusal: free(descriptor); return result
       return accepted                     # not physical delivery

    actual generic ordinary class IN completion 0x0e0bf6aa:
       if descriptor belongs to known ordinary IN endpoint:
          call registered +0x18(class, stable_buffer)
          # explicit driver status does not select/carry ordinary app retirement here
       call normal descriptor final ownership-release boundary
       # normal app callback -> ordinary complete as above

In three new native virtual conditions status=0/-5/-1 all lead to app callback with identical class and buffer, retired head and next offer. Real delivered-vs-undelivered distinction and descriptor generation are not established.

## Ordinary SOF callback / alternate lower-rate queue

    registered ordinary SOF 0x0e0b35a8:
       prior callback                    # explicitly stubbed and excluded
       ordinary veneer 0x0e0c2938
         -> alternate_service 0x23001d5c
       [remaining callback not analyzed]

    alternate_push 0x23001ce2(packet):
       if count == 16:
          retire oldest and update known ordinary discard counter
       place new packet, advance write, increment count

    alternate_service:
       divider = native_rate_divisor
       if divider == 0:
          clear alternate queue count; synchronize read/write index
          reset alternate tick
          return                         # no ring2 retry
       advance ordinary tick toward divider
       if insufficient ticks or no alternate head or ordinary transport busy:
          return
       stage oldest alternate 8B with direct-completion ownership flag
       result = normal HID class submit
       if accepted:
          advance alternate head, decrement alternate count
       else:
          release busy/direct flag, retain unaccepted head
       # later direct app completion clears busy/flag; does not retire ring2

The new 17-element case observed capacity16 overflow and one known ordinary discard, a direct submission at divider2 on second software callback, and an explicit direct completion keeping existing ring2 intact. Supplying virtual rate128 then invoking ordinary SOF clears remaining alternate count. This is not hardware profile-switch assurance.

## Ordinary lifecycle and wake: known partial routes

    generic class_enable 0x0e0bf762:
       set ordinary class active bit
       call registered readiness(class,1)
       [ordinary optional scheduling boundary stub in test]
    generic class_disable 0x0e0bf740:
       clear ordinary class active bit
       call registered readiness(class,0)
    readiness 0x0e0bcfe6:
       lookup original ordinary class app record at 0x0e0b351c
       update current ready boolean; on enable update existing status field
    explicit ordinary startup reset 0x0e0bcf8a:
       initialize ring 0..5 metadata

Native virtual enable/disable preserve the existing ordinary ring and busy. Explicit startup reset makes all six queues logically empty. Neither proves full USB disconnect, sleep, driver cancellation, old-completion handling, or real reopen semantics.

Ordinary notification 0x0e0b270c performs a conditional coalesced software notification through the existing helper 0x0e0b26f4 after confirmed ring admission. Consumer/wake relation currently not proven. Ordinary FIFO get 0x0e0bb67c has existing nonempty get and empty wait branches; no proven non-spinning independent retry or source retention contract. Do not patch before those ordinary contracts are established. In particular, do not infer that a reported completion error means a report never reached the host.
