# ORCUS W5 / Crystal R4 — XBAb public timing audit

Scope: offline only. Current release W5 mouse / R4 receiver remains unchanged.
No real device/HID access, capture, writes, update, new firmware or installer;
no change of hardware resources, timeslot protocol, sensor/clock parameters,
existing release or recovery images. The evidence below is original ORCUS
native code, an isolated comparison in Unicorn, or a conditional calculation,
not measured mouse-to-host latency or native SensorLock.

## Public idea vs actual host event

XBAB describes an adaptive SPI-read lead relative to the actual host polling
time rather than assuming SOF is the poll, and discusses reducing input-path
timing variability. Their measurements are their device, not ORCUS:
https://xbabtech.com/blog/firmware/

W5 verified stock USB path:

| Step | Address / observation |
|---|---|
| USB SOF | 0x0E078348 reads GINTSTS/GINTMSK. Bit 3 branch 0x0E07835C. Acknowledges at 0x0E078368. 0x0E078374 is W1's hook of the cached frame field. It is a software SOF response, not an IN token. |
| HID queue / software submit | 0x23002CEC -> 0x23002A18; 0x23002CF6 -> 0x0E06E0D8; 0x0E06EA84 checks configured transport and readiness. Successful enqueue is not physical transfer. |
| Native controller packet arm | 0x0E07793C computes available FIFO capacity and packet size; 0x0E077A2A writes size; 0x0E077A8A writes enabled endpoint control; 0x0E077B0C pushes each packed 32-bit FIFO word. |
| IN completion | Global bit 18 at 0x0E078420. Endpoint selection at 0x0E0785D0; the endpoint status is masked and acknowledged. Bit 0 dispatches completion handling at 0x0E0786B6, then queues a native event through 0x0E0786D2/0x0E0786EA. |
| HID report complete callback | 0x23004EA8 -> 0x23002C5C, after lower driver event delivery; native logic makes the next pending report available when possible. |

Actual W5 native interrupt mask setup 0x0E0830E8 -> 0x0E0830EA writes
DIEPMSK(+0x810)=0x43 (bits 0,1,6). 0x0E0837C6 restores the saved mask;
0x0E078430 reads it for the IN interrupt. No observed handler for an
unaccepted host polling token; bit 4 is not enabled. Nordic's public
*LM20A* USBHS DWC2 descriptions explain the mask and transfer completion
semantics, and explicitly limit empty-TxFIFO IN token status to
non-periodic IN endpoints. These are supporting controller-family
references, not proof of an H20-specific hardware capability:
https://docs.nordicsemi.com/r/bundle/ps_nrf54lm20a/page/usbhs.html-register.diepmsk
https://docs.nordicsemi.com/r/bundle/ps_nrf54lm20a/page/usbhs.html-register.diepint0
Public Zephyr DWC2 reference driver:
https://github.com/zephyrproject-rtos/zephyr/blob/main/drivers/usb/udc/udc_dwc2.c

### Conditional timing model (not measured)

P = report period (125 us at 8 kHz); D = actual SPI-start to endpoint-ready
duration, L = read lead relative to next SOF, delta = host IN offset after
SOF, g = safety slack. A sufficient deadline inequality is

    -L + D + g <= delta
    L >= D_max + g - delta_min

The current evidence does not establish D_max or a positive delta_min.
W5 already has its existing optional bounded SOF scheduling (16–110 us)
and wireless 8K LOCK (16–54 us). Do not reduce the lead automatically
from a deferred completion timestamp. A software lead must be checked
against the *actual* endpoint-ready deadline.

Counterexample, hypothetical numbers solely to demonstrate ambiguity:
D=24 us, L=16 us => ready at +8 us. Host A attempts IN at +4 us (too early)
then +129 us; host B omits the first poll, then polls at +129 us. Both
can generate exactly the same SOF observations (0,125), SPI start -16,
queue/ready +8, and successful reported completion +131 (illustrative 2 us
notification delay). The original observations cannot distinguish early
NAK from host skipping a microframe. Lowering lead can add an entire
125 us report wait. Even a stable past success cannot establish a future
host polling offset. No adaptive-controller firmware is justified.

## Optical buttons and wheel

Native timer IRQ 0x0E06A718 acknowledges its compare event and calls
RAM 0x230025E8. That routine independently samples two optical inputs,
reapplies their native event/illumination configuration, checks current
mode, changes in state, mapping and profile conditions, dispatches
native button actions. Read helper 0x0E069B00 performs validated port
index check, table lookup, one GPIO IN load and bit extraction.

Native timer init 0x0E06A74C loads compare values 20 and 800 and prescaler
field 4. Native runtime 0x0E080314 -> 0x0E0708C0 uses an exact stock
table at 0x0E089E9C:

    index 1: 500; 2: 190; 3: 100; 4: 125 (counter ticks)
    nonzero byte 0x23006D0C multiplies by 10 (its UI semantic not verified)
    runtime sample compare = 60 counter ticks

