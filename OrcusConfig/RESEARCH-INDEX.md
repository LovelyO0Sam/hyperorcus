# ORCUS research archive — 2026-12-30

This snapshot preserves the project's independently written research, implementation, host tools and offline test sources through the local W291 generation. The archive contains historical experiments, including failed and superseded approaches; it is not a supported firmware release. W240B is an offline-tested hotfix, not hardware acceptance evidence. Cross-device sensor exposure lock and physical latency require independent measurement.

The public archive intentionally omits generated firmware/updaters, vendor images, protected packaging implementations, external repository/SDK clones, bulk decompilation dumps, personal capture logs and build caches. Some historical scripts expect those inputs locally and cannot run unchanged from this source-only repository. See the existing third-party notices and upstream licenses. No manufacturer endorsement is implied.

## Latest work
- AUDIT366: hw_advance 20000 exact differential PASS.
- AUDIT365: delivery saturation counters PASS.
- AUDIT364: hw_isr 18000 interleaved invocations PASS.
- AUDIT363: edge281 40000-beat exact differential PASS.
- AUDIT362: overnight stage summary, W293 + driver 1.83.
- AUDIT361: configurator text/schema consistency PASS.
- AUDIT360: register-list duplicate guard, W293 unchanged.
- AUDIT359: cold-boot garbage-RAM scan PASS.
- AUDIT358: JIT-cache stub census, AUDIT332 fixed.
- AUDIT357: cfg_set8 20000 malformed Unicorn cases PASS.
- AUDIT356: queue 12000 randomized Unicorn ops PASS.
- AUDIT355: pool reclaim census, no change.
- AUDIT354: sync_enter 600 randomized Unicorn cases PASS.
- CFG183 (configurator 1.83): W273/W274/W276 merge-wild warn/refuse.
- AUDIT353: historical rebuild PASS under new guards.
- AUDIT352: literal-pool/alignment guards, W293 unchanged.
- AUDIT351: absolute-branch/directive truncation guards, W293 unchanged.
- AUDIT350: motion_watch audit, consistent.
- AUDIT349: stage summary, W293 + driver 1.82.
- AUDIT348: census rerun PASS.
- AUDIT347: strict cbz sweep, W293 clean.
- AUDIT346: historical rebuild rerun PASS.
- AUDIT345: DesiredConfig audit, consistent.
- AUDIT344: ParseR1 audit, consistent.
- AUDIT343: edge bucket 20000 combos PASS.
- AUDIT342: adaptive 300k drift PASS.
- AUDIT341: queue 60000 random ops PASS.
- AUDIT340: controller 20000 random combos PASS.
- AUDIT339: guard 20000 random combos PASS.
- AUDIT338: dispatcher full page grid PASS.
- AUDIT337: arm_b epoch model PASS.
- AUDIT336: summary update through AUDIT335.
- AUDIT335: counter wrap audit, consistent.
- AUDIT334: MeasureR1 display audit, consistent.
- AUDIT333: auto worker dead code confirmed, no W294.
- AUDIT332: sensor_reinit model PASS.
- AUDIT331: stop path model PASS.
- AUDIT330: hw_realign model PASS.
- AUDIT329: hw_isr_p3 model PASS.
- AUDIT328: hw_wrap model PASS.
- AUDIT327: quiesce model PASS.
- AUDIT324: overnight iteration summary.
- AUDIT323: HW state offset census PASS.
- AUDIT322: callee-saved clobber census PASS.
- AUDIT321: real-device residual checklist consolidated.
- AUDIT320: W261 rebuild 4-byte guard diff located (do-not-flash already).
- AUDIT319: historical rebuild gate PASS (21 gens; W261 pre-existing mismatch).
- AUDIT318: fault-range cross-file consistency PASS.
- AUDIT317: arm_a gate matrix PASS.
- AUDIT316: hw_isr event matrix PASS.
- AUDIT315: hw_advance DMA invariants PASS.
- AUDIT314: controller random invariants PASS.
- AUDIT313: gate edge bucket invariants PASS.
- AUDIT312: guard extreme-combination invariants PASS.
- AUDIT311: dispatcher malformed matrix PASS.
- AUDIT310: primask pairing census PASS.
- AUDIT309: push/pop stack balance census PASS.
- AUDIT308: literal constant census PASS.
- CFG182 (configurator 1.82): SensorArm retries 0x16 occupied.
- AUDIT307: pool reclaim candidate already narrow, no W294.
- AUDIT306: recursive branch-target census PASS (81 allocations).
- CFG181 (configurator 1.81): AutoRecovery refuses W280-W292 auto-restore (occupied fault).
- AUDIT305: slew208 CC5 commit invariant model PASS.
- AUDIT304: ack208/sof208 entry model PASS.
- AUDIT303: ref208 model PASS; W269 ref_seed dead code noted (two-SOF bootstrap).
- AUDIT302: hw_deferred decode gating model PASS (magic/mode/depth/stall/pop).
- AUDIT301: strict cbz/cbnz truncation guard in assemble() (env-gated, build293 default on); strict W292 rejected, W293 clean.
- W293 (schema 0x0268, driver 1.80): sync_enter occupied cbnz truncation fix; W280-W292 arm ignored occupied SPI BUSY (AUDIT300). Pools 33B/8B.

