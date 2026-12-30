# USB queue identity audit (read-only, no candidate)
W113 release and W116 offline image only, no device access. This addresses the residual head-origin/generation question, not application of a patch.

## Documented interface and exact native correspondence
Pinned Nordic Zephyr SDK 1612683d4010:
- [HID device callback and submit interface](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010/include/zephyr/usb/class/usbd_hid.h): asynchronous input-report completion has device plus submitted report-buffer pointer; not application queue index, descriptor pointer, generation or completion result.
- [HID class request handler](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010/subsys/usb/device_next/class/usbd_hid.c#L205-L250): IN request dispatch calls the app's completion callback with original buffer base; unlike OUT, this code does not suppress callback for nonzero err. The class frees request after callback.
- [USB class API and private class data](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010/include/zephyr/usb/usbd.h): class request itself receives net_buf plus err, but app input-report-done interface does not.
- [UDC buffer info](https://github.com/nrfconnect/sdk-zephyr/blob/1612683d4010/include/zephyr/drivers/usb/udc.h): net_buf user metadata is controller endpoint flags/ownership and transfer result. The owner is typically a class instance, not an application queue record. These fields are not spare storage.

In the pinned ORCUS binary native HID device 0x0E088E98 points to configuration 0x0E08993C, class data 0x23006FF4 and class API 0x23007030. API request slot +0x10 resolves to 0x0E0824EC; SOF slot +0x1C resolves to 0x0E0824A6. At IN branch 0x0E08255E..568, native code loads app callback table slot +0x18, loads R0=device and R1=descriptor buffer-base field [R4,+0x14], and calls callback at 0x23004EA8. Native request error is tested only for OUT path. Actual descriptor pointer and status are not supplied as documented callback arguments. The input-report callback does not use incidental extra register values as identity; they cannot be relied on across ABI calls.

Every one of the three stock submit entry sites uses the same original persistent report pointer 0x2300E221 when it reaches class submit (W116 does not alter it). The original HID submit uses native allocation and synchronous copy to descriptor fields +0x0C/0x14, length 8, endpoint (+0x18), and owning class (+0x1A = 0x23006FF4). The lower request has metadata sufficient for the USB stack, but not a link from descriptor to originating application head. A recycled descriptor address would not be a generation either.

## Native evidence
24 paired class-request tests (two images, FS/HS, success/two synthetic nonzero error values, original vs alternate modeled descriptor addresses). In each pair the historical origin differs:
1. Native producer queues report A before queued submit.
2. Direct report A submitted while queue empty, then identical A queued before completion.
At completion, known queue bytes, busy, mode, persistent report, scratch and descriptor all match. Native class request callback arguments identically (0x0E088E98,0x2300E221), even with alternate descriptor address or nonzero err. This is a constructed same-state counterexample to deriving origin from those fields or data equality. This does not claim equality of every byte of physical SRAM or actual frequency of identical payloads.

Another 24 native request tests executed actual application callback rather than observing its args only. Both success and modeled nonzero IN completion statuses invoke the same callback, pop the current queue head and clear busy, including direct-origin case. The actual allocator/enqueue/free/physical transfer boundaries are mocked; genuine original class and application paths execute. See identity-audit.json.

Native queue read/write cursor cycles by 25 slots, not an exposed monotonic epoch; a stale peek and direct report competing with a new head cannot be solved by a bare present-head comparison. Original disconnect/reconnect and stale failure-release interleavings (residual-audit.json) show why merely fixing atomic busy claim is not complete ownership.

## Blocker and decision
No existing documented per-application-head identity/generation is carried to completion. Do not use undocumented descriptor bytes, UDC owner/flags, incidental registers, queue slot index or same stable pointer as a ticket. The SDK's supported report-pointer callback could distinguish *different explicitly owned persistent buffers*, but currently all paths share one address. Any future distinct-buffer design would require proven DMA alignment/lifetime, cancellation drain or generation ownership across reset, and correct queue handoff before claim. The old scratch area is previously used staging, NOT automatically a newly authorized DMA buffer. Existing class request can distinguish error at lower layer, but suppressing app callback alone could leave busy permanently held; preserving retry and lifecycle semantics requires a proven ownership transaction.

No full ownership correction can be derived from present evidence with the given constraints. W116 stays offline as partial claim/staging mitigation; no updater, no additional candidate, no device operation. Future work must establish end-to-end origin and cancellation ownership at the documented interface rather than guess state. SensorLock and physical latency remain unverified.

Reproduce: python -B identity_audit.py (writes only identity-audit.json).