At 0x0E0704D8 normal 1K,2K,4K,8K rate branches pass indices 1,2,3,3
respectively. 8K therefore already selects the shortest stock table
interval. No new clock setting or shorter emitter interval is justified.
Ticks are reported, without assuming an unverified timer source or
claiming real optical edge latency. The native table function and timer
programming were run for every 8-bit input (256) and flag values 0,1,255:
768 table cases and 768 timer-write-sequence cases passed in offline
emulated RAM and MMIO. The actual W5 native routines and table bytes
match stock; W5 modifies other existing rate scheduling hooks, not these.

Wheel scan 0x0E06C2C8 reads the same GPIO input register twice
at 0x0E06C2DE/E0 and obtains one input bit from each read. Combining
into one register read is not a behavior-preserving optimization:
for the two encoded inputs, among the 8 legal one-bit old->new Gray
transitions, 4 of 8 differ between the original split observation
(old high bit, new low bit) and a first-read-only snapshot. It could
change which scan emits a real wheel transition. Existing debounce,
threshold and action handling stay intact.

## Ordinary USB FIFO packing: independent arithmetic feasibility only

W5 actual driver 0x0E07793C..0x0E077B17 is byte-identical to original.
Native packed FIFO loop 0x0E077ABC..0x0E077B12 is 86 bytes. A 76-byte
countdown formulation avoids repeatedly computing index+1,+2,+3.
The experiment is emulator-memory only, not a source/binary release.
At each packet, use remaining byte count instead of ascending index:

    remaining = packet_length
    while remaining > 0:
        word = read8(p)
        if remaining > 1: word |= read8(p+1) << 8
        if remaining > 2: word |= read8(p+2) << 16
        if remaining > 3: word |= read8(p+3) << 24
        p += 4
        remaining -= 4
        fifo_write32(word)
    # Original outer packet count, current buffer and total remaining
    # accounting retained; zero length retains original behavior.

No unaligned multi-byte loads, tail overread, skipped safety/endpoint
check, different MMIO write, different report payload or new resource.
Repeated reads stay ordered. The comparison used the native Thumb
loop plus a separately assembled count-down alternative in emulator RAM.
At the common exit, verified packet length, total remaining, packet
count, source and byte-cursor pointers, last packed word. Every
read address/size and FIFO write address/value/order matched.

308 isolated fixtures: lengths 0..64,127,128,129,255,256,511,512,513,
1023,1024,1025,2047 x 4 byte alignments; deterministic nonzero mixed
payload. Dynamic instruction counts from emulator (not clock cycles):

| bytes | stock | arithmetic alternative | saved |
|---:|---:|---:|---:|
| 0 | 7 | 7 | 0 |
| 1 | 25 | 18 | 7 |
| 3 | 29 | 22 | 7 |
| 4 | 31 | 24 | 7 |
| 8 | 55 | 41 | 14 |
| 16 | 103 | 75 | 28 |
| 64 | 391 | 279 | 112 |
| 512 | 3079 | 2183 | 896 |
| 2047 | 12293 | 8709 | 3584 |

Also verified actual native driver function entry 0x0E07793C with
fixture-defined RAM and mocked MMIO (not hardware):
14,256 cases; 4,860 success, 9,396 error, 65,670 FIFO words. Dimensions:
endpoint 0/1/3 (EP0 only control), endpoint type 0/1/2/3; MPS 8/64/512;
length 0,1,3,4,5,8,13,64,65,513,1025; available capacity 0/2/32/1024;
endpoint valid true/false; byte align offsets 0/1/3; initial BASEPRI
0/0x40. Return value, restored BASEPRI, native state memory, MMIO
write order/value, per-byte source reads and lower driver callback
arguments all matched. This does not prove concurrent asynchronous
interrupt/endpoint-completion/reconnect behavior on actual hardware.

8-byte report savings 14 instructions / 256 MHz = 54.6875 ns *if*
one cycle per instruction. This is an illustrative CPU work estimate,
not an actual duration or measured end-to-end gain, and cannot imply
a fraction of a microframe or stable phase improvement. There is
not enough measured benefit and complete lifecycle evidence to justify
another firmware release. Preserve existing W5/R4. No candidate was
written into a real firmware file.

## Disposition

There is a clear original-driver boundary between a cached SOF,
software queue submission, endpoint arm/FIFO preparation and deferred
completion. XBAB's genuine host-polled dynamic lead is not currently
observable. The optical 8K path already uses fastest stock table,
and the wheel simplification fails exact edge equivalence. Retain
W5/R4 as latest independently released, offline-verified firmware pair.

W5 mouse updater:
release/LOW-LATENCY-W5/ORCUS-H20-8K-W5-MOUSE-ONLY.exe
SHA256 0d5f400730c96f3796cef7a34434667648b3821de9569b6b2fca7ee356780516
R4 receiver updater:
release/LOW-LATENCY-R4/CRYSTAL-8K-R4-RECEIVER-ONLY.exe
SHA256 aa840b4dd147d82b410df1bd2aaa8842dc234fe5c8c7cae3a11d1429f81ec809
Use each release's existing recovery instructions. Nothing has been
installed or changed by this audit.