- [Configurator 1.79 legacy readback sanitize](research/CFG179-LAB/README.md) — downgrade/corrupt NVM record no longer unreadable

- [AUDIT299 stall208 watchdog model](research/AUDIT299-LAB/README.md) — all paths + long-silence cadence, no firmware change

- [AUDIT298 producer/consumer queue integration](research/AUDIT298-LAB/README.md) — 24000 random ops vs model, no firmware change

- [AUDIT297 adaptive closed-loop drift simulation](research/AUDIT297-LAB/README.md) — +-5% drift tracking err <=1U, no firmware change

- [AUDIT296 cold boot / arm epoch / stop guards](research/AUDIT296-LAB/README.md) — garbage-RAM models, no firmware change

- [AUDIT295 DMA bounds / budgets / IRQ / counters](research/AUDIT295-LAB/README.md) — min publish budget 23 ticks at Period 92, no firmware change

- [AUDIT294 config word / cfg_set / sampling map](research/AUDIT294-LAB/README.md) — 131584 exhaustive cases, no firmware change

- [Configurator 1.78 preset/probe enable fix](research/CFG178-LAB/README.md) — presets/probe no longer inherit adaptive fault block, fault warnings in all modes

- [AUDIT293 NEXT sequence model](research/AUDIT293-LAB/README.md) — 4032 cases, no firmware change

- [Configurator 1.77 robustness](research/CFG177-LAB/README.md) — SameR1 null guard, AutoRecovery adaptive clear

- [AUDIT292 primask/basepri pairing scan](research/AUDIT292-LAB/README.md) — no firmware change

- [W292 delivery primask fix](research/W292-LAB/README.md) — schema 0x0267, pools 37B/8B

- [AUDIT291 consolidated adversarial audit](research/AUDIT291-LAB/README.md) — branch/push-pop scans, model sweeps, click-ordering hardware method

- [Configurator 1.75 adaptive fault block](research/CFG175-LAB/README.md) — manual APPLY cannot set adaptive on W271-W290

- [W291 adaptive edge pop-return fix](research/W291-LAB/README.md) — slim edge popped caller stack word as pc since W276, push lr same size

- [W290 adaptive guard phase0 cbz truncation fix](research/W290-LAB/README.md) — Keystone silently truncated cbz offset since W271, cmp/beq same size

- [Configurator 1.74 sampling display robustness](research/CFG174-LAB/README.md) — masked barrier delta, barrier shown in all modes, keep-center note

- [W289 empty first-sample and probe XY zeroing](research/W289-LAB/README.md) — no stored sample carries empty-frame XY

- [W288 dispatcher page extraction fix](research/W288-LAB/README.md) — W282–W287 GET/APPLY routes dead (r7 held magic+page), restored

- [W287 empty spare XY zeroing](research/W287-LAB/README.md) — merge base zero by construction, empty-XY assumption retired for the producer merge

- [W286 idle probe shift revert](research/W286-LAB/README.md) — W285 shift-24 tested the watchdog counter bit; do not enable the probe on W285

- [W285 idle probe gate-bit fix](research/W285-LAB/README.md) — superseded by W286: the shift change was a misdiagnosis (gate is word bit15, shift 16 was correct)

- [PureSync items 6/7 audit](research/AUDIT67-LAB/README.md) — wheel debounce and Q16 flattening skipped with quantified rationale and reopen conditions

- [Configurator 1.68 read-only probe](research/CFG168-LAB/README.md) — manual GET dump of diag pages 4/8, zero writes, no polling

- [Configurator 1.67 preset cards](research/CFG167-LAB/README.md) — four fill-only presets (continuous/adaptive/gate default/gate conservative), idle probe forced off

- [W284 merge barrier](research/W284-LAB/README.md) — empty/lift samples no longer merge into spare displacement, barrier counter HW+145; clicks bypass merging (ordering residual open)

- [W283 stall streak arm-epoch reset](research/W283-LAB/README.md) — HW+144/145 cleared with the arm epoch, watchdog re-counts after arm

- [W282 Continuous Idle Stream probe](research/W282-LAB/README.md) — default-off zero-delta keepalive probe + counter, receiver forwarding unverified

- [W281 gate skip reason buckets](research/W281-LAB/README.md) — lost gate beats partitioned by late close / late release / extreme late / other

- [Configurator 1.62 auto-recovery](research/CFG162-LAB/README.md) — wake/hot-plug restore + drift detection, W280 firmware unchanged, not hardware-verified

- [W280 audit-fix research](research/W280-LAB/README.md) — **W276–W279 adaptive mode: do not flash** (guard INVSTATE fault, fixed in W280)

- [W279 pool-space reclaim research](research/W279-LAB/README.md)

- [W278 PureSync-style shutter gate research](research/W278-LAB/README.md)

- [W277 pool-space reclaim research](research/W277-LAB/README.md)

- [W276 worker drain-merge research](research/W276-LAB/README.md)

- [W275 offline closure models](research/W275-LAB/README.md)

- [W274 research](research/W274-LAB/README.md)

- [W273 research](research/W273-LAB/README.md)

- [W272 guard threshold/lead research](research/W272-LAB/README.md)

- [W271 rescue-tail / vote / queue-merge research](research/W271-LAB/README.md)
- [W270 expired-compare rescue research](research/W270-LAB/README.md)
- [W269 deadline guard research](research/W269-LAB/README.md)
- [W240B hotfix research](research/W240B-LAB/README.md)
- [W240 research](research/W240-LAB/README.md)
- [Original 1.10 firmware research](research/DEEPSEEK-STOCK-LAB/v1.10/README.md)
- [Research directory](research/)

## Research directories

- [ARCH-RF-LAB](research/ARCH-RF-LAB/)
- [ARCH-WIRED-LAB](research/ARCH-WIRED-LAB/)
- [CTRL-QUALITY-LAB](research/CTRL-QUALITY-LAB/)
- [DEEPSEEK-FRAME-LAB](research/DEEPSEEK-FRAME-LAB/)
- [DEEPSEEK-KUNAI-LAB](research/DEEPSEEK-KUNAI-LAB/)
- [DEEPSEEK-STOCK-LAB](research/DEEPSEEK-STOCK-LAB/)
- [DOT-HARDWARE-SYNC-EVIDENCE](research/DOT-HARDWARE-SYNC-EVIDENCE/)
- [DOT-POST-DEEPSEEK-MOUSE](research/DOT-POST-DEEPSEEK-MOUSE/)
- [DOT-POST-DEEPSEEK-QUALITY](research/DOT-POST-DEEPSEEK-QUALITY/)
- [DOT-POST-DEEPSEEK-RECEIVER](research/DOT-POST-DEEPSEEK-RECEIVER/)
- [DOT-R39-CAPTURE-FRESHNESS](research/DOT-R39-CAPTURE-FRESHNESS/)
- [DOT-R41-COPY8-REGRESSION](research/DOT-R41-COPY8-REGRESSION/)
- [DOT-SAMPLE-REPORT-ATTRIBUTION](research/DOT-SAMPLE-REPORT-ATTRIBUTION/)
- [DOT-W206-ACTIVE-PROFILE-CHECK](research/DOT-W206-ACTIVE-PROFILE-CHECK/)
- [DOT-W206-FEEDBACK-INTEGRATION-EXPERIMENT](research/DOT-W206-FEEDBACK-INTEGRATION-EXPERIMENT/)
- [DOT-W206-HOST-CHECK](research/DOT-W206-HOST-CHECK/)
- [DOT-W206-INTEGRATION-CHECK](research/DOT-W206-INTEGRATION-CHECK/)
- [DOT-W206-QUEUE-LOSS-CHECK](research/DOT-W206-QUEUE-LOSS-CHECK/)
- [DOT-W206-R39-OFFLINE-GATE](research/DOT-W206-R39-OFFLINE-GATE/)
- [DOT-W206-R39-RELEASE-CHECK](research/DOT-W206-R39-RELEASE-CHECK/)
- [DOT-W210C-ACK-EARLY-REJECT-LAB](research/DOT-W210C-ACK-EARLY-REJECT-LAB/)
- [DOT-W210C-COPY8-LAB](research/DOT-W210C-COPY8-LAB/)
- [DOT-W210C-EARLY-PUBLISH-FAST0-LAB](research/DOT-W210C-EARLY-PUBLISH-FAST0-LAB/)
- [DOT-W210C-EARLY-PUBLISH-LAB](research/DOT-W210C-EARLY-PUBLISH-LAB/)
- [DOT-W210C-FAST0-COPY8-COMPACT-LAB](research/DOT-W210C-FAST0-COPY8-COMPACT-LAB/)
- [DOT-W210C-HOST-INTEGRATION](research/DOT-W210C-HOST-INTEGRATION/)
- [DOT-W210C-LINK-EVIDENCE](research/DOT-W210C-LINK-EVIDENCE/)
- [DOT-W240B-IRQ-20261230](research/DOT-W240B-IRQ-20261230/)
- [FLASH-MOTION-LAB](research/FLASH-MOTION-LAB/)
- [HY41-FRAME-LAB](research/HY41-FRAME-LAB/)
- [ORCUS-SOFTWARE-SYNC-HANDOFF](research/ORCUS-SOFTWARE-SYNC-HANDOFF/)
- [ORCUS-USABLE-FIRMWARE-RELEASE](research/ORCUS-USABLE-FIRMWARE-RELEASE/)
- [ORDINARY-INPUT-SERVICE-REFERENCE](research/ORDINARY-INPUT-SERVICE-REFERENCE/)
- [ORDINARY-REPORT-LAB](research/ORDINARY-REPORT-LAB/)
- [PUBLIC-USB-INPUT-ADAPTER-REFERENCE](research/PUBLIC-USB-INPUT-ADAPTER-REFERENCE/)
- [R28-LOCAL-PHASE-LAB](research/R28-LOCAL-PHASE-LAB/)
- [R30-USB-SERVICE-PHASE-LAB](research/R30-USB-SERVICE-PHASE-LAB/)
- [R31-USB-PAIR-LAB](research/R31-USB-PAIR-LAB/)
- [R38-SOF-LEASE-LAB](research/R38-SOF-LEASE-LAB/)
- [R39-AUTOTIN-OFFLINE-LAB](research/R39-AUTOTIN-OFFLINE-LAB/)
- [R40-LAB](research/R40-LAB/)
- [R41-LAB](research/R41-LAB/)
- [RECEIVER-BUFFER-LIFETIME-DETAIL](research/RECEIVER-BUFFER-LIFETIME-DETAIL/)
- [RECEIVER-LIFECYCLE-DETAIL](research/RECEIVER-LIFECYCLE-DETAIL/)
- [RECEIVER-RATE-MAP](research/RECEIVER-RATE-MAP/)
- [RECEIVER-RATE-TRANSITION-REFERENCE](research/RECEIVER-RATE-TRANSITION-REFERENCE/)
- [RECEIVER-SOFTWARE-SYNC-EVIDENCE](research/RECEIVER-SOFTWARE-SYNC-EVIDENCE/)
- [RECEIVER-SOURCE-DETAIL](research/RECEIVER-SOURCE-DETAIL/)
- [RECEIVER-VERSION-CHECK](research/RECEIVER-VERSION-CHECK/)
- [SENSORLOCK-REF-LAB](research/SENSORLOCK-REF-LAB/)
- [SINGLE-TIMER-SOFTWARE-SYNC-REFERENCE](research/SINGLE-TIMER-SOFTWARE-SYNC-REFERENCE/)
- [SOFTWARE-SAMPLE-DEADLINE-REFERENCE](research/SOFTWARE-SAMPLE-DEADLINE-REFERENCE/)
- [STOCK-AUX-HID-DETAIL](research/STOCK-AUX-HID-DETAIL/)
- [STOCK-AUX-PRODUCER-DETAIL](research/STOCK-AUX-PRODUCER-DETAIL/)
- [STOCK-BATTERY-STATUS-DETAIL](research/STOCK-BATTERY-STATUS-DETAIL/)
- [STOCK-BUTTON-RECOVERY-DETAIL](research/STOCK-BUTTON-RECOVERY-DETAIL/)
- [STOCK-BUTTON-TIMING-DETAIL](research/STOCK-BUTTON-TIMING-DETAIL/)
- [STOCK-FUNCTION-MAP-MASTER](research/STOCK-FUNCTION-MAP-MASTER/)
- [STOCK-FUNCTION-MAP-MASTER-V2](research/STOCK-FUNCTION-MAP-MASTER-V2/)
- [STOCK-FUNCTION-MAP-MASTER-V3](research/STOCK-FUNCTION-MAP-MASTER-V3/)
- [STOCK-FUNCTION-MAP-MASTER-V4](research/STOCK-FUNCTION-MAP-MASTER-V4/)
- [STOCK-FUNCTION-MAP-MASTER-V5](research/STOCK-FUNCTION-MAP-MASTER-V5/)
- [STOCK-FUNCTION-MAP-MOUSE](research/STOCK-FUNCTION-MAP-MOUSE/)
- [STOCK-FUNCTION-MAP-RECEIVER](research/STOCK-FUNCTION-MAP-RECEIVER/)
- [STOCK-FUNCTION-MAP-RECEIVER-APP](research/STOCK-FUNCTION-MAP-RECEIVER-APP/)
- [STOCK-FUNCTION-MAP-USB](research/STOCK-FUNCTION-MAP-USB/)
- [STOCK-IDLE-LIFECYCLE-DETAIL](research/STOCK-IDLE-LIFECYCLE-DETAIL/)
- [STOCK-IMAGE-COVERAGE](research/STOCK-IMAGE-COVERAGE/)
- [STOCK-LOD-SETTINGS-DETAIL](research/STOCK-LOD-SETTINGS-DETAIL/)
- [STOCK-MOTION-QUALITY-DETAIL](research/STOCK-MOTION-QUALITY-DETAIL/)
- [STOCK-MOUSE-FUNCTION-DETAIL](research/STOCK-MOUSE-FUNCTION-DETAIL/)
- [STOCK-ORDINARY-MODE-DETAIL](research/STOCK-ORDINARY-MODE-DETAIL/)
- [STOCK-ORDINARY-RTOS-PROVENANCE](research/STOCK-ORDINARY-RTOS-PROVENANCE/)
- [STOCK-ORDINARY-USB-PROVENANCE](research/STOCK-ORDINARY-USB-PROVENANCE/)
- [STOCK-PROFILE-DEFAULT-DETAIL](research/STOCK-PROFILE-DEFAULT-DETAIL/)
- [STOCK-PROFILE-SAVE-DETAIL](research/STOCK-PROFILE-SAVE-DETAIL/)
- [STOCK-SAMPLE-IDENTITY-DETAIL](research/STOCK-SAMPLE-IDENTITY-DETAIL/)
- [STOCK-USER-STATUS-DETAIL](research/STOCK-USER-STATUS-DETAIL/)
- [STOCK-WHEEL-FUNCTION-DETAIL](research/STOCK-WHEEL-FUNCTION-DETAIL/)
- [STOCK-WHEEL-IDLE-DETAIL](research/STOCK-WHEEL-IDLE-DETAIL/)
- [STOCK-WIRED-LIFECYCLE-DETAIL](research/STOCK-WIRED-LIFECYCLE-DETAIL/)
- [USB-LOGICAL-SWITCH](research/USB-LOGICAL-SWITCH/)
- [W100-SAME-TRANSACTION-TIMING-LAB](research/W100-SAME-TRANSACTION-TIMING-LAB/)
- [W101-STACK-HEADROOM-LAB](research/W101-STACK-HEADROOM-LAB/)
- [W102-ZERO-STACK-PREP-LAB](research/W102-ZERO-STACK-PREP-LAB/)
- [W103-START-BOUNDARY-LAB](research/W103-START-BOUNDARY-LAB/)
- [W104-LAB](research/W104-LAB/)
- [W105-LAB](research/W105-LAB/)
- [W106-LAB](research/W106-LAB/)
- [W107-LAB](research/W107-LAB/)
- [W108-LAB](research/W108-LAB/)
- [W109-LAB](research/W109-LAB/)
- [W111-LAB](research/W111-LAB/)
- [W112-LAB](research/W112-LAB/)
- [W113-LAB](research/W113-LAB/)
- [W114-LAB](research/W114-LAB/)
- [W115-LAB](research/W115-LAB/)
- [W116-LAB](research/W116-LAB/)
- [W117-LAB](research/W117-LAB/)
- [W118-LAB](research/W118-LAB/)
- [W119-LAB](research/W119-LAB/)
- [W120-LAB](research/W120-LAB/)
- [W121-LAB](research/W121-LAB/)
- [W122-LAB](research/W122-LAB/)
- [W123-LAB](research/W123-LAB/)
- [W124-LAB](research/W124-LAB/)
- [W125-LAB](research/W125-LAB/)
- [W126-LAB](research/W126-LAB/)
- [W127-LAB](research/W127-LAB/)
- [W128-LAB](research/W128-LAB/)
- [W129-LAB](research/W129-LAB/)
- [W130-LAB](research/W130-LAB/)
- [W131-LAB](research/W131-LAB/)
- [W132-LAB](research/W132-LAB/)
- [W133-LAB](research/W133-LAB/)
- [W134-LAB](research/W134-LAB/)
- [W135-LAB](research/W135-LAB/)
- [W136-LAB](research/W136-LAB/)
- [W137-LAB](research/W137-LAB/)
- [W138-LAB](research/W138-LAB/)
- [W139-LAB](research/W139-LAB/)
- [W140-LAB](research/W140-LAB/)
- [W141-LAB](research/W141-LAB/)
- [W142-LAB](research/W142-LAB/)
- [W143-LAB](research/W143-LAB/)
- [W144-LAB](research/W144-LAB/)
- [W145-LAB](research/W145-LAB/)
- [W146-LAB](research/W146-LAB/)
- [W147-LAB](research/W147-LAB/)
- [W148-LAB](research/W148-LAB/)
- [W149-LAB](research/W149-LAB/)
- [W150-LAB](research/W150-LAB/)
- [W151-LAB](research/W151-LAB/)
- [W152-LAB](research/W152-LAB/)
- [W153-LAB](research/W153-LAB/)
- [W154-LAB](research/W154-LAB/)
- [W155-LAB](research/W155-LAB/)
- [W156-LAB](research/W156-LAB/)
- [W157-LAB](research/W157-LAB/)
- [W158-LAB](research/W158-LAB/)
- [W159-LAB](research/W159-LAB/)
- [W16-NUIT-REFERENCE-R3](research/W16-NUIT-REFERENCE-R3/)
- [W16-SPI-ADAPTER-LAB](research/W16-SPI-ADAPTER-LAB/)
- [W16-WIRED-OFFLINE](research/W16-WIRED-OFFLINE/)
- [W16-WIRED-OFFLINE-R2](research/W16-WIRED-OFFLINE-R2/)
- [W160-LAB](research/W160-LAB/)
- [W161-LAB](research/W161-LAB/)
- [W162-LAB](research/W162-LAB/)
- [W163-LAB](research/W163-LAB/)
- [W164-LAB](research/W164-LAB/)
- [W165-LAB](research/W165-LAB/)
- [W166-LAB](research/W166-LAB/)
- [W167-LAB](research/W167-LAB/)
- [W168-LAB](research/W168-LAB/)
- [W169-LAB](research/W169-LAB/)
- [W170-LAB](research/W170-LAB/)
- [W171-LAB](research/W171-LAB/)
- [W172-LAB](research/W172-LAB/)
- [W173-LAB](research/W173-LAB/)
- [W174-LAB](research/W174-LAB/)
- [W175-LAB](research/W175-LAB/)
- [W176-LAB](research/W176-LAB/)
- [W177-LAB](research/W177-LAB/)
- [W178-LAB](research/W178-LAB/)
- [W179-LAB](research/W179-LAB/)
- [W18-R16](research/W18-R16/)
- [W180-LAB](research/W180-LAB/)
- [W181-LAB](research/W181-LAB/)
- [W182-LAB](research/W182-LAB/)
- [W183-LAB](research/W183-LAB/)
- [W184-LAB](research/W184-LAB/)
- [W185-LAB](research/W185-LAB/)
- [W186-LAB](research/W186-LAB/)
- [W187-LAB](research/W187-LAB/)
- [W188-LAB](research/W188-LAB/)
- [W189-LAB](research/W189-LAB/)
- [W19-R17](research/W19-R17/)
- [W190-LAB](research/W190-LAB/)
- [W191-LAB](research/W191-LAB/)
- [W192-LAB](research/W192-LAB/)
- [W193-LAB](research/W193-LAB/)
- [W194-LAB](research/W194-LAB/)
- [W195-LAB](research/W195-LAB/)
- [W196-LAB](research/W196-LAB/)
- [W197-LAB](research/W197-LAB/)
- [W198-LAB](research/W198-LAB/)
- [W199-LAB](research/W199-LAB/)
- [W20-R18](research/W20-R18/)
- [W200-LAB](research/W200-LAB/)
- [W201-LAB](research/W201-LAB/)
- [W202-LAB](research/W202-LAB/)
- [W203-LAB](research/W203-LAB/)
- [W204-LAB](research/W204-LAB/)
- [W205-LAB](research/W205-LAB/)
- [W206-LAB](research/W206-LAB/)
- [W207-R39-LAB](research/W207-R39-LAB/)
- [W208-LAB](research/W208-LAB/)
- [W209-LAB](research/W209-LAB/)
- [W21-R19](research/W21-R19/)
- [W210-LAB](research/W210-LAB/)
- [W210B-LAB](research/W210B-LAB/)
- [W210C-LAB](research/W210C-LAB/)
- [W211-R41-LAB](research/W211-R41-LAB/)
- [W212-R41-LAB](research/W212-R41-LAB/)
- [W213-DIAG-LAB](research/W213-DIAG-LAB/)
- [W214-LAB](research/W214-LAB/)
- [W215-LAB](research/W215-LAB/)
- [W216-LAB](research/W216-LAB/)
- [W217-LAB](research/W217-LAB/)
- [W218-LAB](research/W218-LAB/)
- [W219-LAB](research/W219-LAB/)
- [W22-R20](research/W22-R20/)
- [W220-LAB](research/W220-LAB/)
- [W221-LAB](research/W221-LAB/)
- [W222-LAB](research/W222-LAB/)
- [W223-LAB](research/W223-LAB/)
- [W225-LAB](research/W225-LAB/)
- [W229-LAB](research/W229-LAB/)
- [W23-R21](research/W23-R21/)
- [W230-LAB](research/W230-LAB/)
- [W233S-SYNC-LAB](research/W233S-SYNC-LAB/)
- [W234-FRAME-LAB](research/W234-FRAME-LAB/)
- [W234C-SYNC-LAB](research/W234C-SYNC-LAB/)
- [W234D-SYNC-HOLD-LAB](research/W234D-SYNC-HOLD-LAB/)
- [W234E-GATE-TRAIN-LAB](research/W234E-GATE-TRAIN-LAB/)
- [W234F-PAUSE-READ-LAB](research/W234F-PAUSE-READ-LAB/)
- [W234G-CYCLE-READ-LAB](research/W234G-CYCLE-READ-LAB/)
- [W235-LAB](research/W235-LAB/)
- [W236-LAB](research/W236-LAB/)
- [W237-LAB](research/W237-LAB/)
- [W238-LAB](research/W238-LAB/)
- [W239-LAB](research/W239-LAB/)
- [W24-R22](research/W24-R22/)
- [W240-LAB](research/W240-LAB/)
- [W240B-LAB](research/W240B-LAB/)
- [W241-LAB](research/W241-LAB/)
- [W242-LAB](research/W242-LAB/)
- [W243-LAB](research/W243-LAB/)
- [W244-LAB](research/W244-LAB/)
- [W245-LAB](research/W245-LAB/)
- [W246-LAB](research/W246-LAB/)
- [W247-LAB](research/W247-LAB/)
- [W248-LAB](research/W248-LAB/)
- [W250-LAB](research/W250-LAB/)
- [W251-LAB](research/W251-LAB/)
- [W252-LAB](research/W252-LAB/)
- [W253-LAB](research/W253-LAB/)
- [W254-LAB](research/W254-LAB/)
- [W255-LAB](research/W255-LAB/)
- [W256-LAB](research/W256-LAB/)
- [W257-LAB](research/W257-LAB/)
- [W258-LAB](research/W258-LAB/)
- [W259-LAB](research/W259-LAB/)
- [W260-LAB](research/W260-LAB/)
- [W261-LAB](research/W261-LAB/)
- [W262-LAB](research/W262-LAB/)
- [W263-LAB](research/W263-LAB/)
- [W264-LAB](research/W264-LAB/)
- [W265-LAB](research/W265-LAB/)
- [W266-LAB](research/W266-LAB/)
- [W267-LAB](research/W267-LAB/)
- [W268-LAB](research/W268-LAB/)
- [W269-LAB](research/W269-LAB/)
- [W270-LAB](research/W270-LAB/)
- [W271-LAB](research/W271-LAB/)
- [W272-LAB](research/W272-LAB/)
- [W273-LAB](research/W273-LAB/)
- [W274-LAB](research/W274-LAB/)
- [W275-LAB](research/W275-LAB/)
- [W25-R23](research/W25-R23/)
- [W26-R24](research/W26-R24/)
- [W27-R24](research/W27-R24/)
- [W28-R24](research/W28-R24/)
- [W29-R24](research/W29-R24/)
- [W30-R24](research/W30-R24/)
- [W30-R25](research/W30-R25/)
- [W31-R25](research/W31-R25/)
- [W32-R25](research/W32-R25/)
- [W33-R25](research/W33-R25/)
- [W33-R26](research/W33-R26/)
- [W34-R26](research/W34-R26/)
- [W34-R27](research/W34-R27/)
- [W35-R27](research/W35-R27/)
- [W36-R27](research/W36-R27/)
- [W37-R27](research/W37-R27/)
- [W38-R27](research/W38-R27/)
- [W39-R27](research/W39-R27/)
- [W40-R27](research/W40-R27/)
- [W41-R27](research/W41-R27/)
- [W42-R27](research/W42-R27/)
- [W43-R27](research/W43-R27/)
- [W44-R27](research/W44-R27/)
- [W45-R27](research/W45-R27/)
- [W46-R27](research/W46-R27/)
- [W47-R27](research/W47-R27/)
- [W48-PROBE-LAB](research/W48-PROBE-LAB/)
- [W48-R27](research/W48-R27/)
- [W49-R27](research/W49-R27/)
- [W49-U-LIFECYCLE-LAB](research/W49-U-LIFECYCLE-LAB/)
- [W50-R27](research/W50-R27/)
- [W51-R27](research/W51-R27/)
- [W52-R27](research/W52-R27/)
- [W53-R27](research/W53-R27/)
- [W54-R27](research/W54-R27/)
- [W55-R27](research/W55-R27/)
- [W56-R27](research/W56-R27/)
- [W57-QUEUE-LAB](research/W57-QUEUE-LAB/)
- [W58-PACKED-QUEUE-LAB](research/W58-PACKED-QUEUE-LAB/)
- [W59-QUEUE-TAIL-LAB](research/W59-QUEUE-TAIL-LAB/)
- [W60-RING-BOUNDS-LAB](research/W60-RING-BOUNDS-LAB/)
- [W61-RING-READ-LAB](research/W61-RING-READ-LAB/)
- [W62-MOTION-SNAPSHOT-LAB](research/W62-MOTION-SNAPSHOT-LAB/)
- [W63-CAPTURE-FOLLOWUP](research/W63-CAPTURE-FOLLOWUP/)
- [W63-GRTC-READONLY](research/W63-GRTC-READONLY/)
- [W63-V3-DPLL-LAB](research/W63-V3-DPLL-LAB/)
- [W64-CH3](research/W64-CH3/)
- [W64-READONLY](research/W64-READONLY/)
- [W64-WIRED](research/W64-WIRED/)
- [W65-PASSIVE](research/W65-PASSIVE/)
- [W66-SPI-END-LAB](research/W66-SPI-END-LAB/)
- [W67-MOTION-BURST-LAB](research/W67-MOTION-BURST-LAB/)
- [W68-MOTION-PERIOD-LAB](research/W68-MOTION-PERIOD-LAB/)
- [W69-SOF-PHASE-LAB](research/W69-SOF-PHASE-LAB/)
- [W70-TIMER-SPI-LAB](research/W70-TIMER-SPI-LAB/)
- [W71-WIRED-PLL-LAB](research/W71-WIRED-PLL-LAB/)
- [W72-PLL-SPI-VERIFY-LAB](research/W72-PLL-SPI-VERIFY-LAB/)
- [W73-PHASE-TUNING-LAB](research/W73-PHASE-TUNING-LAB/)
- [W74-LONG-LEASE-LAB](research/W74-LONG-LEASE-LAB/)
- [W75-R27-WIRELESS-AUDIT](research/W75-R27-WIRELESS-AUDIT/)
- [W76-R29-WIRELESS-PLL-LAB](research/W76-R29-WIRELESS-PLL-LAB/)
- [W77-PASSIVE-ACK-LAB](research/W77-PASSIVE-ACK-LAB/)
- [W78-NATIVE-BOUNDARY-LAB](research/W78-NATIVE-BOUNDARY-LAB/)
- [W79-QUEUE-DIAGNOSTIC-LAB](research/W79-QUEUE-DIAGNOSTIC-LAB/)
- [W80-PHASE-OBS-LAB](research/W80-PHASE-OBS-LAB/)
- [W81-R31-FAST-DIAG-LAB](research/W81-R31-FAST-DIAG-LAB/)
- [W82-R32-GAP-LAB](research/W82-R32-GAP-LAB/)
- [W83-R33-EPOCH-LAB](research/W83-R33-EPOCH-LAB/)
- [W84-R34-DUAL-LAB](research/W84-R34-DUAL-LAB/)
- [W85-R35-BIDI-LAB](research/W85-R35-BIDI-LAB/)
- [W86-R36-STREAM-LAB](research/W86-R36-STREAM-LAB/)
- [W87-PURESYNC-EVIDENCE-REVIEW](research/W87-PURESYNC-EVIDENCE-REVIEW/)
- [W87-R37-DOT-REVIEWED](research/W87-R37-DOT-REVIEWED/)
- [W87-R37-GATE-LAB](research/W87-R37-GATE-LAB/)
- [W88-DISPLACEMENT-EVIDENCE-LAB](research/W88-DISPLACEMENT-EVIDENCE-LAB/)
- [W88-R37-BOUNDED-HOST-LAB](research/W88-R37-BOUNDED-HOST-LAB/)
- [W88-R38-LEASE-LAB](research/W88-R38-LEASE-LAB/)
- [W88-RF-FASTPATH-LAB](research/W88-RF-FASTPATH-LAB/)
- [W89-PURESYNC-GATE-WINDOW-LAB](research/W89-PURESYNC-GATE-WINDOW-LAB/)
- [W90-MOTION-PREBURST-LAB](research/W90-MOTION-PREBURST-LAB/)
- [W91-PROBE-PREBURST-TRIPLET-LAB](research/W91-PROBE-PREBURST-TRIPLET-LAB/)
- [W92-ABBA-GATE-LAB](research/W92-ABBA-GATE-LAB/)
- [W92-FAULT-ALIAS-LAB](research/W92-FAULT-ALIAS-LAB/)
- [W93-A-STAGE-ALIAS-LAB](research/W93-A-STAGE-ALIAS-LAB/)
- [W93-FIRST-FAULT-LAB](research/W93-FIRST-FAULT-LAB/)
- [W94-A-EXIT-ORIGIN-LAB](research/W94-A-EXIT-ORIGIN-LAB/)
- [W95-SIGNED-A-DELTA-LAB](research/W95-SIGNED-A-DELTA-LAB/)
- [W96-A-PRETRIGGER-LAB](research/W96-A-PRETRIGGER-LAB/)
- [W97-A-DUAL-GUARD-TRACE-LAB](research/W97-A-DUAL-GUARD-TRACE-LAB/)
- [W98-A-SPLIT-PREFLIGHT-LAB](research/W98-A-SPLIT-PREFLIGHT-LAB/)
- [W99-PASSIVE-REARM-LAB](research/W99-PASSIVE-REARM-LAB/)
- [WHEEL-IDLE-OWNER-REFERENCE](research/WHEEL-IDLE-OWNER-REFERENCE/)

## Sensor and register measurement evidence

- [Measurement archive, original register tables and SHA-256 manifest](research/MEASURED-EVIDENCE-ARCHIVE/README.md)
- [Original measurement traces](measurements/)
