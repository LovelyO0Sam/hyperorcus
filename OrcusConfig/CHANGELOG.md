# ORCUS ZERO 变更记录

## AUDIT514 mixed walk upgrade-preempt combo 4 (no firmware change)

- 600x650 walk upgrade preemption stacked exact.

## AUDIT513 historical rebuild (no firmware change)

- 21 generations byte-identical.

## AUDIT512 probe round 19 pure audit (no firmware change)

- No silent mis-encoding; W293 hash unchanged.

## AUDIT511 stage summary 16 (no firmware change)

- AUDIT505-510 + CFG193 summary; W293/1.93/33B-8B.

## AUDIT510 regression sweep 11 (no firmware change)

- AUDIT505/507/508/509 + CFG193 rerun 5/5 PASS.

## AUDIT509 pool/doc census 10 (no firmware change)

- Pool 33B/8B exact, no reclaim; AUDIT363-508 + CFG184-193 docs complete.

## CFG193 strict R1 preset parse (configurator 1.93)

- Exactly 8 lines, canonical unsigned ints; tampered preset cannot replay unsaved parameters.

## AUDIT508 long-run downgrade-preempt simulation 3 (no firmware change)

- 64x60000 ops downgrade-preempt combo stacked exact.

## AUDIT507 mixed walk downgrade-preempt combo 3 (no firmware change)

- 550x600 walk downgrade preemption stacked exact.

## AUDIT506 historical rebuild (no firmware change)

- 21 generations byte-identical.

## AUDIT505 probe round 18 pure audit (no firmware change)

- ~230 forms, no silent mis-encoding; IT 4-pattern exact; W293 hash unchanged.

## AUDIT504 stage summary 15 (no firmware change)

- AUDIT498-503 + CFG192 summary; W293/1.92/33B-8B.

## AUDIT503 regression sweep 10 (no firmware change)

- AUDIT498/500/501/502 + CFG192 rerun 5/5 PASS.

## AUDIT502 pool/doc census 9 (no firmware change)

- Pool 33B/8B exact, no reclaim; AUDIT363-501 + CFG184-192 docs complete.

## CFG192 strict auto-options parse (configurator 1.92)

- enabled/driftAuto exactly once 0/1 or both off; truncated/tampered options cannot enable auto-restore.

## AUDIT501 long-run upgrade-preempt simulation 3 (no firmware change)

- 56x55000 ops upgrade-preempt combo stacked exact.

## AUDIT500 mixed walk upgrade-preempt combo 3 (no firmware change)

- 500x550 walk, cfg upgrade preemption, cfg-branch downgrade, merge/barrier producer, stacked exact.

## AUDIT499 historical rebuild under AUDIT498 guard (no firmware change)

- 21 generations byte-identical under AUDIT498 guard.

## AUDIT498 nul/end/section/org/s-dup guard (no firmware change)

- Probe round 17: NUL truncation, .end code drop, .data/.rodata/.org/.app-file, s-register duplicate lists, vldm/vstm pc base rejected; W293 hash unchanged.

## AUDIT497 stage summary 14 (no firmware change)

- AUDIT491-496 + CFG191 summary; W293/1.91.

## AUDIT496 regression sweep 9 (no firmware change)

- AUDIT491/493/494/495 + CFG191 rerun 5/5 PASS.

## AUDIT495 pool reclaim re-eval + doc/index census 8 (no firmware change)

- Fragments 33B/8B exact, tail-share not worth it; AUDIT363-494 docs complete; CFG191 test key regex fixed.

## CFG191 configurator 1.91 strict desired-file parse (no firmware change)

- DesiredConfig.Parse requires 16 keys exactly once, bool 0/1, known polling; truncated/duplicate desired file refused; v191 ps1 + build entry.

## AUDIT494 long-run downgrade-preempt simulation 2 (no firmware change)

- 48x50000 ops downgrade-preempt combo stacked exact.

## AUDIT493 mixed walk downgrade-preempt combo 2 (no firmware change)

- 450x500 walk, cfg deep-downgrade preemption, cfg-branch shallow upgrade, barrier/lift producer, stacked exact.

## AUDIT492 historical rebuild under AUDIT491 guard (no firmware change)

- 21 generations byte-identical under AUDIT491 guard.

## AUDIT491 coproc2/cps-mode/alias-range/symbol-adr guard (no firmware change)

- Probe round 16: coproc2 forms, cps #mode, sel/vmov pc/sp, non-ASCII crash, alias-range dup/base-in-list, stm list crash, adr symbol far wrap, >1MiB output rejected; W293 hash unchanged.

## AUDIT490 stage summary 13 (no firmware change)

- AUDIT484-489 + CFG190 summary; W293/1.90.

## AUDIT489 regression sweep 8 (no firmware change)

- AUDIT484/486/487/488 + CFG190 rerun 5/5 PASS.

## AUDIT488 pool reclaim re-eval + doc/index census 7 (no firmware change)

- Fragments 33B/8B exact, tail-share not worth it; AUDIT363-487 docs complete.

## CFG190 configurator 1.90 central SensorArm refusal (no firmware change)

- SensorArm itself refuses W261/W273-W276 before Diag(10); disarm unchanged; v190 ps1 + build entry.

## AUDIT487 long-run upgrade-preempt simulation 2 (no firmware change)

- 40x45000 ops upgrade-preempt combo stacked exact.

## AUDIT486 mixed walk upgrade-preempt combo 2 (no firmware change)

- 400x450 walk, cfg shallow-upgrade preemption, cfg-branch deep downgrade, merge/lift producer, stacked exact.

## AUDIT485 historical rebuild under AUDIT484 guard (no firmware change)

- 21 generations byte-identical; cbz/cbnz target verification strict-gated like AUDIT301 (W280-W292 shipped truncation rebuilds unchanged).

## AUDIT484 branch-label/ldrsb-pld-vldr/quad/value guard (no firmware change)

- Probe round 15: branch label/symbol far wrap, ldrsb/sh/pld/pli/vldr/ldrd far label, strd/vstr label, .quad/.8byte hang/wrap, .value label, rfe/srs suffix, f-double, cbz dot/next, shift/div expr wrap, macro/if/rept branch, zero-byte source rejected/verified; W293 hash unchanged.

## AUDIT483 stage summary 12 (no firmware change)

- AUDIT477-482 + CFG189 summary; W293/1.89.

## AUDIT482 regression sweep 7 (no firmware change)

- AUDIT477/479/480/481 + CFG189 rerun 5/5 PASS.

## AUDIT481 pool reclaim re-eval + doc/index census 6 (no firmware change)

- Fragments 33B/8B exact, tail-share not worth it; AUDIT363-480 docs complete.

## CFG189 configurator 1.89 restore-axis arm refusal (no firmware change)

- Full arm-path census; RestoreR1Axis refuses re-arming W261/W273-W276; ps1 names fixed + v189.

## AUDIT480 long-run downgrade-preempt simulation (no firmware change)

- 32x40000 ops downgrade-preempt combo stacked exact.

## AUDIT479 mixed walk downgrade-preempt combo (no firmware change)

- 350x400 walk, cfg deep-downgrade preemption, barrier-biased producer, stacked exact.

## AUDIT478 historical rebuild under AUDIT477 guard (no firmware change)

- 21 generations byte-identical under AUDIT477 guard.

## AUDIT477 comment/dotted-label/cond-adr/far-pool guard (no firmware change)

- Probe round 14: trailing-comment/dotted/paren/cond label, =label far pool, branch-expr, comparison-expr, hex-fill, altmacro forms rejected; W293 hash unchanged.

## AUDIT476 stage summary 11 (no firmware change)

- AUDIT470-475 + CFG188 summary; W293/1.88.

## AUDIT475 regression sweep 6 (no firmware change)

- AUDIT470/472/473/474 + CFG188 rerun 5/5 PASS.

## AUDIT474 pool reclaim re-eval + doc/index census 5 (no firmware change)

- Fragments 33B/8B exact, tail-share not worth it; AUDIT363-473 docs complete.

## CFG188 configurator 1.88 manual-arm refusal + v187/v188 ps1 (no firmware change)

- ApplyAll refuses arming W261/W273-W276; test_r1_v187/v188.ps1 added.

## AUDIT473 long-run upgrade simulation (no firmware change)

- 24x30000 ops upgrade combo stacked exact.

## AUDIT472 mixed walk upgrade combo (no firmware change)

- 300x350 walk, cfg rate-upgrade preemption, deeper downgrade, stacked exact.

## AUDIT471 historical rebuild under AUDIT470 guard (no firmware change)

- 21 generations byte-identical under AUDIT470 guard.

## AUDIT470 dollar-label/alias-reg/bitfield-expr guard (no firmware change)

- assemble() rejects $ label-reference, adr ip/fp/sl, pop {r13}, ubfx hex/expr, post-index expr, float-like imm forms; W293 hash unchanged.

## AUDIT469 stage summary 10 (no firmware change)

- AUDIT463-468 + CFG187 summary; W293/1.87.

## AUDIT468 regression sweep 5 (no firmware change)

- AUDIT463/465/466/467 + CFG187 rerun 5/5 PASS.

## AUDIT467 pool reclaim re-eval + doc/index census 4 (no firmware change)

- Fragments 33B/8B exact, tail-share not worth it; AUDIT363-466 docs complete.

## CFG187 configurator 1.87 W261 warning + auto-restore refusal (no firmware change)

- W261 hang warning in gate/continuous too; Fault261 refuses re-arm auto-restore.

## AUDIT466 long-run stacked simulation (no firmware change)

- 16x25000 ops stacked preemption/lift/saturation/downgrade exact.

## AUDIT465 mixed walk larger + stacked combo (no firmware change)

- 250x300 walk, lift-biased producer preemption at saturation, cfg downgrade preemption, exact.

## AUDIT464 historical rebuild under AUDIT463 guard (no firmware change)

- 21 generations byte-identical under AUDIT463 guard.

## AUDIT463 dot-label/dot-n/IT-cond/macro-arg guard (no firmware change)

- assemble() rejects .L/$ label bypass, .n/IT-cond forms, space/plus/paren imm wrap, macro-arg/equiv/inst/p2align/cpu-arch-fpu forms, pop-sp/long-mul UNPREDICTABLE; W293 hash unchanged.

## AUDIT462 stage summary 9 (no firmware change)

- AUDIT456-461 + CFG186 summary; W293/1.86.

## AUDIT461 regression sweep 4 (no firmware change)

- AUDIT456/458/459/460 + CFG186 rerun 5/5 PASS.

## AUDIT460 pool reclaim re-eval + doc/index census 3 (no firmware change)

- Fragments 33B/8B exact, tail-share not worth it; AUDIT363-459 docs complete.

## CFG186 configurator 1.86 R1Name future schema + adaptive warning (no firmware change)

- Future schema naming from W293 anchor; W273/W274/W276 warning in adaptive branch too.

## AUDIT459 nested advance reachability offline re-proof (no firmware change)

- Branch/pointer/NVIC census: nested advance unreachable in image; stock priorities hardware-record.

## AUDIT458 mixed walk + interrupt preemption injection (no firmware change)

- 150x200 walk, advance/producer/cfg preemption exact (1677/971/295 hits).

## AUDIT457 historical rebuild under AUDIT456 guard (no firmware change)

- 21 generations byte-identical under AUDIT456 guard.

## AUDIT456 label-prefix/0b/=expr/alias/A-profile guard (no firmware change)

- assemble() rejects guard-bypass syntax, 0b/=expr wrap, alias/UNPREDICTABLE/A-profile forms; W293 hash unchanged.

## AUDIT455 stage summary 8 (no firmware change)

- AUDIT447-454 + CFG185 summary; W293/1.85.

## AUDIT454 historical rebuild under AUDIT453 guard (no firmware change)

- 21 generations byte-identical under AUDIT453 guard.

## AUDIT453 immediate-expression/label-offset guard (no firmware change)

- assemble() evaluates imm expressions, rejects label+offset forms; W293 hash unchanged.

## AUDIT452 regression sweep 3 (no firmware change)

- AUDIT447/449/450/451 + CFG185 rerun 5/5 PASS.

## AUDIT451 pool reclaim re-eval + doc/index census 2 (no firmware change)

- Fragments 33B/8B exact, tail-share not worth it; AUDIT363-450 docs complete.

## CFG185 configurator 1.85 W276-W279 note dead-branch fix (no firmware change)

- Warning prefix group; W276-W279 descriptions reachable, upgrade targets preserved.

## AUDIT450 interrupt interleave all phases + nested census (no firmware change)

- Producer/cfg interrupts exact at 1240 boundaries; nested tear censused, ISR-side callers only.

## AUDIT449 expanded mixed walk mode1/phase variant (no firmware change)

- 300x300 drift/late/mode/lift/downgrade/saturation exact.

## AUDIT448 historical rebuild under AUDIT447 guard (no firmware change)

- 21 generations byte-identical under AUDIT447 guard.

## AUDIT447 space-fill/balignw/float/shift0/symbol-expr guard (no firmware change)

- assemble() rejects fill-truncate/float-overflow/location/shift0/symbol-wrap/writeback forms; W293 hash unchanged.

## AUDIT446 stage summary 7 (no firmware change)

- AUDIT441-445 summary; W293/1.84.

## AUDIT445 regression sweep 2 (no firmware change)

- AUDIT441/443/444 rerun 3/3 PASS.

## AUDIT444 expanded mixed walk latch/token variant (no firmware change)

- 250x240 drift/late/mode/lift/downgrade/saturation exact.

## AUDIT443 DeliverySummary gate boundaries (no firmware change)

- Seconds/mode/config/counter edges and wrap exact.

## AUDIT442 historical rebuild under AUDIT441 guard (no firmware change)

- 21 generations byte-identical under AUDIT441 guard.

## AUDIT441 symbol-value/rept/err/section guard (no firmware change)

- assemble() rejects symbol truncation/rept/err/section forms; W293 hash unchanged.

## AUDIT440 stage summary 6 (no firmware change)

- AUDIT431-439 + CFG184 summary; W293/1.84.

## AUDIT439 regression sweep (no firmware change)

- AUDIT431/433/434/436/437 + CFG184 rerun 6/6 PASS.

## AUDIT438 historical rebuild under AUDIT437 guard (no firmware change)

- 21 generations byte-identical under AUDIT437 guard.

## AUDIT437 text/incbin/leb128/octal/align-fill guard (no firmware change)

- assemble() rejects crash/vanish/octal/truncate forms; W293 hash unchanged.

## AUDIT436 pool reclaim re-eval + doc/index census (no firmware change)

- Fragments 33B/8B exact, tail-share not worth it; AUDIT363-435 docs complete.

## CFG184 configurator 1.84 stale upgrade targets (no firmware change)

- 18 upgrade phrases W277/W280/W286/W288/W291 -> W293; do-not-flash preserved.

## AUDIT435 configurator full-surface census (no firmware change)

- AutoRecovery boundaries/fuzz, rejection union exact; 18 stale upgrade targets censused for CFG184.

## AUDIT434 interrupt interleave x DMA boundary (no firmware change)

- Producer/cfg interrupts exact at 386 boundaries; nested-advance tear censused, ISR-side callers only.

## AUDIT433 expanded mixed walk lift/downgrade/saturation (no firmware change)

- 200x200 drift/late/mode/lift/downgrade/saturation exact PASS.

## AUDIT432 historical rebuild under AUDIT431 guard (test only)

- 21 generations byte-identical under AUDIT431 guard.

## AUDIT431 arm/2byte/quad/count/expr guard (toolchain)

- assemble() rejects arm-mode/2byte/quad-label/negative-count/data-expr forms; W293 hash unchanged.

## AUDIT430 stage summary 5 (docs only)

- AUDIT416-429 summary; W293/1.83 unchanged.

## AUDIT429 historical rebuild under AUDIT428 guard (test only)

- 21 generations byte-identical under AUDIT428 guard.

## AUDIT428 swp/lower16/data-label guard (toolchain)

- assemble() rejects swp/lower16/data-label zero forms; W293 hash unchanged.

## AUDIT427 regression sweep (test only)

- AUDIT416/418/420/423/425 rerun 5/5 PASS.

## AUDIT426 historical rebuild under AUDIT425 guard (test only)

- 21 generations byte-identical under AUDIT425 guard.

## AUDIT425 adr/ldr label truncation guard (toolchain)

- assemble() verifies adr/ldr label targets; W293 hash unchanged.

## AUDIT424 cold/warm boot sequence (test only)

- Repeated hw_init with residual state exact PASS.

## AUDIT423 counter saturation combination (test only)

- Saturating/wrapping counters interleaved, no cross-talk PASS.

## AUDIT422 long-run mixed simulation (test only)

- 200 walks x 200 mixed drift/late/mode ops exact PASS.

## AUDIT421 historical rebuild under AUDIT420 guard (test only)

- 21 generations byte-identical under AUDIT420 guard.

## AUDIT420 numeric adr/add-pc truncation guard (toolchain)

- assemble() rejects numeric adr/add-pc wrap forms; W293 hash unchanged.

## AUDIT419 configurator sampling-parse expansion (test only)

- EndError/buckets/legacy-sanitize exhaustive mirrors PASS.

## AUDIT418 DMA descriptor invariants/write order (test only)

- 256 exhaustive cases, exact write order + invariants PASS.

## AUDIT417 XY ring integrated walk (test only)

- 800 walks x 60 interleaved put/get ops exact vs model PASS.

## AUDIT416 hw_advance sequence walk (test only)

- 500 walks x 64 chained advances exact vs model PASS.

## AUDIT415 stage summary 4 (docs only)

- AUDIT401-414 summary; W293/1.83 unchanged.

## AUDIT414 cfg_set8 stateful walk (test only)

- 1000 walks x 50 ops vs model PASS.

## AUDIT413 regression sweep (test only)

- AUDIT363/366/371/375/377/381 rerun 6/6 PASS.

## AUDIT412 documentation/index census (test only)

- AUDIT363+ complete, CRLF index PASS.

## AUDIT411 queue random walk (test only)

- 1000 walks x 50 ops vs model PASS.

## AUDIT410 assembler probe round 2 (test only)

- No new silent truncation found PASS.

## AUDIT409 historical rebuild rerun (test only)

- 21 generations byte-identical under AUDIT408 guard.

## AUDIT408 post-index truncation guard (toolchain)

- assemble() rejects post-index offsets outside -255..255.

## AUDIT407 literal-pool census (test only)

- 122 literals classified, no wild pointers PASS.

## AUDIT406 stack-frame census (test only)

- Max frame 40B, sp adjusts bounded PASS.

## AUDIT405 sampling/AutoRecovery consistency (test only)

- Delta math/guards/constants PASS.

## AUDIT404 allocation/branch census (test only)

- Reserve overlaps only; 455 targets in flash PASS.

## AUDIT403 build reproducibility/HEX validity (test only)

- Two strict builds identical, HEX valid PASS.

## AUDIT402 write_delta interpreter exact differential (test only)

- 5000 interpretations vs model PASS.

## AUDIT401 small-stub exact differentials (test only)

- block/clear/boot/pend418/kick PASS.

## AUDIT400 stage summary 3 (docs only)

- AUDIT383-399 summary; W293/1.83 unchanged.

## AUDIT399 hw_sync_enter exact differential (test only)

- 12000 invocations, failure injection PASS.

## AUDIT398 hw_arm_a gate/fault exact differential (test only)

- 8000 mutated environments vs model PASS.

## AUDIT397 hw_arm_b final-state exact differential (test only)

- 3000 final states vs model PASS.

## AUDIT396 hw_init cold-boot exact differential (test only)

- 5000 invocations vs model PASS.

## AUDIT395 hw_sensor_reinit exact differential (test only)

- 10000 invocations vs model PASS.

## AUDIT394 hw_stop_a/b exact differentials (test only)

- 10000 invocations vs model PASS.

## AUDIT393 quiesce/stop exact differentials (test only)

- 7000 invocations vs model PASS.

## AUDIT392 snapshot_words/stamp210 exact differentials (test only)

- 15000 invocations vs model PASS.

## AUDIT391 axis253/rf_sum253 exact differentials (test only)

- 30000 invocations vs model PASS.

## AUDIT390 legacy_load/save exact differential (test only)

- 25000 records vs model PASS.

## AUDIT389 legacy_apply exact differential (test only)

- 20000 invocations, failure injection PASS.

## AUDIT388 configurator consistency expansion (test only)

- PackR1/ParseR1/probe/version checks PASS.

## AUDIT387 hw_arm_a2 exact differential (test only)

- 5000 invocations vs model PASS.

## AUDIT386 hw_start gate sequence (test only)

- 20000 sequences exact PASS.

## AUDIT385 pool reclaim re-evaluation (test only)

- 23 wide-insn candidates all justified, no reclaim.

## AUDIT384 historical rebuild rerun (test only)

- 21 generations byte-identical under new guards.

## AUDIT383 immediate truncation guards (test only)

- assemble() rejects >32-bit imm, ubfx/sbfx overflow.

## AUDIT382 overnight stage summary 2 (docs)

- W293 + driver 1.83, audits 363-381 exact PASS.

## AUDIT381 hw_deferred exact differential (test only)

- 20000 invocations vs model PASS.

## AUDIT380 producer/consumer preemption census (test only)

- Anomalies unreachable under primask guard PASS.

## AUDIT379 motion_hard write sequence (test only)

- 2000 sequences exact order+values PASS.

## AUDIT378 motion_completion differential (test only)

- 30000 invocations vs model PASS.

## AUDIT377 motion_watch exact differential (test only)

- 30000 invocations vs model PASS.

## AUDIT376 dispatcher exact reply (test only)

- 1042 cases, real reply tails, packet exact PASS.

## AUDIT375 dispatch gate differential (test only)

- 20000 invocations vs model PASS.

## AUDIT374 putXY sequential producer (test only)

- 22936 puts, 3000 rings exact PASS.

## AUDIT373 getXY sequential drain (test only)

- 12757 pops, 3000 rings to empty PASS.

## AUDIT372 hw_realign exact differential (test only)

- 30000 invocations vs model PASS.

## AUDIT371 control242 exact differential (test only)

- 40000 invocations vs model PASS.

## AUDIT370 hw_isr_p3 exact differential (test only)

- 30000 invocations vs model PASS.

## AUDIT369 hw_wrap exact differential (test only)

- 30000 invocations vs model PASS, exit r6 exact.

## AUDIT368 NEXT exact differential (test only)

- 30000 NEXT invocations via END path PASS.

## AUDIT367 guard exact differential (test only)

- 35000 deadline290 invocations vs model PASS.

## AUDIT366 hw_advance exact differential (test only)

- 20000 invocations vs model PASS, sentinel windows.

## AUDIT365 delivery saturation scan (test only)

- 20000 snapshots exact; saturate/wrap driven PASS.

## AUDIT364 hw_isr event interleaving (test only)

- 18000 invocations, 600 sequences, 6 routes PASS.

## AUDIT363 edge281 exact differential (test only)

- 40000 beats vs model, gate+adaptive, full HW PASS.

## AUDIT362 overnight stage summary (docs)

- W293 + driver 1.83, audits through AUDIT361.

## AUDIT361 configurator text consistency (test only)

- Fault ranges, R1Name mapping, 1.83 header PASS.

## AUDIT360 register-list duplicate guard (test only)

- assemble() rejects duplicated registers in {...} lists.

## AUDIT359 cold-boot garbage scan (test only)

- 400 hw_init + 400 arm_a randomized cases PASS.

## AUDIT358 Unicorn JIT-cache stub census (test only)

- AUDIT332 WR-failure path genuinely exercised via hook.

## AUDIT357 cfg_set8 malformed scan (test only)

- 20000 Unicorn cases vs model PASS, atomic commit/reject.

## AUDIT356 queue Unicorn differential (test only)

- 12000 randomized produce/consume ops vs model PASS.

## AUDIT355 pool reclaim census (test only)

- No equivalent slimming worth W294; pools 33B/8B.

## AUDIT354 sync_enter randomized invariants (test only)

- 600 Unicorn cases PASS; test_events293 historical\n  opt-out synced. Firmware unchanged, pools 33B/8B.

## Configurator 1.83 (CFG183)

- W273/W274/W276 merge-branch wild fault: all-mode warning\n  + AutoRecovery refusal. Driver exe not compiled locally.

## AUDIT353 historical rebuild under new guards (test only)

- 21 generations byte-identical; W274/W276 known bhs.w\n  fault rebuilds via cond-branch opt-out only.

## AUDIT352 literal-pool/alignment guards (test only)

- assemble() verifies ldr =value pool loads, rejects odd\n  assembly addresses. W293 hex unchanged, pools 33B/8B.

## AUDIT351 absolute-branch/directive guards (test only)

- assemble() rejects silent cond-branch widening, cbz #abs
  truncation, bl/blx wrap, .hword/.word drop, .fill trunc.
  W293 hex unchanged, pools 33B/8B.

## AUDIT350 motion_watch audit (note)

- Gates consistent.

## AUDIT349 stage summary (note)

- W293 + driver 1.82, audits through AUDIT348.

## AUDIT348 census rerun (test only)

- Branch/literal/stack/primask/fault PASS.

## AUDIT347 strict cbz sweep (test only)

- Clean: W253/W269/W293; W274-W292 known truncations.

## AUDIT346 historical rebuild rerun (test only)

- 21 generations byte-identical.

## AUDIT345 DesiredConfig audit (note)

- Fault ranges consistent.

## AUDIT344 ParseR1 audit (note)

- Validation consistent with cfg_set accept set.

## AUDIT343 edge bucket expanded (test only)

- 20000 combos PASS.

## AUDIT342 adaptive long drift (test only)

- 300k beats tracking err 1.0U.

## AUDIT341 queue expanded random (test only)

- 60000 ops vs model PASS.

## AUDIT340 controller expanded random (test only)

- 20000 combos U bounded.

## AUDIT339 guard expanded random (test only)

- 20000 combos bounded.

## AUDIT338 dispatcher full grid (test only)

- Pages 0-255 routing PASS.

## AUDIT337 arm_b model (test only)

- Epoch entry PASS.

## AUDIT336 summary update (note)

- AUDIT325-335 models/audits summarized.

## AUDIT335 counter wrap audit (note)

- Delta masking consistent; saturating bytes are
  lower bounds as labelled.

## AUDIT334 measure display audit (note)

- MeasureR1 fields consistent with page maps.

## AUDIT333 worker dead code (note)

- Auto worker unreachable in current image; occupied
  retry covered by driver CFG182. Firmware stays W293.

## AUDIT332 reinit model (test only)

- Stop/restore/BUSY release: PASS.

## AUDIT331 stop model (test only)

- Stop paths: PASS.

## AUDIT330 realign model (test only)

- Recovery/failed paths: PASS.

## AUDIT329 p3 model (test only)

- Gates/routing: PASS.

## AUDIT328 wrap model (test only)

- Phase/capture rules: PASS.

## AUDIT327 quiesce model (test only)

- Quiet/stuck paths: PASS.

## AUDIT324 overnight summary (docs)

- Bugs found/fixed and audit coverage consolidated.

## AUDIT323 HW offset census (test only)

- State offsets bounded: PASS. Firmware unchanged.

## AUDIT322 clobber census (test only)

- Callee-saved write set pinned per allocation: PASS.

## AUDIT321 residual checklist (docs)

- Real-device verification items consolidated.

## AUDIT320 W261 rebuild diff (note)

- 4 guard bytes differ; W261 already do-not-flash.

## AUDIT319 historical rebuild gate (test only)

- 21 delivered hex rebuild byte-identical; W261
  pre-existing mismatch noted. Firmware unchanged.

## AUDIT318 fault-range consistency (test only)

- Driver fault schema ranges agree across files: PASS.

## AUDIT317 arm gates (test only)

- arm_a gate matrix PASS. Firmware unchanged,
  pools 33B/8B.

## AUDIT316 ISR matrix (test only)

- END/STOPPED/forced/bad-length routing: PASS.
  Firmware unchanged, pools 33B/8B.

## AUDIT315 advance invariants (test only)

- DMA descriptor bounded all phases x lift: PASS.
  Firmware unchanged, pools 33B/8B.

## AUDIT314 controller invariants (test only)

- 4000 random combos, U bounded 80..105: PASS.
  Firmware unchanged, pools 33B/8B.

## AUDIT313 bucket invariants (test only)

- 3000 gate edge combos: PASS. Firmware unchanged,
  pools 33B/8B.

## AUDIT312 guard invariants (test only)

- 4000 extreme guard combos bounded: PASS.
  Firmware unchanged, pools 33B/8B.

## AUDIT311 dispatcher matrix (test only)

- GET/SET page routing over malformed grid: PASS.
  Firmware unchanged, pools 33B/8B.

## AUDIT310 primask census (test only)

- mrs/cpsid/msr primask same-register pairing: PASS.
  Firmware unchanged, pools 33B/8B.

## AUDIT309 stack census (test only)

- Push/pop register counts pair per allocation except
  intentional stock-tail exits: PASS. Firmware
  unchanged, pools 33B/8B.

## AUDIT308 literal census (test only)

- All reachable PC-relative literals classify as
  RAM/MMIO/NVIC/code/known constants: PASS.
  Firmware unchanged, pools 33B/8B.

## Configurator 1.82 (CFG182)

- SensorArm retries status 0x16 (SPI BUSY occupied,
  reachable since W293) like 0x13/0x17; 0x14/0x15
  still stop. Driver exe not compiled locally.

## AUDIT307 pool reclaim evaluation (no change)

- get280_j/tail280_j already encode as short branches;
  no pool to reclaim there. Firmware stays W293.

## AUDIT306 branch census (test only)

- Recursive branch targets over 81 allocations land
  on entries except intentional tail entries: PASS.
  Firmware unchanged, pools 33B/8B.

## Configurator 1.81 (CFG181)

- AutoRecovery refuses auto-restore on W280-W292
  (sync BUSY occupied-gate fault, fixed W293):
  wake/hot-plug restore is exactly when stock config
  writes may be in flight. Manual APPLY unaffected.
  Driver exe not compiled locally (no csc).

## AUDIT305 slew208 model (test only)

- CC5 deadzone/earlier/later commits, close counter,
  lift/invalid neutral commit, err sweep invariant:
  PASS. Firmware unchanged, pools 33B/8B.

## AUDIT304 ack208/sof208 model (test only)

- E1 ACK gates, plain/ordinary stock tails, SOF
  entry: PASS. Firmware unchanged, pools 33B/8B.

## AUDIT303 ref208 model (test only)

- Wired two-SOF bootstrap (W269 ref_seed cbz is dead
  code, anchor already updated; harmless), wired
  cadence 120..130, RF cadence 125n+/-120, duplicate
  rejection, bad-clock seeding: PASS. Firmware
  unchanged, pools 33B/8B.

## AUDIT302 hw_deferred model (test only)

- Magic/mode/depth gating, stall208 on depth0,
  single pop + decode counter + stock decode on
  depth>=1: all PASS. Firmware unchanged, pools 33B/8B.

## AUDIT301 strict cbz guard (tooling)

- assemble() gains env-gated HYPERORCUS_STRICT_CBZ=1
  check: cbz/cbnz label targets compared against a
  same-size 'b label' variant; Keystone truncation
  (W290 guard, W280-W292 occupied) now fails the
  build. build293 enables it by default. Historical
  rebuilds without the flag stay byte-identical.

## W293 / configurator 1.80 (schema 0x0268)

- AUDIT300 found sync_enter occupied cbnz truncation:
  W280 gate lead U selection pushed the occupied label
  138B from its cbnz (range +126); Keystone silently
  truncated into the not_ready check. W280-W292 arm
  ignored an occupied SPI BUSY and wrote the sync/
  legacy table concurrently; failure paths released
  the other owner's BUSY. W293 uses cmp/bne (+2B).
- Pools 33B/8B. Driver 1.80 syncs schema/W293 and
  warns W280-W292 in all modes. Historical W253-W292
  rebuilds byte-identical. Driver exe not compiled
  locally (no csc); Windows build --v180 + ps1 v180.

## 配置器 1.79（纯配置器，W292 固件不变）

legacy 读回清洗：NVM 记录由新固件写入（如降级前持久化的空闲探针 bit4）或损坏时，ParseR1 此前抛错导致设备读不了；本版读回时清洗到 cfg_set 接受子集（清 bits0-1、降档/死区值 3、schema<0x25d 清 bit4、highDpi>4 置 0），写入校验仍严格，APPLY 重写清洗值。exe 本机未编译，Windows 上 `build_driver.py --v179` 后跑 test_r1_v179.ps1。见 research/CFG179-LAB。

## AUDIT299 stall 看门狗审计（纯测试，W292 固件不变）

stall208 全路径模型：未接管不动、进度重置 streak、<16 拍仅计数、END/STOPPED pending 触发 IRQ421 并记录看门狗字节（255→0 不进位污染配置字节）、强制 STOP 握手、空闲 DMA 仅计数时重启；长静默每 16 拍一次记录、streak 有界。残余不变。不声称零 bug。

## AUDIT298 生产者/消费者队列集成审计（纯测试，W292 固件不变）

实际 idle/enqueue/merge/dequeue 代码随机集成 24000 操作（门控×探针四组合、运动/空/抬鼠、XY 饱和边界）与模型逐操作一致：深度不变量、合并 ssat、屏障饱和 255、探针仅连续+开启+深度0+空样本。点击顺序残余不变。不声称零 bug。

## AUDIT297 自适应闭环漂移模拟（纯测试，W292 固件不变）

实际 edge 代码闭环驱动：真 U 91→95.5（+5%）→86.5（−5%）80000 拍中心跟踪误差 ≤1.0 U；阶跃 U80/85/100/105 精确捕获；增益0 固定中心；门槛248 仍捕获；陈旧突发+500 拍静默保中心后重捕获。标记生成为模型非传感器物理，曝光未测。不声称零 bug。

## AUDIT296 冷启动/arm 纪元/stop 审计（纯测试，W292 固件不变）

垃圾 RAM 模型：hw_init selector2 清 208B+magic+INIT 配置（phase20/U90/gain1、模式关、mode0），其他 selector 不动状态（暖复位跳过 selector2 为残余，实机断电读 page8 验证）；arm_a 拒绝一切非零 mode/坏 magic；arm_b 纪元计数全清、配置/legacy 保留、IPR421 保存+置 0x20，TARGET/spare/排空计数为有意保留并记录；stop_c 清 mode/diag。残余不变。不声称零 bug。

## AUDIT295 DMA/预算/中断/计数审计（纯测试，W292 固件不变）

DMA 描述符 phase 0–7×模式指针+长度恒在 32B 缓冲内；每段发布预算重算：门控关门/默认释放 39 tick，Period 92 释放段仅 23 tick（1.44µs，迟到由守卫强制释放计数不暂停，实机以分桶增量验证）；NVIC 字面量全分配清点（IPR421 仅 arm/stop 配对、pend418、清 pending421）；计数宽度/回绕/饱和清点（u16 8.2s@8kHz，2s 采样增量精确）。残余不变。不声称零 bug。

## AUDIT294 配置字/cfg_set/采样页审计（纯测试，W292 固件不变）

cfg_set8 全字节扫 131584 例（phase×period、gain×legacy 全穷举）接受模型/存入配置字/legacy 精确、拒绝不改状态；配置字移位语义（gate=bit15、adaptive=bit23、看门狗字节不参与模式判断）与采样页 8/4 字段映射逐项核对全清。残余：点击顺序/探针转发/曝光。不声称零 bug。

## 配置器 1.78（纯配置器，W292 固件不变）

SyncR1 预设/只读探针启用此前挂在 rAdaptive.Enabled 上，CFG175 禁用 W271–W290 自适应勾选后四张预设与探针被连带禁用（与 CFG175「自适应预设只填门控」矛盾，W288–W290 只读探针也失效）；本版改挂 rEnable+schema≥0x241，自适应故障封锁不变。故障警告（W282–W287 分发失效、W271–W290 自适应守卫/edge）在门控/连续模式说明也显示，不再只在自适应。v177 ps1 过期断言（故障 schema 自适应启用/payload 位、预设调用缺参、说明分支）同步修复。exe 本机未编译，Windows 上 `build_driver.py --v178` 后跑 test_r1_v178.ps1。见 research/CFG178-LAB。

## AUDIT293 NEXT 序列模型（纯测试，W292 固件不变）

NEXT 独立组装扫 4032 例（模式/phase/marker/pending diff/轮询奇偶/TARGET 极端）全清。残余：点击顺序/探针接收器转发/曝光。不声称零 bug。

## 配置器 1.77（纯配置器，W292 固件不变）

SameR1(null) 返回 false 不再空引用；AutoRecovery R1Payload 在 W271–W290 故障 schema 永不置自适应位（纵深防御，恢复本已拒绝）。exe 本机未编译，Windows 上 `build_driver.py --v177` 后跑 test_r1_v177.ps1。见 research/CFG177-LAB。

## AUDIT292 primask/basepri 配对扫描（纯测试，W292 固件不变）

全分配扫描 mrs/msr primask 与 basepri 配对（W292 delivery 类）、分支目标与 push/pop 平衡，全清。残余：点击顺序/探针接收器转发/曝光，实机方法见 AUDIT291。不声称零 bug。

## W292（协议 0x0267，配置器同步）

delivery primask 修复：W276 瘦身删 mrs/cpsid 却保留 msr primask,r7，r7 为调用者任意值（现 GET page4 调用方 r7=4 偶数潜伏，奇数会关中断返回）；本版删除 msr（-4B），池 37B/8B。模式行为不变。exe 本机未编译，Windows 上 `build_driver.py --w292` 后跑 test_r1_w292.ps1。见 research/W292-LAB。

## AUDIT291 对抗复审（纯测试，W291 固件不变）

分支目标扫描（cbz/条件分支截断类）+ push/pop 平衡扫描 + cfg_set8/drain 模型扫（15120/384 例）全清；此前 guard 19740、自适应 edge 61440、门控 edge 600、连续 controller 27000、分发畸形矩阵、cfg_set 全扫 41580、drain 全扫 3200 例在 W290/W291 修复后全清。点击/滚轮与合并运动顺序、探针接收器转发记录实机验证方法（见 research/AUDIT291-LAB），离线不能关闭。不声称零 bug。

## 配置器 1.75（纯配置器，W291 固件不变）

W271–W290 自适应守卫/edge 故障此前只警告+AutoRecovery 拒绝恢复，手动 APPLY 仍可置自适应位。本版在 schema 0x253–0x265 禁用自适应勾选、自适应预设只填门控、R1Payload 永不置自适应位；连续/门控与 W291+ 自适应不变。exe 本机未编译，Windows 上 `build_driver.py --v175` 后跑 test_r1_v175.ps1。见 research/CFG175-LAB。

## W291 有线与无线 SensorLock · 配置器 1.76（实验版，未实机验证）

协议 0x0266。自适应 edge 对抗复审发现 pop 返回栈字：W276 slim edge 只 `push {r7}` 却 `pop {r7,pc}`，自适应 edge 返回调用者栈字（ISR 保存的 r0）且 sp+4，W276–W290 自适应首拍即跳飞（门控 edge 走 bx lr 不受影响，连续不受影响）。W291 改 `push {r7,lr}` 同码长，sp 平衡、r7 保留。edge 全扫 61440 例（kind/中心/端点/missed/stale/gain/balance/streak 极端）U/中心/TARGET 有界，池剩 33B/最大连续 8B，W253–W290 重建逐字节一致。配置器对 W271–W290 自适应显示守卫/edge 警告，AutoRecovery 拒绝自适应恢复。未实机验证，不声称零 bug。见 research/W291-LAB。

## W290 有线与无线 SensorLock · 配置器 1.75（实验版，未实机验证）

协议 0x0265。守卫对抗复审发现自适应 phase0 cbz 截断：守卫 in-time phase0 早退用 `cbz r3,ok_j`（ok_j 跳 ok274），cbz 前向范围只有 +126B、ok_j 在分支后方，Keystone 静默截断编码偏移不报错。W271 守卫长大后 ok274 超出 cbz 范围，准时 phase0 事件落入守卫中段——W271–W278 进 check274 路由加载、W280–W288 进恢复计数自增（HW+138+1、跳过 HW+82+1、keep_cont 把 CC 改写 capture+64）、W289 落在 `adds r2,#1` 把陈旧 r2 存 HW+138。连续/门控 classic 路径用 cmp/beq 不受影响。W290 改 cmp/beq ok274 并删 ok_j stub，同码长（deadline290 334B），池剩 33B/最大连续 8B。守卫全扫差分 19740 例仅 200 例不同（全为自适应 phase0 in-time，W290 计数/CC 不动），W253–W289 重建逐字节一致。配置器对 W271–W289 自适应显示 cbz 警告，AutoRecovery 拒绝自适应恢复。未实机验证，不声称零 bug。见 research/W290-LAB。

## 配置器 1.74（纯配置器，W289 固件不变）

采样显示健壮性：合并屏障增量改掩码计算（arm 纪元重置不再显示负数，与门控分桶一致）；屏障计数在门控/自适应采样也显示（此前仅连续模式，屏障实际全模式生效）；自适应增益说明按 W274 保中心修正（12 拍无法判向保留已学习中心，不再写重置）。纯配置器，协议 0x0264/W289 hex 不变；exe 本机未编译（无 csc），Windows 上 `build_driver.py --v174` 后跑 test_r1_v174.ps1。见 research/CFG174-LAB。

## W289 有线与无线 SensorLock · 配置器 1.73（实验版，未实机验证）

协议 0x0264。空首样本/探针 XY 清零代：W287 后残余的深度0 空首样本与空闲探针样本 XY 原样存入关闭——非运动 XY 清零移到深度分叉前（首样本与 spare 同码长），探针触发时清零样本 XY；存入样本不再携带空帧 XY，空样本 XY 恒零假设在生产者侧不再承重。等价回收抵偿（guard/NEXT/DMA/END 配置字移位测试、merge 窄编码、idle 基址派生、wrap r2 零存、分发合并入口与预留），池剩 33B/最大连续 8B，W253–W288 重建逐字节一致。未实机验证，不声称零 bug。见 research/W289-LAB。

## W288 有线与无线 SensorLock · 配置器 1.72（实验版，未实机验证）

协议 0x0263。分发页号提取修复代：W282 把 b2 的 magic 比较折叠为 magic+10 时丢了减法，r7 停留在 magic+page，下游页号比较（run 8/9/15、get_tail 4、get_cfg/run_tail 8）全部落空——**W282–W287 的 GET page4/page8 被拒绝、SET page8（APPLY）/page9（stop）/page15（reinit）落到原厂 pass 路径，只有 page10 feed/arm 路由正常**（Unicorn 路由追踪对 W281 复现；W282 测试只覆盖 feed 与 body 拒绝故漏检）。W288 恢复减法（b2 +2B，池尾吸收），其余同 W287，池剩 23B/最大连续 8B，W253–W287 重建逐字节一致。配置器对 W282–W287 显示分发故障警告，AutoRecovery 拒绝恢复。未实机验证，不声称零 bug。见 research/W288-LAB。

## W287 有线与无线 SensorLock · 配置器 1.71（实验版，未实机验证）

协议 0x0262。空 spare XY 清零代：W284 合并屏障后残余的「深度1 空 spare 被运动样本合并、XY 基假设为零」关闭——非运动样本存入 spare 时 XY 清零，合并基由构造为零，不再依赖空样本 XY 恒零假设；运动样本原样存入、深度1 抬鼠仍丢弃、深度0 首样本/consumer/排空不变（空首样本仍依赖原厂回调忽略无运动位 XY，未实机验证，记录在 RESULTS）。窄分支等价瘦身抵偿，池剩 25B/最大连续 8B，W253–W286 重建逐字节一致。未实机验证，不声称零 bug。见 research/W287-LAB。

## W286 有线与无线 SensorLock · 配置器 1.70（实验版，未实机验证）

协议 0x0261。空闲探针移位回退代：W285 的「修复」是误判——配置字 HW+124=看门狗计数、HW+125=相位|gate（gate=字 bit15）、HW+126=周期|自适应，W282–W284 的移位 16 本来就查 gate 位、探针仅连续模式触发；W285 改移位 24 后查的是看门狗计数 bit7，探针在门控/自适应下计数<128 时误触发、连续模式计数≥128 时被抑制（Unicorn 真实布局复现，W285 测试把配置字节写低一位掩盖了）。**W285 不要开启空闲探针**，升级 W286 或停 W284；配置器在 0x0260 上禁用探针勾选、APPLY 清除 bit4。W286 恢复移位 16，其余同 W284，池剩 38B/最大连续 8B，W253–W285 重建逐字节一致。未实机验证，接收器转发未验，不声称零 bug。见 research/W286-LAB。

## W285 有线与无线 SensorLock · 配置器 1.69（实验版，未实机验证）

协议 0x0260。空闲流探针 gate 位修复代：W282 探针只查自适应位，门控单独开启时空样本仍误触发探针（Unicorn 在 W284 复现），与「仅连续模式」契约不符；cfg_set8 强制自适应⇒门控，改查 gate 位同尺寸修复（配置字移位 24 代替 16）。合并屏障/分桶/lead/默认关探针继承 W284，池剩 38B/最大连续 8B 不变，W253–W284 重建逐字节一致。未实机验证，接收器转发未验，不声称零 bug。见 research/W285-LAB。

## PureSync 清单⑥⑦审计结论（跳过，不硬搬）

⑥滚轮校验/中键消抖：滚轮/按键走原厂路径、仓库无滚轮状态源，已有共用消抖 0–15ms（SPDT 预设 0/2/4ms），第二层只叠加双重延迟且无症状，LegacyFlags 位已满无开关位——跳过，出现症状/找到状态源/有空位再重启。⑦Raw Q16 摊平：仓库无 Q16 定义，XY 为整数 s16 无小数可摊，需新状态+开关位且改变手感；ssat 饱和需 5m/s 下 >30 拍合并（>3.75ms 停滞）才触及——跳过。量化模型与重启条件见 research/AUDIT67-LAB。固件 W284/配置器 1.68 不变。

## 配置器 1.68（W284 固件不变，实验版，未实机验证）

PureSync 可搬清单⑧只读寄存器探针：统计组新增「只读探针」按钮，手动点击才读诊断页 4（delivery 计数）与页 8（配置字）并十六进制转储；默认关、不自动轮询、零写入（ProbePage 只允许 GET 页 4/8）。核实当前固件路径仅分发页 4/8，旧 diag4/5/6/7 快照块未分配，故不需固件改动、零池成本。纯配置器，协议 0x025f/W284 hex 不变；exe 本机未编译（无 csc），Windows 上 `build_driver.py --v168`。见 research/CFG168-LAB。

## 配置器 1.67（W284 固件不变，实验版，未实机验证）

PureSync 可搬清单⑤预设卡扩充：单个「填入建议值」扩为四张预设卡（连续稳妥/自适应建议/门控默认 lead U91/门控保守 lead U88 提前释放），全部 fill-only（APPLY 才写入）、schema≥0x241 门控、强制关闭空闲流探针、保留接管开关与高级调节。统计组增高 36px，自动恢复行下移。纯配置器，协议 0x025f/W284 hex 不变；exe 本机未编译（无 csc），Windows 上 `build_driver.py --v167`。见 research/CFG167-LAB。

## W284 有线与无线 SensorLock · 配置器 1.66（实验版，未实机验证）

协议 0x025f。合并屏障代（PureSync 可搬清单④）：点击/滚轮走原厂独立路径、不经运动合并，无法被 drain-merge/生产者合并吞掉（与合并报告的顺序残余因无已知按键状态源仍开放）；生产者合并此前只拒绝抬鼠样本，深度≥2 的空样本会把可能陈旧的 XY 合并进 spare，W284 只合并有效运动样本（(flags&0x88)==0x80），空/抬鼠样本在屏障丢弃并计数 HW+145（饱和字节，arm 纪元清零，采样显示增量）。深度0/1、consumer、排空合并、默认关空闲流探针、门控/自适应不变；残余：深度1 空 spare 仍可被合并（XY 基假设为零，替换 spare 池空间不足）。池回收（仅 W284，等价）：arm 纪元 strd、arm_a2 stmia 基址复用、watchdog 半字状态比较+窄 foreign 尾、stall/ref/ISR/realign 基址派生、dispatcher feed 尾并入 b2。池剩 38B/最大连续 8B；W253/W269/W274/W276/W277/W278/W279/W280/W281/W282/W283 重建逐字节一致。未实机验证，曝光/L 未测，不声称零 bug。见 research/W284-LAB。

## W283 有线与无线 SensorLock · 配置器 1.65（实验版，未实机验证）

协议 0x025e。stall streak 纪元重置代（W280 候选修复）：arm 纪元清零序列补清 HW+144 stall streak 与 HW+145 reserved，与 pending/reason/探针计数/分桶同纪元；此前 streak 跨 stop/arm 携带，64 拍看门狗可能在新纪元提前重开门，现 arm 后重新计数。其余同 W282（分桶/lead/默认关空闲流探针，接收器转发仍未实机验证，降级前先关探针）。池剩 36B/最大连续 8B 不变；W253/W269/W274/W276/W277/W278/W279/W280/W281/W282 重建逐字节一致，Unicorn arm_b 差分证明 W282 携带、W283 清零。未实机验证，曝光/L 未测，不声称零 bug。见 research/W283-LAB。

## W282 有线与无线 SensorLock · 配置器 1.64（实验版，未实机验证）

协议 0x025d。Continuous Idle Stream 探针代（PureSync 可搬清单③）：LegacyFlags bit4 持久化开关，默认关；仅连续模式+已开启+队列空+有效空样本时给样本置运动位发零位移空报告/保活候选并计数（HW+146 u16，arm 纪元重置），运动/抬鼠/门控/队列非空样本永不触碰。接收器是否转发零位移报告未实机验证，可能被丢弃/合并/限速或改变唤醒与报告节奏，驱动开关与提示明确标注；降级前先关闭（旧驱动读回拒绝 bit4），固件 cfg_set 仅 W282+ 接受 bit4。page4 word6 改暴露探针计数（原投票/跳过阶段），采样显示探针增量；代价是自适应采样不再显示跳过阶段名。分桶/lead/看门狗继承 W281。池回收（仅 W282，等价）：advance/controller/arm/stop/ISR 基址派生与 DMA 基址复用、dispatcher 拆分合并 body3。池剩 36B/最大连续 8B；W253/W269/W274/W276/W277/W278/W279/W280/W281 重建逐字节一致。未实机验证，曝光/L 未测，不声称零 bug。见 research/W282-LAB。

## W281 有线与无线 SensorLock · 配置器 1.63（实验版，未实机验证）

协议 0x025c。跳过分桶代（PureSync 可搬清单②）：门控丢失拍在计入跳过总数（HW+82）的同时按最后迟到事件分桶——其他/迟到关门/迟到释放/极端迟到（HW+148..151 饱和字节，守卫强制释放时记录原因 HW+143，释放完成/调度/arm 时清除，arm 同纪元重置）；完成拍不进桶，分桶和=跳过总数（饱和后为下限），恒等式 close=release+skip+pending 不变。page4 word7 改暴露分桶（原 HW+120..123），采样显示四桶增量与分桶和校验；代价是自适应采样阶段首/末地址细化取消。池回收（仅 W281，等价）：motion_hard 十一处 SPIM 写表驱动循环（差分 Unicorn 写序列与 W280 全等，首稿表偏移有符号溢出被差分抓出已修）、arm/stop 基址派生、去重复 store/movs、dispatcher 去死 trampoline 并拆 b2。池剩 45B/最大连续 8B；W253/W269/W274/W276/W277/W278/W279/W280 重建逐字节一致，W279/W280 事件测试全过。未实机验证，曝光/L 未测，不声称零 bug。见 research/W281-LAB。

## 配置器 1.62 自动恢复全套（W280 固件不变，实验版，未实机验证）

纯配置器代（PureSync 可搬清单①），协议仍 0x025b、零代码池成本、不刷固件。APPLY 成功后捕获设备读回确认的期望配置并持久化（恢复出厂清除；0x234 沿用 W239 preset 不捕获）；系统睡眠唤醒（WM_POWERBROADCAST）与热插拔（RegisterDeviceNotification，VID_37B0 过滤）自动重连并恢复参数与接管状态，协议/配置档不一致或 W276–W279 自适应故障版一律拒绝写入，已一致则零写入；每 30 秒漂移校验默认只提示、自动重下发可选（5 分钟冷却），未应用更改时暂停不与手动操作打架；重复唤醒合并、失败退避重试上限 5 次、拔插抖动有上限、计数与日志（256KB 轮转）齐全，开关在 SensorLock 页（自动恢复默认开、漂移自动默认关）。本机无 Windows csc 未编译 exe：离线逻辑模型 10 场景+源码断言 14 项通过（test_autorecovery162.py），Windows 构建 `build_driver.py --v162` 后跑 test_autorecovery162.ps1；唤醒/热插拔/漂移均未实机验证。见 research/CFG162-LAB。

## W280 有线与无线 SensorLock · 配置器 1.61（实验版，未实机验证）

协议 0x025b。审计修复代。**W276–W279 自适应模式不要刷/不要用**：守卫迟到/跨拍路径 adr/bx 偶地址 INVSTATE fault（B1，Unicorn 已复现），W280 两处 adr 后 adds r12,#1 修复；另修复守卫 cbnz/cbz 远距入口被 Keystone 静默截断、dispatcher reject trampoline 地址扫描。B2：门控关门 288→256 tick，两段发布预算均 39 tick（原释放段仅 7 tick）；迟到段强制释放（capture+48，封顶 96）不再跳过导致传感器永久暂停。B4：门控 Period 改为释放 lead 调节（release=1856−16·min(Period,92)，91=101.8 µs 默认，有效 80–92，U 固定 91；自适应仍为起始 U）。B5：计数恒等式 close=release+skip+pending 恒成立（pending HW+142、丢失拍下拍计数、arm 统一纪元重置）。B6：64 拍无运动帧进度看门狗重开门，恢复计数 HW+138 经 page4 读出（静止时也会增长）。B3 仓库内无定义，未猜测。池总剩余 142B→38B、最大连续 10B；W253/W269/W274/W276/W277/W278/W279 重建逐字节一致，既有事件测试全过。未实机验证，曝光/L 未测，不声称零 bug。

## W279 有线与无线 SensorLock · 配置器 1.60（实验版，未实机验证）

协议 0x025a（线格式同 W278，逐代升版命名）。代码池等价瘦身回收代：行为同 W278（PureSync 快门门控/自适应/连续三模式、时序、计数全不变），仅回收池空间为 lead 可调预留。回收来源：分支窄编码 cbz/cbnz 匹配修复（W277/W278 含 cbz 的块被静默跳过窄编码）+同块重复字面量共享（Keystone 不去重）+窄内存编码/mov.w #-1+dispatcher 三块合并回一块+64B 预留保留到构建末。池总剩余 32B→142B（净回收 110B）、最大连续 12B→64B。等价证据：构建期逐块归一化指令序列校验（不一致构建失败）；语义 diff 88 块一致，仅合并 dispatcher/body 目标改名/schema 字不同；Unicorn 双镜像差分（门控调度/守卫迟到跳过/delivery/getXY 排空/producer 合并/consumer/dispatcher/arm_a 失败/stop_c）观测全等；W253/W269/W274/W276/W277/W278 重建逐字节一致。未实机验证，不声称零 bug。

## W278 有线与无线 SensorLock · 配置器 1.59（实验版，未实机验证）

协议 0x0259（线格式同 W277，复用 gate/adaptive 配置位）。新增 PureSync 式快门门控模式（原理来源 PureSync，MIT；时序常数按 Orcus W234 实测 L≈100–105 µs 适配，非照抄 57 µs lead）：gate 开、adaptive 关时逐拍关门 07:40=41（288 tick）、释放 07:40=40（400 tick，下一读前 101.8 µs），U 固定 91、投票冻结、标记读跳过、06:53 不改；默认关。迟到段跳过不硬发并计数。关门/释放/跳过三计数经现有 page8 读出（HW+116/76/82），采样页显示增量。adaptive 模式行为同 W277。池总剩余 94B→32B、最大连续 12B（dispatcher 拆三块抗碎片）；W253/W269/W274/W276/W277 重建逐字节一致。真构建+Unicorn+模型通过；未实机验证，曝光锁定未测。W279 lead 可调因池最大连续仅 12B 暂缓。

## W277 有线与无线 SensorLock · 配置器 1.58（实验版，未实机验证）

协议 0x0258（线格式同 W276，逐代升版命名）。代码池回收代：分支窄编码（两遍法+逐块目标校验）+手工等价瘦身+调度三块合并+64B 回收预留，池总剩余 10B→94B、最大连续块 64B，为 stall208/进展看门狗预留。校验中发现 W273–W276 producer 深度2 合并分支被 Keystone 误编码跳野地址，W277 修复（+2B，唯一有意行为差异，恢复模型语义）。语义 diff 83 块一致仅 8 块预期不同；W253/W269/W274/W276 重建逐字节一致。真构建+Unicorn+模型通过；未实机验证。

## W276 有线与无线 SensorLock · 配置器 1.57（实验版，未实机验证）

协议 0x0257。worker 排空合并落地（W275 模型）：getXY 克隆在原厂 BASEPRI 锁内合并连续同 token 积压槽为一报（仅接管、ssat、HW+140 计数），模型突发 899→0、间隙/年龄尾不变、位移守恒。page4 槽 8/9 改暴露 HW+136/138/140 三计数（此前 136/138 无诊断页可读）。等价瘦身+94B 预留保碎片，池剩 10B；W253/W269/W274 重建逐字节一致。stall208/进展看门狗未预置（无实机增量、判据见 W275）。真构建+Unicorn 六场景+模型通过；未实机验证。

## W275 离线结案（不动固件、不升协议）

worker 排空合并模型（突发 899→0、年龄尾部不劣化，方案就绪等 HW+136 坐实）、降档语义选自动 stop（模型保位移但 1K 饱和/诊断污染）、传感器进展看门狗设计（标记冻结+活动判据，阈值待标定）、哨兵 1616 竞态量化、stall208 决策表、0x07 吃帧证据判断大概率不成立、W241–W269 未决清点结案。只剩实机清单见 W275-LAB/RESULTS。

## W274 有线与无线 SensorLock · 配置器 1.56（实验版，未实机验证）

协议 0x0256。stale 保学习中心：12 拍未判定不再把中心重置回种子（温度漂移下静止/抬鼠清零学习成果、重捕获空帧/多帧的极限环消除；模型漂移 ±5% 偏离拍数 408→20）；新增投票失效计数 HW+138，区分慢性延迟冻结投票与标记无效。守卫 264B、edge 388B，旧模式字节不变。其余继承 W273。离线模型+Keystone+py_compile 通过；未镜像构建、未实机验证。

## W273 有线与无线 SensorLock · 配置器 1.55（实验版，未实机验证）

协议 0x0255。投票 carryover 关闭：大救援 push 时守卫置 HW+42，edge264 消费后该拍 stale 且不继承被平移的标记端点（单次大 push 不再产生偏移投票，模型 38 票含 1 偏移→37 票 0 偏移）；生产者合并尾拆独立块（60B+52B，循环瘦身）抗代码池碎片。守卫 252B、edge carryover 392B，旧模式字节不变。其余继承 W272；看门狗/0x07/worker 未动。离线模型+Keystone+py_compile 通过；source-only 未镜像构建、未实机验证。

## W272 有线与无线 SensorLock · 配置器 1.54（实验版，未实机验证）

协议 0x0254。基于戳→发布延迟静态分析（约 74 条指令、约 150 周期≈7.5 tick，模型 ADVANCE=12 在估算上端）收紧守卫：phase0 救援阈值 1920→1984（戳 1920–1983 走名义 CC0=32 不移相，裕量扣 ADVANCE 后 28 tick）；救援领先量 +64→+48（全救援链长 717+5·delay→637+5·delay，慢性延迟上限 256→272 tick，投票失效 push>36 语义不变；+32 因裕量约 20 tick 且需砍检测裕量未取）；边界戳 1908 走 96 改写（bhi→bhs，与模型一致）；等价瘦身守卫 252B→248B。生产者合并、非对称钳制继承 W271；看门狗/0x07/worker 未动等实机计数。离线：test_events272（≤150 tick 128/128 相位恒 32、spike 同丢一拍、边界断言）、Keystone 汇编、py_compile；source-only 无原厂 hex，未镜像构建、未实机验证。

## W271 有线与无线 SensorLock · 配置器 1.53（实验版，未实机验证）

协议 0x0253。W270 残余四项：①极端迟到（辅助捕获戳 ≥1908）封顶改写 1920 在发布时已过期，必滑一整周期且顺序倒置——改写为下一拍早期 96，链一拍重对齐（1857–1907 档保留 1920 本拍救援）；②救援 push 超过一个 TARGET 步长（36 tick）的标记样本相位偏移会污染投票、慢性延迟下把 U 推到钳制端形成极限环——守卫清 HW+40 使该拍走 stale 不投票，小 push 保留投票；③TARGET 钳制非对称 r3∈[-3,+5]（TARGET 1448–1736），晚侧上限不变、早侧跟踪范围 72→180 tick；④深度2队列满丢弃静默丢位移（实测报告净亏损 -1.04%）——满时非抬鼠样本 XY 饱和合并进 spare 并计数 HW+136，consumer 不动。看门狗 stall208 16 tick 与 0x07 标记读吃帧均无实机证据，未动（判读方法见 W271-LAB）。本机 source-only 无原厂 hex，未完成镜像构建；已跑纯逻辑模型（极端 spike 两版同丢一拍不级联、慢性 210 tick 大 push 投票全失效/150 tick 全保留、队列合并保位移）、Keystone 汇编（deadline271 252B、enqueue271 116B，池 alloc 需构建机确认）、py_compile。历史镜像接线只增 tuple 成员，recipe264 默认 clamp 不变。

## W270 有线与无线 SensorLock · 配置器 1.52（实验版，未实机验证）

协议 0x0252。W269 守卫只计数不中止后，迟到的辅助相位仍发布已过期比较值，TIMER 上要到下一周期才触发——任一相位每拍迟到超窗口（标记地址→dummy 252 tick、TARGET 钳制端 1808 时晚 dummy 后约 158 tick）整条相位链走两拍，精确 4 kHz 且抖动极小；跨拍辅助 END 只救援 CC0 同样可滑一周期并自我维持。W270：迟到辅助相位把比较改写为捕获戳 +64（封顶 1920）本拍内救援，跨拍辅助 END 走同一检查（1616 哨兵戳不改写），投票 TARGET 钳制 ±5→±3（上限 1736）；其余继承 W269（停启对不可达、ref208 自举、队列保留、隔拍限频、投票映射）。本机 source-only 无原厂 hex，未完成镜像构建与 Unicorn 全套；已跑纯逻辑事件模型（复现 W269 过期发布锁、W270 慢性延迟 ≤150 tick/END 时 128/128）、Keystone 汇编新守卫片段、py_compile。`deadline270` 比 W269 守卫大 40 字节，代码池 alloc 需构建机确认。

## W269 有线与无线 SensorLock · 配置器 1.51（实验版）

协议 0x0251。实机遥测（W268 有线）显示读取 8242、跨拍 8241、跳过 8243、当前 U 恒 0——每周期走完整 abort+重对齐级联（守卫 wrapped/failed → abort263 → 相位 4 → 重对齐 → 相位 0），每两拍一读 = 4 kHz；CC5 停在 1616 哨兵（refs=0，参考闭环未自举）与辅助 END 跨 CC2 wrap 是慢性触发器，Unicorn 仿真手动清 CC2/锁存 CC5 而将其掩盖。W269：守卫不再中止链路（超时/跨拍/迟到只计诊断计数 HW+82，相位与 U 不再被重置；classic 语义不变），ref208 在节律锚为 0 时接受首个有线 SOF。离线验证：events 24 行全部 128/128 读取 0 丢拍（含 wrap/timeout/sporadic 场景）、test253 全套、kick 15、budget、model、无线 524 帧、驱动与 UI 往返；历史镜像 W253-W268 逐字节一致（W261 有先于本版的 4 字节漂移）。未实机验证主机侧 8 kHz。

## W268 有线与无线 SensorLock · 配置器 1.50（实验版）

协议 0x0250。修复实机"自适应+逐帧后仍 4 kHz"：W234 实测 07:40 停启（41→40）重启帧引擎延迟 L≈100-105 µs，任何走该路径的模式每两拍才送达一拍（回报率减半、delta 增大、250 µs 间隙）；W250 实机曾彻底冻结。W268 将停/启描述符对在所有模式下无条件替换为 bank7 0x07 标记读，经典暂停调度整体删除，镜像中不再存在 0x41 停启写。投票映射、队列保留、隔拍限频写入、CC5 8 次捕获等待、泵/优先级协议、抬鼠过滤、轴恢复与全部驱动选项继承 W267。离线全套通过（120 组位移、192 项原厂配方逐字节一致、events 128/128×6、kick 15、budget、model、256/256 送达、停滞 64/64）；历史镜像 W253-W267 逐字节一致（W261 存在先于本版的 4 字节白名单常数漂移）。未实机验证主机侧 8 kHz 与标记质量。

## W267 有线与无线 SensorLock · 配置器 1.49（实验版，未实机验证）

[鼠标更新器、设置与回退](research/W267-LAB/README.md) · [配置器](h20-driver/OrcusH20Config-W267.exe) · [离线验证](research/W267-LAB/RESULTS.md)

协议 `0x024F`。针对 W266 实机「开启接管只有约 4 kHz、间隙与 delta 偏高」的三处修复：`enqueue267` 不再因 byte1 bit7 未置位而丢弃备用槽中的有效非抬鼠样本；`07:42` 写入按 END 计数奇偶限频至最多每两拍一次，减少 W234 实测的高频写 U 双帧间隙；CC5 跨时钟域捕获轮询从 4 次放宽到 8 次。W266 的硬件五相、SOF/E1 ACK 参考闭环、泵对与 0x20 优先级、抬鼠过滤与轴向校验、以及驱动里的全部选项（相位、U、增益、门槛、逐拍/自适应、高级调节、Motion Sync 等）均保留。离线全绿（192 原厂配方对照、W253–W266 镜像逐字节一致、24 组时序回放、256 拍有线/无线送达、2 拍解码停滞、8 项 W267 专项回归、10 套帧时钟模型、540 组 UI/寄存器往返、310 组增益门槛），未刷写、未实机验证。

## W266 有线与无线 SensorLock · 配置器 1.48（实验版）

[鼠标更新器、设置与回退](research/W266-LAB/README.md) · [配置器](h20-driver/OrcusH20Config-W266.exe) · [离线验证](research/W266-LAB/RESULTS.md)

协议 0x024E。辅助读取延迟时调整标记窗口，保护下一拍位移读取。增加一份待解码缓存，过滤抬鼠残留位移，恢复方向后验证轴寄存器。原有相位、U、增益、门槛和高级选项保留。未实机验证，尚不能确认 8 kHz 主机送达或逐帧曝光锁定。

## W264 有线与无线 SensorLock · 配置器 1.46（实验版）

[鼠标更新器及使用说明](research/W264-LAB/README.md) · [配置器](h20-driver/OrcusH20Config-W264.exe) · [离线对照与限制](research/W264-LAB/RESULTS.md)

针对 W263 有线无线标记全部跳过及无线读取掉速，改为两组标记，允许有界后移。驱动显示超时阶段、回调、跨拍和本机无线提交结果，修正 Raw Input 到达通知误判。保留原配置选项。未实机验证，重负载仍可能全部跳过。

## W263 有线与无线 SensorLock · 驱动 1.45（实验版）

[版本说明与更新器](research/W263-LAB/README.md) · [驱动](h20-driver/OrcusH20Config-W263.exe) · [验证结果](research/W263-LAB/RESULTS.md)

修复自适应标记缺地址仍读数据、超时未释放片选和周期写入未重试的问题。普通逐拍门控重新安排暂停和释放。保留相位、U、增益、门槛和高级调节。仅离线验证，启动阶段仍可能出现零帧或多帧，实机移动延迟和曝光同步待测。

## W261 deadline 守卫回绕感知 + 跳过推进，SensorLock 恢复（驱动 1.43，2027-01-01，未刷写）

- W260「采样 2 秒」面板（有线/无线）：读取/解码均 ≈8000 Hz（读样与解码均匀），但辅助跳过 16216/16207 拍 ≈ 每拍一跳、标记偏早/偏晚全 0、有效标记 **0.0%**、相位字节停在 0——**SensorLock 自 W256 起从未在实机锁定过**，且与传输无关。
- 根因：W256 引入的 deadline 守卫用朴素比较 `now+48 >= deadline`，探针触发点（22–95 µs）在周期里早于布防时刻（读样 END 在 CC5=1616 之后 + 中断延迟），无符号比较把下周期触发误判为太迟，跳过时 r3=0 放弃整拍 → 相位 1 每拍必跳 → 探针零发射。离线 harness 的时间戳桩（169+delay）永不落入回绕窗口，rate 边界用例又编码了旧语义，所以四轮实机数据前一直没暴露。
- W261（协议 `0x0249`）：守卫改为回绕感知（`delta=(deadline-now) mod 2³²`，仅 `0 ≤ delta < 48` 或回绕判 miss）+ **跳过推进**（miss 时 r3+1 继续找可达窗口，全错过才放弃）；放弃尾块独立 14B，移除真机不可达的 GPIO 复位写。exit 完整泵对、0x20 IPR、自适应全部保留。空间：主块重排 61B（原槽位）+ miss 块入既有 14B 碎片，无新池。
- 离线：test_guard261 22 case（字段场景 → 相位 2 布防；W260 复现放弃）；test_rate261 重写为推进语义后 **W261 三档 sim_hz 全 8000.0**（W255 contention 6872.5）；全套回归绿；W253–W260 哈希逐字节不变。
- 驱动 1.43（0x249）：IsR1 ≤0x249、R1Name W261、文案更新；`build_driver.py --w261`；release 同步；`test_r1_w261.ps1`（560–585）通过。默认 exe 因被运行中的配置工具占用暂未切换（关闭工具后 `cp h20-driver/OrcusH20Config-W261.exe h20-driver/OrcusH20Config.exe`）。
- 更新器 `release/W261-MOUSE-1.10-CUSTOM-UPDATER/`（mouse-only，固件 8ebde28b…）。
- 实机验证清单：辅助跳过≈0、偏早/偏晚非零、有效标记>0、中心 U 离开 90 进入追踪，然后看 MousePlotter 无线 counts 散布。

## W260 接管出口恢复完整泵对与驱动 1.42（2027-01-01，未刷写）

- W259 实机（800 DPI、±5 m/s）：卡顿 110 → 555（共 1181）、送达评分 9.6 → 8.7、启动后 1.6 秒内密集 0.25/0.5 ms 簇。对照定位：W259 为省池空间把每次 END 出口的调度 poke 去掉了，而 W258 每个 END 都 poke——配置高峰期 RTOS 线程切换被饿死，RF 发送线程迟到即卡顿簇。
- W260（协议 `0x0248`）：出口尾块恢复为 10 字节完整泵对 `bl 0xe075880; bl 0xe0753c0; pop`（与原厂 SPI END 尾部逐指令一致），保留 W259 的"先处理后泵"次序。空间来源：stock 尾跳移至魔数校验旁启用短分支（-4B）+ 删除 `stock_end` 空调用（-4B）。`test_kick260` 校验 poke 每 END 恢复执行。
- 回归全绿（test/adaptive/lock/rate/wireless/options/kick15/budget/model10/holdout/verify260）；W253–W259 哈希逐字节不变（W259 与已交付更新器一致 2bed87d8…）。
- 驱动 1.42（0x248）：W260 默认 exe（49f8f4ed…），W259 备份 `OrcusH20Config-Previous-W259.exe`；release 同步；`test_r1_w260.ps1`（560–584）通过。全部既有选项保留。
- 更新器 `release/W260-MOUSE-1.10-CUSTOM-UPDATER/`（mouse-only，固件 abb23553…）。

## W259 接管 SPI END 泵序修正与驱动 1.41（2027-01-01，未刷写）

- W258 实机数据（无线 8K，Kunai 对照）：99.8% 间隔规律但仍 110 次卡顿（最大间隙 0.712 ms ≈ 5–6 slot）、MousePlotter 每报 counts 散布 ±40–60（3200 DPI）远宽于速度曲线对应值（合并 delta 残留）、Δt 后半段规律性 0.25/0.375 ms 尖刺。反汇编逐指令核对定位根因：**原厂专用处理器在末尾运行泵对**（SPI END `0x0e06d810 bl 0xe075880` → `0x0e06d814 bl 0xe0753c0` → pop；TIMER130 `0x0e06dd74/78` 相同），而 W258 把泵对内联在 ISR **入口**——每次 SPI END 先跑完 RF 回调清单才轮到相位机编程下一个 DMA 发布器，射频繁忙时泵数百条指令把传感器读样拖过 TIMER130 比较点，该拍无 decode、运动量并入下一报。
- W259（协议 `0x0247`）：全部接管出口（state2、无事务、phase advance 两处、recovery failed）汇入 6 字节尾块 `bl 0xe075880; pop {r0-r6,pc}`，泵序与原厂专用处理器逐指令一致（先处理后泵）。泵节奏不变（每次 END 一次），仅排序修正。出口不再调用调度 poke（池空间限制）：poke 仍由 TIMER130 原厂尾部每拍执行 + 465 共享桩，`test_kick259` 字节级校验完好。
- 回归：test259 / adaptive / lock / rate / wireless / options / kick(15 case) / budget / model(10 套件) / holdout / verify259 全绿；W253–W258 重建哈希逐字节不变。rate contention 档 W259 sim_hz 8000.0（W255 6872.5）。
- 驱动 1.41：IsR1 扩至 0x247、R1Name 加 W259、UI 文案更新；`build_driver.py --w259`；W259 设为默认 exe（8006bd4b…），W258 备份 `OrcusH20Config-Previous-W258.exe`；release/H20-DRIVER-ENDGAME-UI 同步；`test_r1_w259.ps1`（560–583）通过。全部既有选项保留。
- 更新器 `release/W259-MOUSE-1.10-CUSTOM-UPDATER/`（mouse-only，固件哈希 2bed87d8… 校验一致）。

## W258 接管 SPI END 恢复原厂射频泵与驱动 1.40（2027-01-01，未刷写）

- 用户反馈 W256 无线模式「delta 太高」，要求基于 W256 继续（W257 的无线降优先级路线已撤回）。反编译全镜像核查发现新机制：**原厂每个中断处理器末尾都运行同一对泵**——`FUN_0e075880`（读 `0x2300de38+0x14` 挂起标志，非零则清零并走 `FUN_0e074d4c → FUN_0e074d08` 回调清单，RF 事件轮询 `FUN_23004a3c`、无线状态机 `FUN_2300444c`、发包构建 `FUN_23004260`、发送环出队 `FUN_23004cc8` 都由它驱动）与 `FUN_0e0753c0`（比较内核配额 `0x2300de38+0x18/+8`，错位时写 ICSR bit28 pend PendSV）。471 个向量中 465 个是共享桩（即这对泵 + 按异常号分发真实处理器），被替换的 SPI END `0x0e06d7c4` 与 TIMER130 `0x0e06dd0c` 尾部同样运行。W256 接管后的 SPI END 处理器因此是**全镜像唯一不运行这对泵的向量**：无线链路每 125 µs 拍内 SPI END 触发 4–8 次，全部不再泵 → 发送环出队失去原厂节奏 → 环满时无线运动回调 `FUN_0e072d8c` 保留 `0x2300e044/e042` 累加直到 `thunk_FUN_23003fd0(9,…)` 成功（环槽管理 `FUN_23004c54` 槽满返回 6 不清累加器），主机表现为合并后的大 delta。TIMER130 侧 `hw_deferred` 发布后本就落入 `0xe06dd0c` 原厂尾部（含 `FUN_0e072aa4` 周期上报 + 泵 + poke，逐字节核对确认），无需改动。这也解释了 W257 失败：中断优先级重排不改变"泵从不运行"这一事实。
- W258（协议 0x0246）：接管 SPI END（IRQ421）进入点在保存被中断上下文后内联 `bl FUN_0e075880` + `bl FUN_0e0753c0`（与共享桩同序：泵、poke，再进处理器主体），所有退出点复用同一栈帧弹出；SPI END IPR 有线/无线均保持 0x20（W256 行为，W257 分支删除、仅 `tracking==257` 保留存档语义），停止接管仍恢复原值。自适应控制器、deadline 守卫、三次帧标记、各选项逻辑与 W256 逐字节继承。
- 驱动 1.40：`IsR1` 扩到 0x246，`R1Name` 增加 W258，Schema 0x246 提示/说明文案；「单事件 Δ」采样保留。全部既有选项（逐拍/自适应/增益/门槛/相位/U/高级调节/填入建议值/恢复方向/采样）保留且测试覆盖。默认 `OrcusH20Config.exe` 更新为 1.40 / W258（`63e2a180…`），W256 默认备份 `OrcusH20Config-Previous-52352C7E.exe`（`52352c7e…`），`release/H20-DRIVER-ENDGAME-UI/` 同步。
- 产物：W258.hex SHA-256 `5a3808482a0152684cf091d586c658b8ec72e146626a35705f935488c1bb0a81`；更新器 `release/W258-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W258-EDGE-LAB-MOUSE-ONLY.exe` SHA-256 `bb51ce776be91bedf01b7cf41083cd3d8d57d82de704cfdf59476c77a66b5bea`（内嵌明文 5a380848…、Lab 模式 factory_mode=0、SHA256SUMS 通过）；驱动 `h20-driver/OrcusH20Config-W258.exe` `63e2a18031977def5fe361ee5b5041bf89d07ce407f2f3134299c6671172dc27`。
- 离线验证：`test258.py`（192 厂内对照 + 120 运动 + 180 相位恢复等）、**`test_kick258.py` 新增 15 组**（IRQ421 向量与进入点形状；有线/无线每次 END 两个泵地址都被进入；真实泵出队挂起回调清单并清标志；真实 poke 置 ICSR bit28；TIMER130 解码拍同样清标志；0x80/0x60/0xE0 × 有线/无线 6 组接管后 0x20、停止恢复；schema 0x0246；泵/poke 原厂字节未改）、`test_adaptive258.py` 100 组、`test_lock258.py` 5 组、`test_rate258.py` 42 边界 + 12 组 256 拍速率（争用跳过 43 次，无丢拍）、`test_wireless258.py`（12 编译载荷、524 拍、130/129 ACK）、`test_options258.py`（540+310）、`budget258.py`、`model258.py` 10 组 references 逐项一致（稳态 0/0，瞬态 ≤800 拍）、`holdout258.py` 与 W256 fresh 基线一致、`test_r1_w258.ps1`（560–582 UI + 720 往返）、`test_driver.py --w258` 全部通过；`verify258.py` 通过。W253–W256 重建哈希不变（`89347224…`/`a915fc1c…`/`d2486916…`/`403e5e35…`），W257 存档重建仍 `50e41c15…`。未实机验证；无法证实无线 delta 已消除，需真机用「单事件 Δ」对照 W256。

## W257 无线 SPI 中断优先级修复与驱动 1.39（2027-01-01，已撤回）

> **实机反馈（2027-01-01）**：W257 相比 W256 有线也变差，无线与有线的间隙都更多，无线 delta 未改善。默认驱动已回退为 1.38 / W256（`OrcusH20Config.exe` 恢复为 `52352c7e…`），W257 固件、更新器与 1.39 驱动仅保留作存档/对照，不再推荐。失效方向：降低无线 SPI 结束中断优先级到原厂值会让 SPI 服务被推迟，deadline 守卫跳过与报告间隙反而增加。

- 用户反馈 W256 无线模式「delta 太高」。源码/反编译核查：无线运动回调把采样累加到 `0x2300e044/e042`，只在 RF 发送函数 `thunk_FUN_23003fd0(9,…)` 返回 1 时清零；环形发送槽满时返回 6 并保留累加。W256 自适应每拍最多 8 次 SPI 突发且 SPI END 中断固定优先级 0x20，高于原厂无线/报告外设中断（原厂 ≥0x60），可反复抢占射频处理导致发送环积压、多个采样合并进一个 RF 报告，主机表现为每包 delta 变大。W257（协议 0x0245）仅在无线传输接管时保持原厂保存的 SPI END 优先级（常见 0x80），有线仍为 0x20；停止接管恢复保存值。自适应控制器、deadline 守卫、三次标记与各选项逻辑与 W256 相同。W253–W256 重建哈希保持不变。
- 驱动 1.39：`IsR1` 扩到 0x245，`R1Name` 增加 W257，Schema 0x245 适配自适应提示/说明；`MotionRate` 采样新增「单事件 Δ」（平均 |dx|+|dy| / 最大单事件）显示，用于核对无线 delta 分布。全部既有选项（逐拍/自适应/增益/门槛/相位/U/高级调节/填入建议值/恢复方向/采样）保留且测试覆盖。
- 产物：W257.hex SHA-256 `50e41c1510353e622c54ea330bdc420da58c432b00d521d1339888b9c5536a90`；更新器 `release/W257-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W257-EDGE-LAB-MOUSE-ONLY.exe` SHA-256 `896ad040bcfa2a13cf42ffcec8e041b1b217a3d8961f3fbac5fafa39f3498218`（内嵌明文 50e41c15…、Lab 模式 factory_mode=0、SHA256SUMS 通过）；驱动 `h20-driver/OrcusH20Config-W257.exe` 与默认 `OrcusH20Config.exe` SHA-256 `067c3e956716e8e6a6f134ef69f7a4874b90e06cc64a6729424a355412b1a314`。
- 离线验证：`test257.py`（192 厂内对照 + 120 运动 + 180 相位恢复等）、`test_priority257.py`（6 组优先级接管/恢复）、`test_adaptive257.py` 100 组、`test_lock257.py` 5 组、`test_rate257.py` 42 边界 + 12 组 256 拍速率、`test_wireless257.py`（12 编译载荷、524 拍、130/129 ACK）、`test_options257.py`（540+310）、`budget257.py`、`test_r1_w257.ps1`、`test_driver.py` 全部通过；`verify257.py` 通过。未实机验证；无法证实无线 delta 已消除。

## W250–W253 门控停滞看门狗 → 双标记自适应帧同步（2026-12-31 ~ 2027-01-01，均未刷写）

- **W250（0x023E）**：修复逐拍门控/自适应下光标完全不动（须断电恢复）的问题。根因是逐拍 07:40 暂停/释放写序列在特定时序下使传感器停止追踪；W250 增加停滞看门狗，页 8 w4 改为实时停滞深度（HW+116）。HEX `52bb8067…`，更新器 `cf124ab6…`，驱动 1.31。
- **W251（0x023F）**：改回倍率 1，空读或抬鼠时跳过暂停；自适应自动调整释放时刻。HEX `94ae6f0e…`，更新器 `9c2f1e4f…`，驱动 1.33。
- **W252（0x0240）**：自适应帧同步改用每拍两次 Bank 7 寄存器 0x07 帧标记读取调节周期（不再逐拍写 07:40 暂停/释放），保留连续/逐拍模式。建议相位 20、U 91、增益 2、门槛 24。HEX `c94fefd3…`，更新器 `921b665e…`，驱动 1.34。注意：其投票平衡存放在 HW+108，与队列 dispatch 计数冲突（模型 `dispatch252` 显示 2090 次空读），W253 已修复。
- **W253（0x0241）**：双标记控制器重构为有线 SOF 与 Crystal ACK 共用。修复：① W252 投票平衡与 dispatch 计数（HW+108）冲突，平衡移到 HW+64/66，dispatch 保留 HW+108；② X 轴反向两处成因——原厂 `00:5B=0x40` 轴寄存器写入点（0xe07f1ac/0xe07f8b6）加重试+读回守卫，无线携带位移累加（0xe072f46）由截断改 16 位饱和；③ 接管前互斥/待写配置档/SPI 忙完整门控与错误恢复（0x12–0x16）。周期写入生效延迟（约 1.5 µs/U）折算进标记比较点；同向第 6 次投票按 4 分计；连续 12 拍无法判断从起始 U 重新捕获。驱动 1.35 新增 SensorLock 页「填入建议值」「恢复方向」（重新初始化传感器并重新接管，配置保留）与采样反馈行「有效标记 N%」（早/晚票 ÷ 读取数，用于真机判定覆盖质量）。模型（真实 Thumb + 合成帧钟）：压力/名义/独立入口（真实 SOF/ACK 含回绕丢组重传）稳态 0 空读 0 多帧（19200–32000 拍），瞬态帧钟切换 ≤800 拍恢复；固定 U 对照 70/70。HEX `89347224…`，更新器 `release/W253-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W253-EDGE-LAB-MOUSE-ONLY.exe` `003e1483…`（packed_sha256 一致、stock_layout_equal=true、Lab 模式不自动刷写），驱动 `h20-driver/OrcusH20Config-W253.exe` 与默认 `OrcusH20Config.exe` SHA-256 `2722cf4d…`（W252 1.34 备份为 `OrcusH20Config-Previous-91246F2F.exe`）。新增实机验收探针 `research/W253-LAB/probe253.py`（只读页 8，输出锁定覆盖率/未判定/中心 U/END 相位）与验收手册 `research/W253-LAB/README.md`。全部离线验证；逐帧曝光、绝对延迟与 X 反向根因需实机确认，仍不宣称 SensorLock。详见 [W253 结果](research/W253-LAB/RESULTS.md)。

## W240B 热修复：SET 后 PRIMASK 被 NVM_WRITE 改写（2026-12-30，修复版未刷写）

- 用户实机 W240 + 驱动 1.24 报“应用失败：应用后传感器配置或接管状态不符”。实机复现（有线 W240，legacy 0x0164，高 DPI 1→2）显示 SET 后驱动报“诊断读取失败”，随后鼠标短时无响应；恢复后设备显示新 legacy 0x0264，说明 NVM 实际写入成功。仿真用真实 stock NVM（不 stub）确认旧构建 SET 后 `PRIMASK=1`。
- 根因：`cfg_set8` 用 r3 保存 PRIMASK，随后调用 `legacy_save`；原厂 `NVM_WRITE` 在拷贝后把 r3 改成奇数 MRAM 地址（约 `0xE1A72EF`），返回后 `msr primask, r3` 把 PRIMASK 设为 1，USB/HID 中断被禁用。设备过一段时间才恢复，驱动读回超时或读到旧状态。
- 修复（W240B，协议仍 0x0235）：`legacy_save` 的 push/pop 包含 r3；`cfg_set8` 用 `push {r3,lr}`/`pop {r3,pc}` 保持 8 字节栈对齐；NVM 写失败改为 `cbnz r0,locked`，也恢复 PRIMASK。`test240.py` 增加真实 stock NVM 路径断言 SET/arm 后 PRIMASK=0、NVM 记录正确（legacy=4）。修复版只通过离线仿真，尚未刷机验证。
- 产物：修复后 W240.hex / W240B.hex SHA-256 `c35f08cf0aa3e131044699f65270c40cb1d205b91403e074eaf2dfe5c646039b`；**推荐 W240B 更新器** `release/W240B-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240B-R1-NVM-LAB-MOUSE-ONLY.exe` SHA-256 `95ce4f445950da2fc5ae4a002e1b64bce48f431701d2ae9f691633a49b197434`；重建的 W240 更新器 `release/W240-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240-R1-NVM-LAB-MOUSE-ONLY.exe` SHA-256 `bca69703343a73b655daab8c1aec8d0f2a8c072143d17e34f493bddff1b7a4f9`。驱动 1.24 不变（`90d79a81…`）。**旧 W240 HEX `f5b091cd…` 与旧更新器 `b497c69d…` 是问题版本，请勿使用。**

## W240 旧调节字固件 MRAM 持久化与驱动 1.24（2026-12-30，未刷写）

- 用户要求把 W239 的 CPI Downshift、Set-down 平滑、死区、高 DPI 滤波真正保存到固件、断电后由固件自己保留。W239 旧调节字只存 RAM `0x230240A0/A1`，boot 清零；驱动 1.23 的主机侧重放不满足该目标。
- W240（协议 0x0235，仅鼠标）把 flags/highDpi 写入原厂 MRAM 槽 `0x1A72E0`。修正后的证据：stock 1.10 的原厂 profile 块为 `[0x1A7000,0x1A72D0)`（0x2D0 字节；`0x1A72C0` 仍在原厂块内），ORCUS 0.0.1.9 源码用 `0x1A72D0` 作 PERSIST，W240 使用其后的 16 字节槽 `0x1A72E0`（下一已知 owner `0x1A8000`）。使用的 stock 1.10 原厂函数是 `NVM_READ=0x0E0735C4` / `NVM_WRITE=0x0E0735E0`（`r0=offset,r1=buf,r2=len`，返回 0 成功；分发到内存映射 NVM 后端 `0x0E0847E4/0x0E08480A`，写要求 16 字节对齐）；ORCUS 0.0.1.9 源码的 `0x0E07359C/0x0E0735B8` 在 stock 1.10 是不同代码，已弃用。记录无 magic，实际写入 `[2]=flags`、`[3]=highDpi`、`[4]=flags^0xA5`、`[5]=highDpi^0x5A`；load 校验 NVM 读成功、两组互补和 highDpi<=4，失败保留 RAM（启动为零即默认）。
- 5 字节页 8 SET 把旧调节字存入 RAM 后调用 `legacy_save`；NVM_WRITE 返回非零时 SET 拒绝（注意 RAM 已先更新）。`hw_init` 在原厂启动钩子 `0xE080656` 清零后调用 `legacy_load`，所以开机后页 8 w11 立即显示持久化旧调节字；`legacy_load` 保存/恢复 r0/r3，不改变启动钩子返回值。arm 时 `legacy_apply` 再读 NVM 并写传感器寄存器（仅 word 非零时写，序列同 W239）。**W240 为代码空间不再检查旧调节逐项写寄存器的 WR 返回值**；只检查 NVM 读/记录校验与 SET 时 NVM 写返回值。
- 为代码池，W240 去掉页 6/7（连同此前 W239 去掉的页 2/3/4/5），只保留页 8、arm 10、stop 9 与无线 SET 15；页 8 把 accepted 移到 w3（HW+0x60）、旧调节字移到 w11（HW+0xA0），w2/w4..w10 保持 W239 硬件布局。W238 重传锚点修复在 W240 恢复但不带 W238 诊断计数；W236 控制器与 W237 参考保留。仍不等于 SensorLock。
- 产物（PRIMASK 热修复后）：W240.hex SHA-256 `c35f08cf0aa3e131044699f65270c40cb1d205b91403e074eaf2dfe5c646039b`；W240 更新器 `release/W240-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W240-R1-NVM-LAB-MOUSE-ONLY.exe` SHA-256 `bca69703343a73b655daab8c1aec8d0f2a8c072143d17e34f493bddff1b7a4f9`（`packed_sha256` 一致、`stock_layout_equal=true`、`hardware_validation=not performed`、`automatic_flash=false`，未运行）；另有 W240B 独立更新器 `95ce4f44…`。最初的 f5b091cd/b497c69d 为问题版本，见顶部热修复。
- 驱动 1.24：`IsR1` 扩到 0x0235；对 0x0235 `R1Reference()` 读页 8 并规范化为旧页 7 数组（`r[1]=w[2]`、`r[3]=w[2]`、`r[5]=w[9]`、`r[8]=w[3]`），`R1LegacyWord()` 读页 8 w11；`MeasureR1` 把 w3 显示为“接受参考”而非“错误”，旧调节从 w11 读取且不调用页 7 诊断；SensorLock 页头/说明/状态适配 W240。驱动 1.23 的 `w239-preset.txt` 主机侧自动保存/重放保持为 W239（schema 0x0234）专用，W240 不自动覆盖固件 NVM，避免旧主机预设夺走权威。文件 `h20-driver/OrcusH20Config-W240-1.24.exe`（`OrcusH20Config-W240.exe`、`OrcusH20Config.exe` 与 `release/H20-DRIVER-ENDGAME-UI/` 同步）SHA-256 `90d79a81273223966489f2d5dd004ca566edc6b2db4b5f01fb42af8d1511a0f9`；1.23 保留为 `release/.../OrcusH20Config-Previous-C2DCF9B5.exe` 与 `OrcusH20Config-W239-1.23.exe`。
- 测试：`test240.py` 通过（legacy=4：写入记录/断电新 RAM 启动 hw_init 载入 HW+0xA0/A1 后 arm 写寄存器/零记录跳过/真实 stock NVM 写路径后 PRIMASK=0；boot_init=2；hw_pages=9 页 2/3/4/5/6/7/11 拒绝、页 8=0x0235；factory_equal=192、ordinary=768、hard_recovery=16 等）；`test_wireless240.py` 通过（12 组 schema 560–565 载荷、5 字节 `14 5A 01 A4 03` 经中继、524 拍/送达 130/接受 129、页 8 w11 回读）；`test_driver.py --w240`、`test_r1.ps1` 12 组通过；W236–W239 重建摘要未变。修复版 W240/W240B 未刷写、未实机验证；MRAM 槽物理保持、hw_init 时 NVM 可用性、寄存器实际效果均待上机确认。

## 驱动 1.23：W239 设置跨启动自动恢复（2026-12-30）

- 用户报告 W239 开机后 CPI Downshift、Set-down 平滑、死区、高 DPI 滤波恢复默认。根因：W239 旧调节字只存 RAM `0x230240A0/0xA1`，boot 清零；与 R1 相位/U 参数一样是易失的，原厂非易失存储布局/保存 worker 尚未确认，因此本轮不改固件 NVM。
- 驱动 1.23 在 W239 APPLY 成功后把相位、U、增益、门槛、旧调节字、高 DPI 保存到 `%APPDATA%\OrcusH20Config\w239-preset.txt`；下次连接/开机读到 W239 且设备设置与保存值不同时，自动 `SensorStop → WriteR1(5字节) → SensorArm` 并回读，状态栏提示“已自动恢复上次 W239 设置”。应用全默认旧调节（flags=0、highDpi=0）会删除保存文件，不再自动恢复。W239 固件/更新器不变，无需重刷。
- 驱动 1.23：`OrcusH20Config-W239-1.23.exe`（同步 `h20-driver/OrcusH20Config.exe`、`OrcusH20Config-W239.exe` 与 `release/H20-DRIVER-ENDGAME-UI/`）SHA-256 `c2dcf9b52be0a5d9925c16e05e77b7f01dec6342c0acf8afea2caf7cfcfbf447`；1.22 保留为 `release/.../OrcusH20Config-Previous-8FC255B5.exe` 与 `OrcusH20Config-W239-1.22.exe`。`test_driver.py --w239fix` 与 `test_r1.ps1` 10 组 UI 通过。
- **限制**：这是驱动侧持久化，需要驱动连接鼠标时才能重放；未运行驱动直接开机时，固件仍使用默认值。真正做到脱离驱动断电保存需要后续确认安全 NVM 区与保存函数后再做固件版本。

## 驱动 1.22 修复 W239 应用后传感器配置误报（2026-12-30）

- 用户反馈驱动 1.21 在 W239 上提示“应用失败：应用后传感器配置或接管状态不符”。根因：W239 APPLY 后 `ApplyAll` 重新调用 `ReadSensorCfg()` 只读页 8，不带回页 7 w9 的旧调节字，而 `MatchesR1(afterCfg)` 对 schema>=0x234 会比较 `LegacyFlags/LegacyHighDpi`，于是把非零旧调节误判为不符。写入本身已由 `WriteR1` 校验成功。
- 修复：APPLY 后读回阶段对 W239 再读页 7 w9，回填 `afterCfg.LegacyFlags/LegacyHighDpi` 后再做 `MatchesR1` 与状态校验；W239 固件/更新器未改动，无需重新刷写。
- 驱动 1.22：`h20-driver/OrcusH20Config-W239-1.22.exe`（以及发布目录 `OrcusH20Config-W239.exe`、`OrcusH20Config.exe`）SHA-256 `8fc255b500b9de4212bfbe87e1c4856a3fa380134c244d3878f3e505255725ad`。1.21 保留为 `release/.../OrcusH20Config-Previous-764D4F6B.exe`；`h20-driver/OrcusH20Config-W239.exe` 因运行中的 1.21 进程锁文件未覆盖，请使用 `-1.22.exe` 或发布目录。`test_driver.py --w239fix` 与 `test_r1.ps1`（10 组 UI）通过。

## W239 R1 恢复高级传感器调节与驱动 1.21（2026-12-30，未刷写）

- 用户反馈 Advanced Sensor 的 CPI Downshift、平滑、死区、高 DPI 滤波不可调。原因是 W235–W238 的 R1 页 8 SET 只有 3 字节，固件不再存储/执行旧配置，驱动因此在 R1 下禁用这些控件；只点亮界面不会生效。
- W239（协议 0x0234，仅鼠标，未刷写）在 R1 页 8 SET 的 3 字节后追加 2 字节旧调节字：byte3 bits2–3 CPI downshift、bit5 Set-down 平滑、bits6–7 死区；byte4 highDpi 0–4。存于 0x230240A0/0xA1，页 7 w9 回读。arm 时由 `legacy_apply` 写传感器寄存器：downshift 修复 00:4E/4F/51/52 或禁用 05:44=45；平滑 0C:4D=02、18:54=02；死区 06:6B=00/3F；高 DPI 0D:4F=00/80/81/82 加 00:47=01；仅检查 WR 返回，不逐项读回，旧调节字为 0 时完全不写。固定传感器 FPS 不恢复（会与 R1 动态 U 冲突）。
- 为代码池，W239 去掉本地 GET 页 2/3/4/5（保留本地 6/7/8 与页 8 SET/9/10/15；无线 GET 6/7/8），且不包含 W238 的页 7 参考/空读诊断计数；W238 重传锚点修复与 W236/W237 控制/参考保留。W239 页 7 恢复 W237 布局，w9 为旧调节字。
- 产物：W239.hex SHA-256 `d74e89c79fb44b89a6c27b0a46c79eea6f91c3a632d064f528aae9a58f1e4241`；更新器 `release/W239-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W239-R1-LAB-MOUSE-ONLY.exe` SHA-256 `ee536dc02da6dde0472d32c1d50ccd9127c07c3ec07a78e6c1b1c924beb1dfed`（packed_sha256 一致、stock_layout_equal=true，未运行）。
- 驱动 1.21：`OrcusH20Config-W239.exe` SHA-256 `764d4f6b4f8ed271279bc31dd1b10f910d0a89e424028a2bcfd7ac6b185efc5d`；`OrcusH20Config-W238.exe`/1.20 保留，1.19/1.20 备份 `OrcusH20Config-W237.exe`、`OrcusH20Config-Previous-21831334.exe`、`OrcusH20Config-Previous-54CECF78.exe`。W239 下 LoadR1 读页 7 w9 回填并启用四项旧控件，APPLY 经 `PackR1Ex` 发 5 字节并读回验证；ForceFPS/chkSham/btnTiming/btnStudy 在 R1 下仍禁用。发布目录 `release/H20-DRIVER-ENDGAME-UI/OrcusH20Config.exe` 已更新为 1.21；`h20-driver/OrcusH20Config.exe` 因被运行中的 1.20 占用仍为 1.20，请用 `OrcusH20Config-W239.exe`。
- 测试：`test239.py` 通过（legacy=2：旧调节寄存器写与默认零跳过；hw_pages=7 验证页 2/3/4/5 拒绝）；`test_wireless239.py` 通过（12 组 schema 564 载荷 + 5 字节旧调节载荷经中继，页 7 w9 回读 0x03A4；524 拍/送达 130/接受 129）；`test_driver.py --w239`、`test_r1.ps1` 10 组 R1 UI 用例通过；W238/W237/W236 重建 SHA 不变。见 [W239 RESULTS](research/W239-LAB/RESULTS.md)。

## W238 参考重传锚点修复、诊断计数与驱动 1.20（2026-12-30，未刷写）

- 基于 W237 无线实机结果（命中 95.03%、参考覆盖 87.04%、连续空读段多）继续修复。W238 协议 0x0233，仅鼠标；控制器算法与既有已证伪路线不变。**未刷写、未实机验证。**
- 修复 `phase210.ref208` corrected 模式：ACK 同序号/同来源参考无论原始到达间隔长短都在更新锚点前忽略并计数，避免长重传先移动 HW+0x20/0x24/0x36 再被拒绝、连带损失后续参考。W237 短重传忽略行为保留。
- 在 stock RAM 结束地址 0x230239A8 之上的自由 RAM 0x23024080 增加诊断：RD+0 重传忽略、RD+4 节奏拒绝、RD+0x18 mode 3 全空读（含 4 拍活动窗口之后）、RD+0x1c 最近节奏拒绝残差（s32 µs）；启动清零 0x23024000–0x2302409F。页 7（W238）w0/w2/w6/w7 暴露这些计数；页 6 与 W237 相同；无线 GET 仅页 6/7/8（去掉 target 2 GET 页 4 以适配代码池，本地 GET 4/5 保留）。
- W238.hex SHA-256 `0914de0d8ea0253dbbec1a0df3d258aff90587294fa83c8e44ef629014ab1012`；`test238.py` 通过（含新增 `ref_diag=6`：长重传不移动锚点、残差 −200 µs、页 7 映射、6 次空读全计数）；`test_wireless238.py` 通过（12 组驱动 1.20 载荷经中继进入真实 Thumb，524 拍、送达 130、接受 129、重传忽略 130、节奏拒绝 0）。
- 驱动 1.20：`OrcusH20Config-W238.exe` 与 `OrcusH20Config.exe` 同 SHA-256 `54cecf780691746a1d782914beef94753466d01dd409667591c8f67f095885d1`（1.19 保留为 `OrcusH20Config-W237.exe` 与 `OrcusH20Config-Previous-21831334.exe`）；新增 W238 支持与 SensorLock 页诊断显示；`test_driver.py --w238`、`test_r1.ps1` 8 组 R1 UI 用例通过。已同步 `release/H20-DRIVER-ENDGAME-UI/`。
- 鼠标更新器 `release/W238-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W238-R1-LAB-MOUSE-ONLY.exe` SHA-256 `43d708e5c9a013bd45f338106b27133f8ff276aa9be89c730965a45940445a26`；`packed_sha256` 等于 HEX SHA-256、`stock_layout_equal=true`。未运行更新器。
- 回归：W237/W236 重建 SHA 不变；test237、test_wireless237、W236 regression236、W235 test235、R45 test45 通过。`rf237.py`/`analyze_rf.py` 已支持 0x0233 与 W238 诊断字段。见 [W238 RESULTS](research/W238-LAB/RESULTS.md)。

## W237 无线实测与驱动 1.19 无线读写（2026-12-30）

- 用户报告已手动刷 W237 并切回无线。首次只读仍有 wired 1：有线接口返回 W237 0x0232、mode 3、参考来源 USB，接收器 target=2 页 7/8 回 A4；拔掉鼠标线后 wired 0/receiver 1，接收器中继返回 0x0232/mode 3/src=RF，4 s 内 accepted 3920→9727、seq 递增，参数 20 µs/U=90/增益 1/N=40。接收器频表、配对未动。
- 43 s 运动触发窗口（evidence/rf-20261230-121408.json）：344,621 读全部解码、错误 0；hit 320,711 / miss 16,766，命中 95.03%，活动覆盖 97.93%；页 7 读 344,623、refs 74,987，参考覆盖 87.04%；END 相位中位 22 µs（2 s 采样 18–32）。5 s 分段命中 86.98–99.33%，U 始终 90、积分 0–407（快照）、异常跨拍 0、watchdog/溢出 0。未达到 ≥99.9% 等 SensorLock 判据；早段低命中伴随连续空读段多/参考覆盖低，不能把与 W236 基线 99.689% 的差异归因于固件。本轮不生成 W238，建议先补稳态运动对照（N=40/64）、运动中驱动采样、Raw Input 与独立帧龄。
- 驱动 1.19 无线：live_read237.ps1 显示接收器/W237/Crystal 8K/8000 Hz；OrcusDevice 只读 Receiver=true、0x0232、mode 3、20/90/1/40。可逆写入实机通过：stop→mode 0→只改 N=64（SET 14 5A 41）→GET 逐项一致→arm mode 3→stop→恢复 20/90/1/40→arm mode 3，读回一致；未改 DPI/消抖/配对/接收器频表。新增 wireless_r1_test.ps1 与 wireless_sample.ps1；运动中 2 s 驱动采样因鼠标静止尚未取得。
- 离线：build237 重建 SHA 仍 dc79f934…；test237、test_wireless237（含 parse6/7/8 往返）、新增 test_analyze237（坏样本标无效）、test_driver --w237、test_r1.ps1、regression236、test45 全部通过。驱动源码未改，未覆盖发布 EXE（21831334…）；临时目录重编摘要 fb239984…（PE 时间戳差异）。证据见 research/W237-LAB/evidence/ 与 RESULTS.md。

## W237 无线参考与配置器 1.19（2026-12-30）

- W236 无线实机 43 s，RF 参考增量 80578，命中 99.689%，344418 读全部解码。静止时参考可能停更，未证明帧锁。R45 固定 2480 MHz 未改动。
- W237 0x0232 按 ACK 相位重建参考节拍，修复无线页 8 长度，支持页 6。首次上机结果见上节。驱动新增 SensorLock 页及参考增量采样，实机无线只读 W236 通过。见 [结果](research/W237-LAB/RESULTS.md)。
- W237.hex SHA-256 dc79f934067659b7eba7b0d9daef2e36053fa304ae462798fa091f3833a13f91。鼠标更新器 591b1b5856836b26768cb3428ada004f6af602cf41b0713f3a894e7e250ba7dc。packed_sha256 一致，stock_layout_equal=true。OrcusH20Config.exe 21831334ef12565938d41b8aa366bc20aa87c0e4ef2e634f590f33010b5dc094。原版备份在 h20-driver/OrcusH20Config-Previous-AC5D78931520.exe。

## W236 有线实测（2026-12-30，未达到 SensorLock 判据）

- 用户刷后协议 0x0231，自动接管成功。加入后台运动触发，低活动窗口单独保留。20 µs、U=90、增益 1，40/64 拍各 40 s，640,673 读全解码，错误、跨拍、溢出和看门狗均为 0。命中率 97.34% / 97.38%，端点忙 36.97% / 4.54%。16 个段末均未见积分触底，实际运动序列不一致，无法确定门槛因果。未测帧龄或同步 Raw Input。
- 已恢复原厂传感器配置和默认参数 20/90/1/40，mode 0。后续建议固定 64 拍交替比较增益 0/1。见 [实机结果](research/W236-LAB/RESULTS.md)。未修改 HEX。

## W236 R1 单拍空读确认与运动门控（2026-12-30，未实机验证）

- 仅鼠标 0x0231，默认自动接管、END 20 µs、U=90、增益 1、强位移门槛 40 拍。弱运动不调节，空读等待下一拍确认。页 8 可调 8–248 拍，页 6 新增非零位移、合格空读和长空读段计数。
- 离线通过 W225 22 项、W235 固件与往返、W236 24 组和主机往返。3% 随机空读模型下多帧从 82 降至 11，平均帧龄从 61.83 增至 67.22 µs，尚未证明锁相。见 [W236 实验](research/W236-LAB/README.md) 和 [离线结果](research/W236-LAB/RESULTS.md)。
- W236.hex SHA-256 c9200cb328b1a10e84666bb42091442f0516950797ab65f531f9d17d747db5fa。release/W236-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W236-R1-LAB-MOUSE-ONLY.exe SHA-256 4c45efcabf0a26a31427a26513da28bbc048630fdb289680322ae0204e099c86。已核对 packed_sha256 和 stock_layout_equal=true。未运行更新器，待手动刷写。

## W235 有线实测（2026-12-30，未达 SensorLock 判据）

用户手动刷写后协议 0x0230，自动接管成功。六点共 1,922,018 读，20/40 µs 端点忙 3.56%/74.82%，不能据此确定 IN 时刻。20 µs 命中 96.59%，控制器偏置近下限。加测增益 2/3 未见改善。60/40 µs 主机非零事件约 5824/5888 Hz，20 µs 前台误点击中断已排除。用户主观正常。arm、stop 各一次拒绝后 reinit 恢复。结束已回放原厂并确认 mode 0、默认 32/90/1，未改 HEX。见 [实测和原始证据说明](research/W235-LAB/RESULTS.md)。

## W235 R1 鼠标实验固件（2026-12-30，未实机验证）

- 协议 0x0230。W225 框架内单次 Bank 7 读 7 B，运动门控 Q15 σ-Δ 条件写 07:42。默认 END 32 µs、U=90、步长 1，自动接管。页 8 可扫参，另记 USB busy、活动空读、命中及有效参考。
- 离线通过 W225 regression.py 22 项、W235 固件 23 组和主机往返。条件模型默认后 8,000 拍有 6 次空读和 6 次多帧，平均帧龄 14.82 µs。未证明零丢帧。刷前 GET 8 仍为 W234b。用户手动刷写后先扫 END 相位。见 [实验记录](research/W235-LAB/RESULTS.md) 和 [操作说明](research/W235-LAB/README.md)。
- W235.hex SHA-256 5fd07a553e4cecc13c8f4c4490ac444cdfced00f94f2cebf0f36a07c2fecda50。release/W235-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W235-R1-LAB-MOUSE-ONLY.exe SHA-256 94afd93dc6ab0d058b8e702df021521e34cf6b168c9848f877456ac8afd6e8f8。packed_sha256 一致，stock_layout_equal=true。未运行更新器。

## W234b 探测读鉴相与 07:42 写窗口诊断固件（续 W234，未实机验证）

[实验说明](research/W234-FRAME-LAB/README.md) · [更新器](release/W234B-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-LAMZU-ORCUS-H20-8K-Mouse-W234b-PHASE-DETECTOR-LAB-UPDATER-MOUSE-ONLY.exe) · [主机工具](research/W234-FRAME-LAB/probe234.py)

- **目的**：验证 R1（`07:42` σ-Δ 锁相 + 探测读鉴相）的三项前提——3 字节部分突发读是否暴露且清除 MOTION bit7、随后的 7 字节正式读是否仍保留该帧 ΔX/ΔY、Bank 7 与 Bank 0 突发输出是否一致，以及帧完成边沿后写入 `07:42` 的安全时间窗口。
- **固件（`W234b.hex` rev2，SHA-256 `3219a52056dcfb2eaee427c5a2d6b1ee8d8f7f30fac2bc880d546b3fdc6d8694`，协议 `0x022F`）**：基于首轮 W234b `op 5` 实机数据（[`15-burst-pair-moving.json`](research/W234-FRAME-LAB/evidence/15-burst-pair-moving.json)）发现**真正的 MOTION 位是 `RX[1]` bit7（`0x24↔0xA4`），而非 `RX[2]`（固定 `0xBF`）**，且 **3 字节部分突发读会同时清掉 MOTION 锁存和随后 7 字节的 ΔX/ΔY**（38/38 Bank0 + 49/49 Bank7，若无新帧到来则 7B 读回 `0x24` 且 Δ=0）。rev2 已将 `op 6` / `op 7` 与 `probe234.py` 的 bit7 判读修正为 `RX[1] bit7`，待刷写复测 `op 6 / op 7` 并验证 **CS 保持低电平内连续读**（3B 不拉高 CS → 补读 4B 拿 Δ）。
- **离线验证**：`test234.py` 与 `test_host234.py` 全部通过；rev2 更新包 SHA-256 `3d408cc41115b6d1309c550f3cdfa0ac6e6fd244f6e10d48d702763f2e2070ef`，`packed_sha256 == W234b.hex SHA-256`、`stock_layout_equal=true`。**rev2 未刷写、未实机验证。**

## W234 仅固件帧寄存器观测与 07:40/07:42 时序实验

[实验说明与判读](research/W234-FRAME-LAB/README.md) · [更新器](release/W234-MOUSE-1.10-CUSTOM-UPDATER/ORCUS-H20-W234-MOUSE-ONLY.exe) · [主机工具](research/W234-FRAME-LAB/probe234.py)

- **目的**：不用示波器，在定制 PAW3955 上寻找"每帧变化一次"的可读寄存器作为帧相位观测源，并直接检验 `07:40=41→40` 是否停/启帧引擎。这是 W228–W233 位移节拍对照的前置问题，决定后续仅固件逐帧曝光走"固定相位触发"还是"`07:42` 相位锁"。
- **固件**：协议 `0x022E`，原厂运动热路径 100% 不变；只在有线 HID 命令期间（最长约 70 ms）接管 SPI 做轮询读，记录值变化的 GRTC 时间戳。五个操作：扫描、保持 `07:40=41`、边沿同步脉冲、写 `07:42`/`06:53`/`06:62` 测周期、寄存器扫描。SPI 接管/恢复逐条复制实机验证过的 W193+ 序列；写过传感器配置的操作退出时强制回放原厂配方。
- **离线审计修掉上个草稿的五个实机缺陷**：Bank 0 跳过 bank 选择导致 op 1/3 扫描落在 Bank 7；`xfer` 超时路径 `bl reset` 覆盖 LR 造成 HID 线程死循环；Bank 0 重试计数器被 `wr` 覆盖造成无限重试；`claim` 不中止在途原厂 burst、STOP 后不重新 ENABLE；Bank 0 写失败仍回放。另修正 `probe234.py` 请求/响应偏移一字节、A3 拒绝帧的长度检查。
- **离线验证**：`test234.py` 16 组（192 原厂事务一致、11 项拒绝、未就绪、在途 burst 中止、op 0–4、SPI 超时清理、Bank 0 失败不回放、回放失败状态 6、reinit），`test_host234.py` 主机工具 HID 帧 → 真实 Thumb 固件 → 主机解析往返。模拟判据：若 `07:40` 脉冲重触发帧引擎，四个相位下释放到首边沿恒定（97 µs），否则随相位变化（53→108 µs）。
- **实机结果（W234 已刷入，有线）**：[RESULTS.md](research/W234-FRAME-LAB/RESULTS.md)。原厂 `07:42=25h、06:53=06:62=1`；实测步长 **1.36 µs**（非公开模型 1.25），原厂帧率已在 **~20 kfps 物理下限**（每 8K 报告 2.27 帧）。Bank 0 `0x07`/`0x17` 逐帧变化可作帧边界标记；`0x02` 不是标准 Motion 寄存器。**`07:40` bit0 是帧引擎停/启控制**：保持 `41` 期间 16/16 次零更新；`41→40` 释放后首个边沿恒在 ~100 µs 且与相位无关（20/20）→ **释放重置帧相位**。锁存到首帧完成 **L_latch ≈ 105 µs ≈ 2 帧**；停顿只发生在 `0x17`≈31–42 的未收敛态（原厂回放后偶发），正常态 0/25。Bank 7 镜像 Bank 0 数据寄存器，突发读可在 Bank 7 进行。
- **可行性结论**：8 kHz 每拍整帧重启在当前 SPI/ISR 架构下差 7–10 µs，不可行；4 kHz 可行但劣于原厂。W202–W233 硬件路径读到的是上一拍帧（重启后 44 µs 即读）、运行窗口 101 µs ≈ L，这解释了跨周期。剩余路线首选 `07:42` σ-Δ 锁相 + 探测读鉴相（R1），需先用 W234b 实测部分突发读的锁存语义。

## W233 有线固定脉宽实验 · 配置器 1.18

[实验说明和回退](research/W225-LAB/W233.md) · [驱动](h20-driver/OrcusH20Config-W233.exe)

在 W232 基础上整体平移两笔事务 4 µs，保持间隔 24 µs。新增四档读取点、调相补偿和分组比较。仅离线验证，未刷写，尚未证实逐帧曝光。Crystal 无需更新。

仅针对 LAMZU ORCUS H20 8K 鼠标（USB `37B0:0042`）与配套 Crystal 8K 接收器的独立实验项目。升级包沿用 SuperLamzu 0.0.1.9 基线；硬件验证状态以每次说明为准。

## [2026-12-29 · W230 纯固件触发不写对照与 W230 驱动 1.15]

- **W230 对照设计**：A 组继续每拍写 `07:40=0x41→0x40`；原 B 槽改为 C 组，把两次 `07:40` 写替换为 `40 00` 只读事务，其余 Bank 切换、运动读取和回 Bank7 不变。协议 `0x022A`，W229 的无线页 8 16 字节修复保留。这样可与 W228/W229 的 B 组（写 `40→40`）一起区分“bit0 上升沿”与“写动作本身”。详见 [W230.md](research/W225-LAB/W230.md)。
- **驱动 1.15**：识别 `W230`，W230 的对照复选框显示为「C 组 · 不写 07:40」；PulseStudy 每次 12 秒采集追加一行机器可读的 `pulse-summary.csv`（含 A/B/C 组、条件、p3/p4、固件计数与 valid）；新增 `research/W230-LAB/pulse_compare.py` 做离线中位数比较。新 EXE 为 `OrcusH20Config-W230.exe`，同时更新 `release/H20-DRIVER-ENDGAME-UI`。
- **离线验证**：`test230.py` 通过 15 组 A 路径与 W229 逐项相同、C 组只替换两个 07:40 事务、W229/W228 镜像不变及 195/98/39/192/768 等既有回归；`test_wireless_cfg.py` 覆盖 W230 中继 SET/GET；`test_driver.py --w230` 与 `W229-LAB/verify_driver_wireless.py` 验证编译后 EXE 的请求字节进入真实 W230 Thumb 固件。W230 的 A/C 实机判读仍需用户在有线 8K 下采集；未刷写，不宣称固件曝光已成立。

## [2026-12-29 · W229 无线页 8 配置修复与 07:40/曝光验证边界]

- **修复“无线模式应用传感器配置失败：传感器配置读回不符”**：根因是 Crystal 原厂 target 2 中继按 `q[4]` 扫描并裁掉尾零，旧页 8 SET 只声明 8 字节，位于 `q[15..16]` 的 flags/fpsId 没有转发；W222–W228 鼠标入口还把长度 8 编入 target 校验。W229 接受远程页 8 SET 长度 16，驱动 1.14 只在无线带载荷 SET 时声明 16 字节（GET/停止/接管/有线维持 8）。旧固件经无线修改会得到明确的“需要 W229”错误；无线写入平滑、固定帧率、抗抖/死区、高 DPI 滤波与 B 组开关需要新鼠标固件。
- **保留并复核无示波器 A/B 研究**：W229 的 A/B DMA 时序与 W228 一致；仍只有“A 41→40 / B 40→40”可测上升沿差异，不能分离写动作本身，更不能凭主机位移或固件读回证明每次 USB 上报对应一帧新曝光。报告 [W229.md](research/W225-LAB/W229.md) 记录固件中继裁剪证据、07:40 已知边界、主机/固件计数能验证的层级与需要独立光学参考的剩余路径。
- **离线验证**：`test_wireless_cfg.py` 回放真实 W228/W229 Thumb 入口与接收器裁剪，`test229.py` 通过 15 组 A/B 600 次 DMA 启动、W228/W227 镜像不变、195 组配置、98 个 ACK 时序、39 个读回故障及全部既有回归；`h20-driver/test_driver.py --w229` 与 `research/W229-LAB/verify_driver_wireless.py` 验证编译后 EXE 的请求字节可经中继模型进入真实 W229 固件并正确回读。生成 `release/W229-MOUSE-1.10-CUSTOM-UPDATER` 与 `release/W229-R45-1.10-CUSTOM-UPDATER`，未刷写、未实机验证无线配置。

## [2026-12-29 · W212/R41 实机修复服务延迟门限 + 无线到达率实测提升]

- **实机发现 W211 回归**：W211 合并 EARLY-PUBLISH 后，有线 30 s 只读实测服务差从 W210C 的 32–49 ticks 后移至 151–174 ticks（约 9.4–10.9 µs），超过 `slew208` 原 96 ticks（6 µs）门限，相位校正被全部拒绝（short/long=0，阶段跨周期 2）。离线模拟此前只提示该风险，实机确认了失效。
- **W212 修复**：仅把服务差门限 `cmp r0,#96` 改为 `cmp r0,#192`（12 µs，1 字节 0x60→0xC0），覆盖实测 151–174 ticks 并保留余量；超过 192 ticks 仍拒绝，不改外设写序与保护。离线全套（鼠标 11 组、主机 11 项、接收器 3 组）通过；`test_copy8` 证明相对 compact 基线仅此 1 字节差异。
- **实机验证**：通过原厂封装升级器刷入 W211、再刷入 W212（保留 W210C/STOCK 回退包）。W212 有线 30 s：7999.9 Hz、阶段跨周期 0、错误/恢复 0、CC5=89、服务差 151–170 ticks、校正 short=15113 / long=1815，相位闭环恢复。无线 15 s 主机到达率（持续移动，同一工具）：6605.562 Hz → **7389.345 Hz**（+11.9%），>250 µs 间隙 19105 → 5826，最大间隙 68133.1 → 2659.8 µs。均为真实主机 Raw Input 到达率，不是 USB 总线速率或物理曝光到 USB 延迟。
- **仍未解决的真实无线问题**：无线 30 s 中继遥测逻辑帧率 7648–7669 Hz，但阶段跨周期 9902–10368（约 11–12%）、服务拒绝 105589–107230、鼠标端 `ref/seq/source/age` 恒 0（无线双向相位闭环未生效）。已把全部现场证据写入 `release/W212-R41-EXPERIMENTAL/LIVE-W212-EVIDENCE.md`；下一步需在 `ack208`/`ref208` 拒绝分支加只读诊断位掩码定位具体门限，不能宣称无线 8K 稳定或完成光学 SensorLock。
- 生成 `release/W212-R41-EXPERIMENTAL`（含单文件 `Panel/Orcus212.exe`、鼠标/接收器固件升级器、Recovery/Previous，不打 ZIP），不自动刷写、不绕过固件保护。

## [2026-12-29 · W211/R41 关键路径合并、控制面板修复与单文件面板]

- 基于 W210C/R41 合并三项已独立离线验证的鼠标关键路径优化（`research/W211-R41-LAB`，源自 `DOT-W210C-FAST0-COPY8-COMPACT-LAB`）：FAST0 phase0 跨周期快路径（48 例差分、phase0 少 4–5 条虚拟指令）、42 字节 compact COPY8（152 个 8 字节用例少 15 条虚拟指令，原生普通堆容量/复用不变）、EARLY-PUBLISH（144 例差分，phase1 发布前少 15 条虚拟指令、总计 -1 条）。外设写序、阶段计数、诊断分类与所有保护门限不变；接收器 R41 逐字节不变。
- 控制面板 `Panel/Orcus211.exe`（PyInstaller 单文件）修复：无线中继无响应不再误报协议版本错误、接管/停止后时序快照竞态不再吞掉成功状态、控制结果不确定时锁定控制按钮直至只读刷新、把反馈参考龄与阶段跨周期计数如实标注（不冒充光学曝光或 USB 总线速率）、新增 3 秒有线帧计数自检与主机时间上下界。集成 `w167_diag.py` 的回绕/重叠读窗防护（11 项单测通过），并同步更新 `test_compare.py` 断言。
- 曾试验 R42 接收器 1 kHz 扩展 ACK 与放宽鼠标参考窗口，因 `test_loop` 检出会误接受丢一拍 ACK 的序列而拒绝合并；无线反馈占空比的收益仍无同钟实测依据。无线 6606 Hz / 有线 7663 Hz、阶段跨周期与真实曝光到 USB 延迟仍待实机同钟验证。
- 离线回归：鼠标 10 组、主机监视器 11 项、接收器 3 组、单文件面板冒烟与升级包载荷逐字节校验全部通过。生成 `release/W211-R41-EXPERIMENTAL`（无 ZIP），保留 `Recovery/` 与 `Previous/` 回退包。`manifest.json` 保持 `physical_tested=false`、`exposure_lock_verified=false`；本次发布前未刷写设备。

## [2026-12-29 · W206 鼠标无线模式启用硬件 SensorLock + R39 接收器 CRCOK 硬件 RF 捕获实验]

- W206 鼠标（基于 W205）：移除 `hw_auto_worker`/`hw_arm_a` 对无线传输标志 `0x2300E70C`（TRANSPORT）的屏蔽，无线模式也自动启用硬件 SensorLock（TIMER131/DPPIC133/SPIM130 硬件触发读）；保留 mode 2 中断保护、0x10 重试、自动开启与诊断。离线回归 `test206.py` 通过：auto_start 8（含 wireless 接管成功）、register_guards 25、realign 21、factory_equal 192、`768/16/1/3/2/6/2/2/3/4/1`。发布 `release/W206-R38-EXPERIMENTAL`：`W206-CPURAD.hex` SHA-256 `3f819708bb9536512ec3d7f83664e2e8cfac09100e1c9e1b65bd5023d2705a49`，`ORCUS-H20-W206-MOUSE-ONLY.exe` `ea5a76e467772234ac9ab6f417dd112a9d495426284d8c2bea17fe4e50c1b69a`。**未实机验证无线模式。**
- R39 接收器（基于 R38 软件 SOF/RF 反馈）：新增 R17C 的 CRCOK 硬件 RF 捕获——在 0xE0B1B50 放置守卫式 setup（检查位图/CHEN/PUBLISH/SUBSCRIBE/分频，申请 DPPIC020 ch3，RADIO PUBLISH_CRCOK → TIMER020 SUBSCRIBE_CAPTURE[7]），R38 tail 的软件 TASKS_CAPTURE[5]/CC5 替换为 CC7 硬件捕获（读后清 CC7），其余相位/租约/ACK 反馈逻辑不变；setup 失败时 CC7=0，tail 范围检查拒绝样本（无 RF 反馈，原厂链路不变）。离线 `test39.py` 通过（setup 成功/10 种冲突不申请、tail 读 CC7 非 CC5）。发布 `release/R39-CRCOK-RECEIVER-EXPERIMENTAL`：`R39-CPURAD.hex` SHA-256 `a919ee91888254f4af8a09bff34a77cc94bcd3ae82d595add9010e37d1aaff8b`，`CRYSTAL-8K-R39-RECEIVER-ONLY.exe` `60c2be1da725814355126d71953d3fa2ed574c90e8422c4502ab8817f8f1ee02`。**model_only，未实机验证；Recovery 含 R38 与 STOCK-receiver.exe。**

## [2026-12-29 · W205 边界修复：mode 2 失步恢复失败防中断风暴、自动启动重试 0x10]

- 基于 W204（实机已验证自动开启正常：auto_remaining 1→0、mode=3、60 秒 479046 帧、decoded==frames==callbacks、errors=0、7981.9 Hz）。
- 修复 1：`hw_realign` 再次失步进入 mode 2 时，清 SPIM EVENTS_END/STOPPED/STARTED 并写 INTENCLR `0x308=0xFFFFFFFF` 禁用 SPIM 中断，避免 END 事件挂起导致中断风暴、stop 命令无响应；stop 时 `stop_b2` 重新写 INTENSET=4 恢复。
- 修复 2：自动启动把 status `0x10`（`hw_arm_a2` 接管前发现 E1F1 被原厂线程抢占）纳入重试，不再直接放弃；`w167_diag.py` 的 `arm()` 同步对 0x10 重试。重试窗口仍为 255 次 × 250 次分发（约 8 秒）。
- 离线回归 `test205.py` 通过：auto_start 8（新增 busy10 抢占重试用例）、realign 21（新增 mode 2 中断禁用断言）、factory_equal 192、`768/16/1/3/2/6/2/2/3/4/1`。
- 发布 `release/W205-R38-EXPERIMENTAL`：`W205-CPURAD.hex` SHA-256 `4078088d367d292f6c19dcf5c0dfa555a413025304f0a014da5b978bf04d641c`，`ORCUS-H20-W205-MOUSE-ONLY.exe` `e30b0cbf5d980d970c0bd16389d103e356dbe7b5979c43529112f4b59067bfde`。**待用户按需刷入验证。**

## [2026-12-29 · W204 修复 W203 更新后无法启动：移除启动早期 GRTC 读取]

- W203 更新失败原因：`hw_init` 在启动早期（`0xE0805EA` selector==2 初始化阶段）读取 GRTC `0x5F99C770`，此时该外设尚未就绪/存在总线故障风险，导致刷入后无法启动、升级器校验/重启失败、鼠标不可用。
- W204 基于 W202：`hw_init` 恢复为只写内存（`HW+0x30` magic、`HW+0x70=0xFF01`），不访问任何外设；启动路径与 W202 完全一致。
- 默认自动开启保留：首次运动任务分发后等待约 3 秒，再完成 1 次分发即接管（无需 32 次连续分发）；重试预算 255、间隔 250 次分发（约 31 ms，窗口约 8 秒），status `0x12/0x13/0x17` 自动重试。
- `w167_diag.py` 保留 `wait_active()`（monitor/compare 等待自动启动最多 20 秒）与 `0x12/0x13/0x17` 重试；README/Recovery 说明恢复步骤。
- 离线回归 `test204.py` 通过：auto_start 7、recipe_equal 7、deferred 9、register_guards 26、repeated_stop 50、takeover 18、wrap_stats 5、route_order 10、realign 21、diagnostics 5、factory_equal 192、`768/16/1/3/2/6/2/2/3/4/1`。
- 发布 `release/W204-R38-EXPERIMENTAL`：`W204-CPURAD.hex` SHA-256 `03edcd25a99049ac61510f4616bd2a188cd4904c77efbfb680a4b4ab858dd5cc`，`ORCUS-H20-W204-MOUSE-ONLY.exe` `27232b2e0f52a5e4f22316af02824cdaa3377dc89d13b9a5ed3bb2d544c69e22`。**待用户恢复后实机验证。**

## [2026-12-29 · W203 优化默认自动开启：上电 GRTC 计时、加长重试窗口、诊断等待自动接管]

- 基于 W202（GPT 完成：默认自动接管、抬起暂停、IRQ418 延迟解码、5 相时序 32/352/672/992/1536/2000、原厂 DMA 缓冲、GPIO 软件片选、DF78 抑制）。
- `hw_init` 在 boot 记录 GRTC（`0x5F99C770`）到 `HW+0x74`：上电 3 秒后首次移动完成 32 次原厂运动分发（8 kHz 下约 4 ms）即自动接管，无需再等“首次移动后 3 秒”；若 boot 时 GRTC 为 0 则退回首次样本计时。
- 自动启动初值 `0x70=0xFF20`：重试预算 5→255、重试间隔 17→250 次分发（约 31 ms，窗口约 8 秒）；status `0x12`（首笔同步写失败）也加入自动重试（原仅 0x13/0x17）。
- `w167_diag.py`：新增 `wait_active()`，`monitor`/`compare` 在自动启动等待中最多等 20 秒（需移动鼠标）；`arm()` 对 `0x12/0x13/0x17` 重试；README 补充接管期间主机写传感器配置可能不生效的说明。
- 离线回归 `test203.py` 通过：auto_start 7、recipe_equal 7、deferred 9、register_guards 26、repeated_stop 50、takeover 18、wrap_stats 5、route_order 10、realign 21、diagnostics 5、factory_equal 192、`768/16/1/3/2/6/2/2/3/4/1`。
- 发布 `release/W203-R38-EXPERIMENTAL`：`W203-CPURAD.hex` SHA-256 `eda49bfeb73caf95a6e9c028ddd223b78acc6c5bc20e23221c13952647c5df50`，`ORCUS-H20-W203-MOUSE-ONLY.exe` `a71c5a92c34475fb1ae4ffbaae978888b26dae23a00788627d46c1f6943e9e3c`。**待用户实机验证自动接管/光标/stop。**

## [2026-12-29 · W195 逐帧 C0 41→C0 40 + Bank 切换，保留原厂 DMA 缓冲与诊断]

- 基于 W194：同步配置写入结束时保持 Bank07（首帧 FF07→C0 40 后不回 Bank0）。
- 逐帧 5 相全部使用原厂 DMA 缓冲 TX 0x2FC0E800 / RX 0x2FC0E814（TX 指针均 4 字节对齐）：
  CC0=32 C0 41(+0x00,2B) → CC1=96 C0 40(+0x04,2B) → CC4=752 FF 00(+0x08,2B 切 Bank0) → CC3=900 16 00×6(+0x0C,7B 读, RX+0x00) → CC5=1400 FF 07(RX+8=0x2FC0E81C,2B 回 Bank07)。
- TIMER131 CC0/1/3/4/5 全部路由 SPIM START CH0，CC2=2000 清计数保持 125µs；每个 END GPIO P0.07 拉高、延时约 0.5µs 后拉低；门禁 RX[2]&0xF7==0xB7，解码 0xE07EEE0(RX+1,6)。
- stop/reinit 先切 Bank0 再用原厂 0xE07F311 重放恢复；诊断页 4/5/6、snapshot/compare、stats 保留。
- 离线回归 test195 通过：diagnostics 5、factory_equal 192、768/16/1/3/2/6/2/2/3/4/1。发布 `release/W195-R38-EXPERIMENTAL`：`W195-CPURAD.hex` SHA-256 `0a677f6cdce83eaf798cc6121a284f67f13287d0fc618d7a3f990c40fda31f8f`，`ORCUS-H20-W195-MOUSE-ONLY.exe` `f10c0b50b5572c36bbf60103b21ec453208d480d1613dd69a7beffeab38f22b1`。**待用户验证 feed/decoded/光标/stop。**

## [2026-12-29 · W194 逐步恢复 SensorLock：写回同步配置，保留原厂 DMA 与 Bank0 7 字节读]

- 基于 W193（原厂 DMA 缓冲 TX 0x2FC0E800 / RX 0x2FC0E814、硬件触发、GPIO 软件片选、DF78 抑制、诊断页 4/5/6 与 snapshot/compare）。
- W194 第 1 步：arm_a 在接管前用原厂 WR 0xE06DABC 写同步配置：FF0D→0D:48=FC、FF06→06:53=03/06:62=03/06:6D=8F/06:6E=70、FF07→07:42=19、FF00→FF07→C0 40 首帧、FF00 回 Bank0；任一笔失败则 feed 返回 a3/0x12 不接管。逐帧暂不发 C0 41/C0 40、不切 Bank；读仍为 Bank0 7 字节 TX 16 00×6（原厂 DMA 缓冲），门禁 RX[2]&0xF7==0xB7，解码 0xE07EEE0(RX+1,6)。
- stop/reinit 通过原厂 0xE07F311 配置重放恢复原厂传感器配置，TIMER130 在重放后重启。
- 离线回归 test194 通过：diagnostics 5、factory_equal 192、768/16/1/3/2/6/2/2/3/4/1。发布 `release/W194-R38-EXPERIMENTAL`：`W194-CPURAD.hex` SHA-256 `3c5a9134cd5bd15ad12d1c904ea6dd53ad8f9f11613013d1ae9969edc5dcdef3`，`ORCUS-H20-W194-MOUSE-ONLY.exe` `798f63af84ba2ecdfebcdb15252c5eadc84a1a4bf13252ad9891daa98c1d3a6c`。**待用户验证 feed/decoded/光标/stop。**

## [2026-12-29 · W193 使用原厂 DMA 缓冲 0x2FC0E800/0x2FC0E814，硬件读 RX 合法]

- GPT 在 W192 基础上完成 W193：根因是原厂 SPIM EasyDMA 使用固定 DMA 可见 RAM 缓冲——TX `0x2FC0E800`、RX `0x2FC0E814`；此前 W185-W192 用 `0x23024000+` 普通 RAM 作 DMA 缓冲，SPIM 读回的 RX 是无效/残留数据（因此 RX[2] 始终非 B7/BF）。
- W193：arm_a 校验 `[0x2300BB7C]/[0x2300BB78]` 指向上述原厂缓冲；arm_b 把 TX 0x16+6×00 写到 0x2FC0E800、SPIM TXD.PTR/RXD.PTR 指向原厂缓冲；ISR 从 0x2FC0E814 读 RX，门禁 `RX[2]&0xF7==0xB7` 后调用 0xE07EEE0(RX+1,6)；保留 GPIO 软件片选、TIMER131/DPPIC133 触发、DF78 抑制、stop/reinit 恢复。
- 实机：`feed a0`，`feed_rx` 例 `FF A4 BF FF FF 00 00` / `FF 24 BF 00 00 00 00`，`RX[2]=BF`；`decoded` 与 `frames` 同步增长（648→99230），`stop` 正常返回。W193 目前不写同步配置、不切 Bank，仅完成硬件触发原厂运动读闭环；曝光锁定尚未启用。
- 回归通过：diagnostics 5、factory_equal 192、768/16/1/3/2/6/2/2/3/4/1。发布 `release/W193-R38-EXPERIMENTAL`：`W193-CPURAD.hex` SHA-256 `ca2906405aff81f8377861afd0994b5b5cfe7570d5aa17011627563ab4866bd2`，`ORCUS-H20-W193-MOUSE-ONLY.exe` `f4847266e8a1fb96fd5768089c3e9723f69fce8c5afed6da56c5691a6dbeb294`。

## [2026-12-28 · W192 改用 GPIO 软件片选 + 硬件定时触发原厂 Bank0 7 字节运动读]

- W191 实机（不写传感器配置、纯硬件触发、硬件片选 PSEL.CSN=7）：feed a0、stats 稳定（frames 650→67271、errors=0、last=0x00100707）、stop 正常；但 RX=`10 EC D9 C9 D9 75 6D`，RX[2]=0xD9 仍非 B7/BF。结论：传感器配置写入不是根因，问题在 SPIM 硬件片选 PSEL.CSN=7 路径；原厂使用 PSEL.CSN=0xFFFFFFFF + GPIO P0.07 软件片选。
- W192：arm_a2 保持 PSEL.CSN=0xFFFFFFFF；arm_b 启动 TIMER131 前 GPIO OUTCLR P0.07 拉低片选；SPIM END 中断入口 GPIO OUTSET P0.07 拉高；解码/重置后延时约 0.5µs 再拉低准备下一帧；stop 恢复高电平。其余保持 W191 隔离设置（不写传感器配置、Bank0 单相 TX 16 00×6 / RX HW+0x54、CC0=32、CC2=2000、amounts 0x0707、门禁 RX[2]&0xF7==0xB7、解码(RX+1,6)、DF78 抑制、TIMER130 暂停/重放后重启、每帧一次 USB 尾部）。
- 回归通过 768/16/1/3/2/6/2/2/3/4/1，192 项原厂事务一致。发布 `release/W192-R38-EXPERIMENTAL`：`W192-CPURAD.hex` SHA-256 `e2eb89f2677a525438d3e6a320f2e13b9e507b1230e3404fd362bf82b81628e0`，`ORCUS-H20-W192-MOUSE-ONLY.exe` `9947b886b7f12688db569844790c256acb2f1654ecb664331d07d8c4b3182898`。**待用户刷入验证。**

## [2026-12-28 · W191 隔离测试：不写传感器同步配置，仅硬件触发 Bank0 7 字节原厂运动读]

- W190 实机：第一次 feed 被拒 a3 status 0x12，第二次 feed a0；stats 稳定（frames 605→71754、errors=0、last=0x00000707），stop 正常返回；但 RX=`00 EC D3 C9 5B 75 6D`，RX[2]=0xD3 仍非 B7/BF，光标不动。说明 Bank0 读已执行，但写入 Nuitfanee 同步配置后 Bank0 0x16 返回仍非原厂运动格式。
- W191：arm_a 跳过 hw_sync_enter（不写 0D:48/06:53/06:62/06:6D/06:6E/07:42/07:40，不切 Bank07）；arm_b 单相 TX `16 00×6`(HW+0x40) / RX HW+0x54 7 字节，仅 CC0=32 发布 SPIM START，CC2=2000；END 校验 0x0707、门禁 RX[2]&0xF7==0xB7、解码 0xE07EEE0(RX+1,6)、每帧一次 USB 尾部；保留 DF78 抑制、TIMER130 暂停与重放后重启、stop/reinit 恢复。
- 回归通过 768/16/1/3/2/6/2/2/3/4/1，192 项原厂事务一致。发布 `release/W191-R38-EXPERIMENTAL`：`W191-CPURAD.hex` SHA-256 `4711da4b702b6a4395d813532b74fd6b5f93389b3d4600ba76abc891bce53f59`，`ORCUS-H20-W191-MOUSE-ONLY.exe` `442d1f09bed2f7b3426d06e925bc198ef0592450e874e263f1c195341de32509`。**待用户刷入隔离验证。**

## [2026-12-28 · W190 修复 TX 指针 4 字节对齐 + Bank0 运动读 + stop 顺序]

- W189 实机：feed 返回 a0、stats 稳定（frames 640→61851、errors=0、last=0x00F00909），但光标不动；stop 响应超时；RX=`F0 04 00 35 55 FC DB C9 19`，RX[2]=0x00 不满足 Observation=B7/BF，解码门禁从未通过。
- 根因：① phase0 TXD.PTR=HW+0x42 仅 2 字节对齐，SPIM EasyDMA 要求字对齐，C0 40 未正确发出；② ORCUS 传感器在 Bank07 读 0x16 返回非运动格式（RX[2]=0），原厂运动突发读在 Bank0（7 字节 16 00×6）；③ W188 把 TIMER130 重启放在 stop_b2，早于 stop_c 清 DF78 与 0xE07F311 传感器重放，导致 stop 卡住。
- W190：5 相逐帧事务（全部 TX 指针 4 字节对齐）：C0 41(+0x40,2B) → C0 40(+0x44,2B) → FF 00(+0x48,2B 切 Bank0) → 16 00×6(+0x4C,7B 读) → FF 07(+0x5C,2B 回 Bank07)；RX 移至 +0x54；CC0/1/4/3/5=32/96/752/900/1400 全路由 SPIM START，CC2=2000；amounts 0x0707、门禁 RX[2]&0xF7==0xB7、解码(RX+1,6)；TIMER130 重启移到 sensor_reinit 末尾。
- 回归通过 768/16/1/3/2/6/2/2/3/4/1，TX 指针全部 4 字节对齐断言；192 项原厂事务一致。发布 `release/W190-R38-EXPERIMENTAL`：`W190-CPURAD.hex` SHA-256 `b692c9c8891e2eed6fbf1690cef7d4ff23a1822469c764b96b4e8c4391f03028`，`ORCUS-H20-W190-MOUSE-ONLY.exe` `9999d001375466a5ce6c74b913eb9b777cfd5f17286322c08b6c19ce523f6fc7`。**待用户刷入验证 feed/stop。**

## [2026-12-28 · W189 修复逐帧 C0 40 控制写/9字节突发读 + 抑制原厂读线程竞争]

- W188 实机 feed 仍 `HidD_GetFeature 失败`。审计发现四问题：① phase0 TX 指针用 `HW+0x44`（00 00）而非 `HW+0x42`（C0 40），逐帧只发 C0 41 从未清 `07:40.bit0`；② W187 把 Nuitfanee Bank07 的 9 字节 `16 FF×8` 读改成 7 字节 `16 00×6`，W185/186 又用 `16 00×8`；③ 有效数据出现后原厂 poll `0xE07EFBC` 每帧进入 `spiw_xfer`/硬恢复检查与硬件 SPIM 竞争；④ USB 尾部 `0xE075858/0xE075398` 每帧被 phase0/1/2 调用 3 次。
- W189：逐帧事务改为 `C0 41`(HW+0x40,2B) → `C0 40`(HW+0x42,2B) → `16 FF×8`(HW+0x44,9B)，RX HW+0x50 9B，amounts `0x0909`，门禁 `RX[2]&0xF7==0xB7`，解码 `0xE07EEE0(RX+1,8)`；arm_b 置 `0x2300DF78=1` 抑制原厂 poll，stop/reinit 清零；USB 尾部仅 phase2 每帧调用一次；移除 page4 dbg 腾出代码空间。
- 回归通过：768/16/1/3/2/6/2/2/3/4/1，新增真实解码+队列+原厂回调+USB 报告投递 4 帧用例；192 项原厂配置事务与 stock 一致。发布 `release/W189-R38-EXPERIMENTAL`：`W189-CPURAD.hex` SHA-256 `840283ef3bd0f7014e64e413863f0b78087f34a138423302afb9381ca95a9c10`，`ORCUS-H20-W189-MOUSE-ONLY.exe` `34d80fee1f66de41906d496754d983a7a9635974240a49beea2f8aae12ef603d`。**待用户刷入验证 feed。**

## [2026-12-28 · W188 feed 期间暂停原厂 TIMER130 读定时器（消除与原厂传感器线程竞争）]

- W187 实机 feed 超时且 dbg/stats 无响应：说明 7 字节读返回了通过 `RX[2]&0xF7==0xB7` 门禁的数据，进入原厂解码后设备卡死；怀疑原厂 TIMER130 读定时器/传感器线程在硬件接管期间仍并发访问共享运动状态。
- W188：arm_b 启动 TIMER131 前停止原厂 TIMER130（`0x5F9A2000 TASKS_STOP=1`），stop_b2 恢复 SPIM 后重新 `TASKS_START=1`；其余保留 W187 的 7 字节突发读/数据门禁/dbg/USB 通知/reinit。
- 回归 768/16/1/3/2/6/2/2/3/1 通过，192 项原厂事务一致。发布 `release/W188-R38-EXPERIMENTAL`：`W188-CPURAD.hex` SHA-256 `c90045d2…5097bed`，`ORCUS-H20-W188-MOUSE-ONLY.exe` `ae110530…16c4783`。**待用户刷入验证 feed。**

## [2026-12-28 · W187 改为原厂 7 字节运动突发读 + 解码数据有效性门禁]

- W186 实机：禁用解码后 feed 稳定 a0、frames 持续增长、errors=0；原始 RX 9 字节 `F0 44 C4 31 10 EC D3 C9 D9` → data[1]=0xC4，不满足原厂运动数据 `data[1]&0xF7==0xB7`；说明 9 字节读（16+FF×8）与 ORCUS 原厂运动突发格式不符。
- W187：按原厂 spiw_xfer(0x16,6) 改为 7 字节突发（TX `16 00×6`，TX/RX MAXCNT=7，amounts 0x0707，解码 r1=6）；hw_isr 在调用 0xE07EEE1 前检查 `RX[2]&0xF7==0xB7`，无效数据只计数不调用（避免 W185 崩溃），有效才送入原厂解码。
- 回归 768/16/1/3/2/6/2/2/3/1 通过，192 项原厂事务一致。发布 `release/W187-R38-EXPERIMENTAL`：`W187-CPURAD.hex` SHA-256 `98f617ce…0781e8a`，`ORCUS-H20-W187-MOUSE-ONLY.exe` `8475b32e…040eb83`。**待用户刷入验证 feed 光标。**

## [2026-12-28 · W186 原始硬件读隔离（禁用原厂解码，定位 W185 feed 崩溃）]

- W185（TX 0x00）首次实机 feed 出现 `HidD_GetFeature 失败`（设备疑似在样本进入原厂解码/运动处理链后崩溃）；W184（TX 0xFF）可稳定运行但数据非法。
- W186 基于 W185，在 hw_isr 中跳过 `0xE07EEE1` 解码调用，保留完整硬件触发/SPI 读/计数/USB 通知，用于确认硬件/ISR 是否稳定并读取 00 哑字节下的原始 RX 数据；据此决定安全的样本投递实现。
- 回归通过（raw 模式）；192 项原厂事务一致。发布 `release/W186-R38-EXPERIMENTAL`：`W186-CPURAD.hex` SHA-256 `a76f9d26…a7e7655`，`ORCUS-H20-W186-MOUSE-ONLY.exe` `54edce68…37e771f`。**待用户运行 feed/dbg/stats 回报。**

## [2026-12-28 · W185 修复硬件读 TX 哑字节 0xFF→0x00（解码数据非法根因）]

- W184 dbg 实机：解码调用计数 17258→28203、df70=0x0E072D65 非零、f382=1、运动队列 head=tail/count=0（消费线程在取）、de38 待发=0；硬件触发/解码调用/队列通路正常，问题是读回数据非法。
- 根因：原厂 spiw_xfer(0x16,8) 发送缓冲是 `0x16 + 8×0x00`，而硬件 TX 缓冲写成 `0x16 + 8×0xFF`；0xFF 是写 Bank 选择命令(reg 0x7F)，8 个 0xFF 打乱传感器 Bank/状态，返回数据 data[1] 非 0xB7/0xBF，被原厂解码丢弃。
- W185：硬件读 TX 改为 `16 00×8`（`HW+0x48=0x16, HW+0x4C=0`），其余保留 W184 调试页/计数、W183 USB 通知、W182 SENSOR_READY/reinit/stop 恢复、W181 无 active 门禁/a3 解析。
- 回归 768/16/1/3/2/6/2/2/3/1 通过，192 项原厂事务一致。发布 `release/W185-R38-EXPERIMENTAL`：`W185-CPURAD.hex` SHA-256 `db9d5c21…ed1810b`，`ORCUS-H20-W185-MOUSE-ONLY.exe` `ea68dfc7…e2e2611`。**待用户刷入验证 feed 光标移动。**

## [2026-12-28 · W184 feed 运行态调试页（decode 计数/队列/门禁/ USB 待发）]

- W183 实机：feed 后 stats mode=3 errors=0 frames 增长、last=0x00B00202/0x00B00909，但光标仍不动；已确认硬件 SPI 读、SENSOR_READY 置位与 0xE075858/0xE075398 调用均已编入。
- W184 基于 W183 新增 `dbg` 页（GET magic 0x7f54）：读取 0x2300DE70 队列字段、解码调用计数（0x23024034，每次 hw_isr 调用 0xE07EEE1 前递增）、0x2300DF70/DF7C 门禁、0xF382/F377/F378/F380 标志、0x2300DE38 USB 队列待发异或值；用于在 feed 运行期间直接定位样本未发送的原因。
- 回归 768/16/1/3/2/6/2/2/3/1 通过，192 项原厂事务一致。发布 `release/W184-R38-EXPERIMENTAL`：`W184-CPURAD.hex` SHA-256 `0dcee29d…6500719f`，`ORCUS-H20-W184-MOUSE-ONLY.exe` `c5b3693f…6f4caf6`。**待用户 feed 运行中运行 dbg 两次回报。**

## [2026-12-28 · W183 补齐 hw_isr 的 USB 报告通知（0xE075398/0xE075858）]

- W182 实机：`reinit` 可恢复光标；`feed` 后 stats mode=3 errors=0 frames 125k→209k 正常，但光标仍不动。
- 根因：原厂 IRQ421 返回前会调用 `0xE075858` 与 `0xE075398`（后者比较运动队列指针并置位 USB IN 事件位 0x10000000 通知端点发送）；W182 的 `hw_isr` 绕过原厂 IRQ421，样本已入队但 USB 从未被通知。
- W183：`hw_isr_ret` 补上 `bl 0xE075858` 与 `bl 0xE075398`；保留 W182 全部修复（解码前置 SENSOR_READY=1、reinit、stop 自动重放、无 active 门禁、a3 解析）。
- 回归 768/16/1/3+2+6/2/2/3+1 通过，192 项原厂事务一致。发布 `release/W183-R38-EXPERIMENTAL`：`W183-CPURAD.hex` SHA-256 `612db09b…cd06a6e0`，`ORCUS-H20-W183-MOUSE-ONLY.exe` `da9deba9…b9eada6a`。**待用户刷入 W183 验证 feed 后光标是否移动。**

## [2026-12-28 · W182 修复 feed 光标不动（SENSOR_READY 门禁）+ 传感器 Bank0/配置重放恢复]

- W181 实机：`feed` 返回 a0，stats `mode=3 phase=1 mask=0x07 errors=0 frames=89026` 持续增长、`last=0x00F00909` → 8MHz 硬件触发 SPI 读取已工作；但光标不动，且 stop+断电重启后仍不动。
- 根因：1) 原厂运动解码 `0xE07EEE0` 开头检查 `SENSOR_READY`（`0x2300f382`），接管 SPI 后原厂传感器线程清 0，解码直接返回，样本未入队；2) stop 的同步快照恢复若遇 SPI 忙失败，传感器停在 Bank07，原厂初始化/电池供电断电不会先切回 Bank0，`WR(0x3A,0x5A)` 复位写错 Bank。
- W182：`hw_isr` 调用解码前置 `0x2300f382=1`；新增 `reinit` 命令（SET magic 0x7f5f）停硬件→清 SPI 占用→重试 `WR(0x7F,0)` 强制 Bank0→调用原厂 `0xE07F310` 完整重放传感器配置并置 SENSOR_READY；`stop` 也自动执行该恢复；移除 snapshot 页腾出空间。
- 回归通过：768/16/1/3+2+6/2/2/3+1；192 项原厂事务一致。发布 `release/W182-R38-EXPERIMENTAL`：`W182-CPURAD.hex` SHA-256 `ff75b0a7…e74a6a1`，`ORCUS-H20-W182-MOUSE-ONLY.exe` `2a23ee60…6501f49`。**待用户刷入后先 reinit 恢复光标，再 feed 验证光标移动。**

## [2026-12-28 · W181 硬件 feed 首次接管成功 + 诊断页移除 active 门禁/a3 解析]

- 实机确认：W180 前 tpeek 显示 TIMER131 读取故障=是、TIMER130=否；grant4 状态 0x34 重启后 TIMER131 故障=否（PRESCALER=4），TIMER131 权限修复生效。
- W178 v2 首次 `feed` 返回 `a0`（同步握手+硬件接管成功），随后 stats 显示“响应超时”：固件 GET 诊断页仍检查原厂 active 标志（`0x2300e1f3/0x2300f382`），接管后原厂传感器线程因 SPI 被占用将其清掉，固件返回 `a3`，旧诊断工具不解析 `a3` 所以超时；第二次 feed 因已 mode=3 被 a3 拒绝同样表现为超时。
- W181 基于 W178 v2：GET snapshot/probe/stats 移除 active 门禁；诊断工具解析 `a3`，feed/stop 返回 a3 时自动查询 probe 显示状态码（0x12 同步写失败等）；其余硬件逻辑同 W178 v2。
- 回归通过：768/16/1/5/6/2/2/3 + sync_fail 1；192 项原厂事务一致。发布 `release/W181-R38-EXPERIMENTAL`：`W181-CPURAD.hex` SHA-256 `d12d94b1…6540bf`，`ORCUS-H20-W181-MOUSE-ONLY.exe` `ffc4780e…f3536d`。**待用户刷入 W181 验证 feed 的 stats 与光标行为。**

## [2026-12-28 · W179/W180 定位并修复 TIMER131 未授权访问（feed 崩溃根因）]

- 审计 W178 feed 路径确认根因：TIMER131（`0x5F9A3000`）是 APB133 slot 3，原厂 PERIPHCONF 仅授予 slot 2/4/5（TIMER130/PWM130/SPIM130），未授予 TIMER131；`arm_a` 直接读取 TIMER131 触发 SPU 总线故障，导致固件崩溃与 `HidD_GetFeature 失败`。
- W179（`release/W179-R38-EXPERIMENTAL`，只读诊断）：新增 `tpeek` 页用 `hw_peek` 容错读取 TIMER131/TIMER130 寄存器并返回故障标志，用于实机确认。
- W180（`release/W180-R38-EXPERIMENTAL`，基于 W177）：新增 `grant4`（SET magic 0x7f5e）向 PERIPHCONF 条目 161 写入整行 `0x0E1FFD00 = {CH2,0x00030100,0x5F9A050C,0x00030110}`（SPU133 PERIPH[3] TIMER131 -> radio core，值同原厂 TIMER130 PERM），门禁校验条目158..160 与条目161空槽、关中断整行提交+回读+失败回滚（恢复 `{CH2,VAL,FF,FF}`），状态码 0x34；内置 `tpeek`/`read`/`gap`/`probe`。
- 回归通过：W180 普通运动 768、硬恢复 8、grant 10、启动初始化 2；192 项原厂事务一致。W180 `W180.hex` SHA-256 `3a8dffc6…81e7232`，`ORCUS-H20-W180-MOUSE-ONLY.exe` `9ebedcb7…68ce94b`。**待用户 tpeek 确认 → grant4 → 重启 → tpeek → W178 v2 feed 验证。**

## [2026-12-28 · W178 修复同步握手 RD 调用约定 + 栈对齐 + GPIO 片选极性（feed 实机失败排查）]

- 第二次实机仍报 `HidD_GetFeature 失败`：继续发现两处硬件相关缺陷。1) 调用原厂 WR/RD 时 `arm_a`/`stop_c` 用 `push {r4-r7,lr}`（5 寄存器）使 SP 仅 4 字节对齐，原厂等待函数 `0xE07D7B8` 的 `STRD [sp]` 触发对齐故障；2) GPIO `OUTSET` 在 `+0x004`、`OUTCLR` 在 `+0x008`，原代码把 `+0x008` 当高电平，实际把 P0.07 拉低，接管/断开硬件片选后片选保持低电平。
- W178 修复：所有 arm/stop 函数 push/pop 改为偶数寄存器 `{r3-r7,lr}` 保证 SP 8 字节对齐（测试 WR/RD 桩加入 `SP%8==0` 断言）；GPIO 片选在接管前与 stop 断开后写 `OUTSET(+0x004)=0x80` 保持高电平（测试改为校验 `GPIO+4`）。
- 因旧升级器进程仍占用 `release/W178-R38-EXPERIMENTAL`，修复版输出到 `release/W178-R38-EXPERIMENTAL-v2`：`W178-CPURAD.hex` SHA-256 `474fb6a5…19bf62`，`ORCUS-H20-W178-MOUSE-ONLY.exe` `4aad60b6…46cc61`。回归 768/16/1/5/6/2/2/3+1 通过，192 项原厂事务一致。**待用户关闭旧升级器后刷入 v2 再试 feed/stop。**



- 首次实机 `feed` 报 `HidD_GetFeature 失败`：根因是同步握手把原厂读函数 `0x0E06DB2C` 误当返回值函数，实际签名为 `RD(reg, out_ptr)`（把读到的一字节写入 `r1` 指向内存并返回 1/0），原代码 `r1` 为非法地址触发总线故障导致鼠标掉线/重置；离线测试的桩函数直接返回 `r0` 掩盖了该问题。
- W178 修正：RD 调用传入快照槽地址 `0x23024000+slot` 作为 `out_ptr`；检查 WR/RD 返回值，任一步失败则 `feed` 返回 `a3`、状态码 `0x12` 且不接管硬件；移除未使用的 `arm` 命令腾出代码空间。测试桩改为真实指针语义并新增同步写失败拒绝用例。
- 回归通过：768/16/1/5/6/2/2/3 + sync_fail 1；192 项原厂配置事务一致。发布已重建：`W178-CPURAD.hex` SHA-256 `9477f757…6a9264`，`ORCUS-H20-W178-MOUSE-ONLY.exe` `bc542c68…f5895a`。**待用户重新刷入 W178 后再次执行 feed/stop 验证。**

## [2026-12-28 · W178 已授权设备上的硬件 FrameSync feed 实机验证固件]

- W177 实机成功：`grant1` 后 probe 出现 CH0，`grant2` 后 CH0 CH1，`grant3` 后 CH0 CH1 CH2（CHEN 置位后 0x07），旧条目 174..176 已清理。DPPIC133 三通道授权条件满足。
- W178 基于 W170（固件内容与 W170 相同，离线回归一致），用于实机验证 Nuitfanee 同步配置握手、8MHz TIMER131+DPPIC133+SPIM130 硬件触发读与 feed 样本投递；保留 `stop` 恢复快照/Bank00、SPI 硬恢复与启动状态初始化。诊断工具移除已不存在的 grant 命令并修复退出段错误。
- 离线回归：普通运动 768、硬恢复 16、bench 忽略 1、硬件页 5、bench 6、启动初始化 2、随机 RAM 回退 2、feed 3。
- 发布：`release/W178-R38-EXPERIMENTAL`（`ORCUS-H20-W178-MOUSE-ONLY.exe` SHA-256 `64b12ae3…390c14`，`W178-CPURAD.hex` `698d1537…0b2bed`）。**未实机验证 feed；需按 probe → feed → stop 流程测试并回报 stats/光标行为。**

## [2026-12-28 · W177 在真实首个空槽（条目158）写入 DPPIC133 授权]

- W176 实机 `gap` 确认 ORCUS 原厂 PERIPHCONF 表仅 158 项（0..157），首个 FF/FF 空槽在条目 158（`0x0E1FFCF0`）；此前写在 174..176 的授权位于终止空槽之后被 IronSide 忽略。
- W177 基于 W176：`grant1` 写行 `0x0E1FFCF0` = `{CH0,VAL,FF,FF}`（条目 158 CH0），`grant2` 整行重写为 `{CH0,VAL,CH1,VAL}`（条目 159 CH1），`grant3` 写行 `0x0E1FFD00` = `{CH2,VAL,FF,FF}`（条目 160 CH2）并把旧条目行 `0x0E1FFD70/80` 整行清回 `FF`；状态码 0x31/0x32/0x33；关中断整行提交+回读校验+失败回滚。门禁在条目 158 仍为 FF 时校验原厂 FNV `0xB6C86AD5`，后续阶段用精确槽位顺序保护。`read` 改为显示条目 158..160，新增 `gap` 页，诊断工具保留 read/probe/gap/grant1/2/3 并改用 os._exit 避免退出段错误。
- 离线回归：普通运动 768、硬恢复 8、grant 11（含旧条目清理、整行覆盖断言）、启动初始化 2；192 项原厂配置事务与 stock 一致。
- 发布：`release/W177-R38-EXPERIMENTAL`（`ORCUS-H20-W177-MOUSE-ONLY.exe` SHA-256 `51905870…575f1a`，`W177-CPURAD.hex` `432f557b…9cdcc8`）。**未实机验证；需按 grant1→重启→read/probe→grant2→重启→read/probe→grant3 流程执行。**

## [2026-12-28 · W176 PERIPHCONF 首个空槽扫描（验证条目数少于174假设）]

- W175 实机：SPU 寄存器读取均故障（安全域限制）；NS 别名探测 DPPIC132 CH0 可置位、DPPIC133 不可；原厂 SPU132/134 FEATURE.DPPIC 均为 `0x00030100`，SPU130 前 5 条为 `0x5F920600..610/0x00030110`（IPCT 区）。
- 假设：ORCUS 原厂 PERIPHCONF 表实际条目数可能少于 174，IronSide 遇到首个 FF/FF 空槽即停止，因此写在条目 174..176 的授权被忽略。
- W176 基于 W175 新增只读 `gap` 页（GET magic 0x7f5b）：扫描条目 0..173，返回首个 FF/FF 空槽索引、最后一个非空条目索引、非空条目数。
- 离线回归：普通运动 768、硬恢复 8、diag 10、启动初始化 2；192 项原厂配置事务与 stock 一致。
- 发布：`release/W176-R38-EXPERIMENTAL`（`ORCUS-H20-W176-MOUSE-ONLY.exe` SHA-256 `54cd3c0d…b5479c`，`W176-CPURAD.hex` `45a1355f…eb3b01`）。**未实机验证；需用户运行 `gap` 回报。**

## [2026-12-28 · W175 SPU 寄存器 / 非安全别名 / 原厂 DPPIC FEATURE 值诊断]

- W174 实机：启动报告 `+0x28=0`（IronSide 未拒绝条目）；DPPIC130/132/134 bit0 可置位、DPPIC133 不可；原厂 SPU133 条目为 `0x5F9A0508/0x00030110`、`0x5F9A0510/0x00030130`、`0x5F9A0514/0x00030130`。
- W175 基于 W174 新增只读页：`spuregs`（page6，经 hw_peek 读 SPU133 PERIPH[2,4,5] 与 SPU133/132/134 FEATURE.DPPIC.CH[0]，带故障标志）、`nsprobe`（page7，非安全别名 `0x4F9A1000/0x4F991000` 容错探测）、`spu132/spu134/spu130`（page8/9/10，扫描原厂前 174 项中对应 SPU 的 FEATURE.DPPIC 条目）。
- 离线回归：普通运动 768、硬恢复 8、diag 9、启动初始化 2；192 项原厂配置事务与 stock 一致。
- 发布：`release/W175-R38-EXPERIMENTAL`（`ORCUS-H20-W175-MOUSE-ONLY.exe` SHA-256 `8b15ce8e…1a2693`，`W175-CPURAD.hex` `fced6ba9…948c7b`）。**未实机验证；需用户运行 spuregs/nsprobe/spu132/spu134/spu130 回报。**

## [2026-12-28 · W174 授权未生效只读诊断（启动报告 / SPU133 扫描 / DPPIC 对照探测）]

- W173 实机确认：PERIPHCONF 条目 174/175/176 已持久化为 `0x5F9A0680/0x00030100`、`0x5F9A0684/0x00030100`、`0x5F9A0688/0x00030100`，鼠标正常枚举，但重启后 `probe` 的 DPPIC133 CHEN 仍为 `0x00`、无可置位通道。
- W174 基于 W173 改为只读诊断（无 grant 命令）：新增 `boot` 页（启动报告 `0x2F88F980` 的 magic/version/extra/recovery/urot 及 `+0x28` UICR error type 与 `+0x2C..` 描述，用于判断条目是否被 IronSide 拒绝）、`spu` 页（扫描原厂前 174 项中 `0x5F9A0000..0x5F9A05FF` 的 SPU133 条目）、`ctrl` 页（DPPIC130/132/133/134 bit0 对照探测，原已置位不触碰）。`read`/`probe` 保留。
- 诊断工具新增 `boot`/`spu`/`ctrl`，仅保留 `read`/`probe`/`boot`/`spu`/`ctrl`；退出改用刷新后 `os._exit` 避免 Windows 下退出时段错误。
- 离线回归：普通运动 768、硬恢复 8、diag 6、启动初始化 2；192 项原厂配置事务与 stock 一致。
- 发布：`release/W174-R38-EXPERIMENTAL`（`ORCUS-H20-W174-MOUSE-ONLY.exe` SHA-256 `08e0cbe0…76fbf`，`W174-CPURAD.hex` `4f1d474d…7ccceb`）。**未实机验证；需用户运行 read/probe/boot/spu/ctrl 回报。**

## [2026-12-28 · W173 PERIPHCONF 读回页 + 关中断整行写入（W172 实机未生效排查）]

- W172 实机：`grant1/grant2/grant3` 均返回成功状态码 0x21/0x22/0x23（写后回读匹配），鼠标正常枚举；但每次断电重启后 `probe` 仍 CHEN 0x00、无可置位通道。W172 无重启后读回页，无法区分“MRAM 未持久化”与“条目已持久化但 IronSide 未授权”。
- W173 基于 W172：新增 `read` 页（GET magic 0x7f51）返回 UICR enable/地址/max、IronSide 启动报告、前 174 项 FNV、以及 `0x0E1FFD70..0x0E1FFD84` 条目 174..176 六个字，用于重启后确认是否持久化。
- 写入按 HyperDrako plan/65 实机验证写法改为：4 个字预装 r0..r3 → `cpsid i` → 4 个 `str` 连续写满 16 字节行 → `dsb sy; isb` → `cpsie i`；回滚同样关中断整行写：grant1/grant3 回滚为全 FF，grant2 回滚恢复 `{CH0,VAL,FF,FF}` 保留 CH0。
- 离线回归：普通运动 768、硬恢复 8、grant 10（含读回页初始/各阶段校验、乱序拒绝、门禁失败、整行覆盖断言）、启动初始化 2；192 项原厂配置事务与 stock 一致。
- 发布：`release/W173-R38-EXPERIMENTAL`（`ORCUS-H20-W173-MOUSE-ONLY.exe` SHA-256 `3f9027b7…6359a`，`W173-CPURAD.hex` `9b339dbb…0fc68`）。**未实机验证；先运行 `read` 确认 W172 条目是否持久化，再决定是否重写。**

## [2026-12-28 · W172 DPPIC133 三阶段 PERIPHCONF 授权写入器（仅授权，未实机刷写）]

- W171 实机只读确认：ORCUS 实际 PERIPHCONF 表在 `0x0E1FF800`（max `0x100`），IronSide `0x1602000E`，前 174 项 FNV-1a `0xB6C86AD5`，槽位 174..177 全 `0xFFFFFFFF`，`probe` 无可置位 DPPIC133 通道。
- W172 基于 W171，移除 `arm/feed/stop`、snapshot/stats 页面，仅保留 `probe` 与三阶段授权写入（SET magic `0x7f5b/0x7f5c/0x7f5d`）。精确门禁：活动标志、UICR `0x0FFF8068/6C/70`、启动报告 `0x4D69546F/0x1602000E`、原厂表 FNV `0xB6C86AD5`。
- `grant1` 写 16 字节整行 `0x0E1FFD70` = `{CH0,0x00030100,FF,FF}`；`grant2` 整行重写 `{CH0,VAL,CH1,VAL}`；`grant3` 写整行 `0x0E1FFD80` = `{CH2,VAL,FF,FF}`；每次 `dsb` 后回读校验，失败整行回滚为 `FF`，状态码写入 `0x23024003` 并由 `probe` word3 返回。遵循 HyperDrako plan/58/65 已验证的 MRAM_11 16 字节行整体提交语义（每次写满 4 字，测试含整行覆盖断言）。
- 修复 Keystone 条件绝对分支编码（`bne.w #addr` 误编码，改为局部反向条件 + 无条件 `b.w`）、`hw_peek` 破坏 `r1` 导致 FNV 误判（累加器改 `r7`）、门禁经 `r5` 返回被 `pop` 覆盖（改为 `r0` 返回槽位基址）。
- 离线回归全部通过：普通运动 768、硬恢复 8、grant 10（三阶段、乱序拒绝、UICR/版本/FNV 门禁、整行覆盖）、启动初始化 2；192 项原厂配置事务与 stock 完全一致。
- 发布：`release/W172-R38-EXPERIMENTAL`（`ORCUS-H20-W172-MOUSE-ONLY.exe` SHA-256 `a84d205e…96b22`，`W172-CPURAD.hex` `2680b8a1…88dcb`）。**未实机验证；每次 grant 后需断电重启再 probe；若条目被 IronSide 拒绝需 SWD（AP0+DEBUGWAIT）整行写回 FF 恢复；本版不运行硬件 SensorLock。**

## [2026-12-28 · W170 逐帧曝光控制握手 + 样本投递 feed（按 Nuitfanee 文档）]

- 用户实机确认 W168 正常。W170 基于 W169，新增 Nuitfanee 同步配置握手：进入时保存 `00:40/07:40/07:42/06:53/06:62/06:6D/06:6E/0D:48`，写 `0D:48=FC`、`06:53=03/06:62=03/06:6D=8F/06:6E=70/07:42=19`，选 Bank07 并首帧 `C0 40` 后保持 Bank07；逐帧 `C0 41/C0 40/16+FF×8`，CC3 改为 `16D+36`（D=46 时 772）；`feed` 模式校验 RXD/TXD AMOUNT=9 后调用 `0xE07EEE1(rx+1,8)` 入运动队列；`stop` 恢复 SPIM130/DPPIC133/TIMER131 与传感器快照并回 Bank00。保留 W168 启动初始化/魔数/SPI 硬恢复。
- 为腾出代码空间 W170 移除 `grant` 页（page1），`probe`/`snapshot`/`stats` 仍在；`grant` 需先在 W168 上读取。离线回归全部通过（768/16/1/5/6/2/2/3 + 同步配置写入与恢复断言）。
- 发布：`release/W170-R38-EXPERIMENTAL`（`ORCUS-H20-W170-MOUSE-ONLY.exe` SHA-256 `ff608d3a…933f`，`W170-CPURAD.hex` `698d1537…2bed`）。**未实机验证；仍需 DPPIC133 >=3 通道与光学/波形确认；接收器 R39 未生成刷写包，设计见 RECEIVER-HW-SENSORLOCK.md。**

## [2026-12-28 · W169 硬件触发样本投递 feed + 接收器硬件 SensorLock 路径分析]

- 用户实机确认 W168 鼠标各功能正常。W169 基于 W168，仅新增默认关闭的 `feed` 模式（SET magic 0x7f5a）：与 bench 相同的 TIMER131+DPPIC133+SPIM130 硬件片选序列，在 RXD/TXD AMOUNT 均为 9 时调用原厂运动解码回调 `0xE07EEE1(rx+1,8)` 把 8 字节样本送入运动队列；需至少 3 个 DPPIC133 通道，否则状态码 3 拒绝。`stop` 恢复原厂配置。
- `w167_diag.py` 新增 `feed` 命令；离线回归新增 feed 3 例（仅 mode=3 且 amounts=9 才投递，bench 不投递），全部通过。W169 发布：`release/W169-R38-EXPERIMENTAL`（`ORCUS-H20-W169-MOUSE-ONLY.exe` SHA-256 `306f55ec…f51b8`，`W169-CPURAD.hex` `fdd5ac65…a6fd5`）。
- **仍非完整 SensorLock**：未写传感器 07:40/07:42、未验证逐帧曝光反馈；DPPIC133 授权未知；9 字节 C0 41/C0 40 对 PAW NEXT I 语义未实机验证。
- 接收器：新增 `RECEIVER-HW-SENSORLOCK.md` 分析。R38 的 RF 时间戳仍为软件 TASKS_CAPTURE[5]/CC5，SOF 用 GRTC 软件时间戳；原厂 RADIO PUBLISH_ADDRESS->ch2 不可抢占（实机曾致掉链），候选改用 PUBLISH_CRCOK(0x5302C32C)->DPPIC020 空闲 ch10->TIMER021 硬件捕获，但 R38 代码空间极紧且未实机验证，本轮未生成接收器刷写包。

## [2026-12-28 · W168 修复 W167 未初始化状态区导致鼠标不动]

- **根因**：W167 在 IRQ421 `hw_isr`、`motion_completion`、watchdog 中直接读取 `0x23024000` 的 mode/suppress 字节，但从未初始化；nRF54H20 SRAM 软复位/刷写后可能保留非零旧值，导致正常 SPI END 被 bench ISR 劫持（不投递运动样本）或正常样本被 suppress 丢弃。离线已复现随机非零状态区时 `out=[]`。
- **修复**：在 `0xE0805EA`（原厂 r0=0..6 初始化循环中的 `bl 0xE0745BC`）挂 `hw_init`，r0==2 时清零 `0x23024000..0x2302402F` 并写魔数 `0x57313637` 到 `0x23024030`；`hw_isr`/`motion_completion`/watchdog/`arm`/`stop` 均增加魔数校验，未初始化时完全走原厂路径。同时修正拆分分发器时条件绝对分支编码错误。
- **W168 发布**：`release/W168-R38-EXPERIMENTAL`（鼠标 only；`Mouse/ORCUS-H20-W168-MOUSE-ONLY.exe`、`W168-CPURAD.hex` SHA-256 `5c500efa…ff33b`；含 `BUGFIX-W168.md`、W134/W165/STOCK 回退、`w167_diag.py`）。离线回归新增启动初始化 2 例、随机未初始化 RAM 回退 2 例，合计全通过。**未实机刷写/测量；若 W167 刷入失败请先用 `Recovery/STOCK-mouse.exe` 或 W134 恢复。** 硬件 SensorLock 仍未完成，DPPIC133 需先 probe 确认通道。

## [2026-12-28 · W167 硬件 FrameSync 链路原型 + SPI 硬恢复（离线）]

- 新增 `research/W167-LAB` 与 `release/W167-R38-EXPERIMENTAL`（鼠标 only；接收器不改）。基于 W166，移除 W166 可选有线软件 PLL/无线反馈实验腾出代码空间，常规原厂寄存器/运动路径保持，schema 仍 0x0166。
- **SPI 硬恢复**：连续失败机会 32/48 发 STOP；第 64 次仍无 END/STOPPED 时完整复位 SPIM130（清事件/ENABLE=0/清 NVIC pending/重写原厂配置/清 busy/归还信号量），并抑制迟到 END；新 SPI 启动入口清抑制。离线 16 组模式/速率/掩码 + 迟到 END + 下一帧投递通过。
- **硬件只读/探测页**（GET op 0x7a，magic 0x7f50+page）：硬件快照（DPPIC133 CHEN/TIMER131/SPIM130/PSEL.CSN/GPIO P0.07）、PERIPHCONF 授权信息（FAULTMASK+BFHFNMIGN 容错读取、表 FNV、槽位）、DPPIC133 CHENSET/CHENCLR 自恢复探测、bench 统计。
- **8 MHz 硬件触发 bench**（SET magic 0x7f58 arm / 0x7f59 stop，默认关闭）：TIMER131 16MHz + DPPIC133 三条路由（START/SUSPEND/RESUME）+ SPIM130 硬件片选 P0.07（ENABLE=0 时写 PSEL.CSN=7）+ IRQ421 分相切换 TX 指针，执行 `C0 41`/`C0 40`/`16+FF×8` 9 字节读（D=46µs，CC=32/96/2000/764/752/832）。需要至少 3 个可置位 DPPIC133 通道，否则状态码 3 安全拒绝。停止恢复原厂 SPIM130/TIMER131/CS。
- 新增 `Tools/w167_diag.py`（纯 Python ctypes HID）与 `Tools/W167Panel.cs`（源码；本环境 C# 编译器调用被安全策略阻止，未附 EXE）。离线测试 768 普通运动 + 16 硬恢复 + 1 bench 忽略 + 8 硬件页 + 6 bench 场景通过。**未实机刷写/测量；未写 PERIPHCONF；未实现完整 SensorLock/曝光锁相。**

## [2026-12-26 · E7 实机观测、W6/R5 手动包、R5 已刷入]

- **E7 实机**：E7 鼠标只读实验固件已刷入并通过更新器 PASS。新增 1 ms、最多 14 条边沿的 P0.08+GRTC+SPI 计数日志；静置 20 窗、非受控 100 窗均无变化，人工运动三轮共 180 窗、1104 个边沿。16k-cal/20k/8k 平均 6.043/6.582/5.800 边沿/窗，20k÷8k 仅 1.135 倍、三组全无溢出。证据不支持 P0.08 是独立逐曝光帧时钟，故**未实现 SensorLock，未测最低物理延迟**。详见 `E7_LIVE_RESULTS.md`、`MOTION-OBS-E7-README.md`、`measurements/e7-live-evidence.json` 与 `measurements/e7-rate-comparison.json`。
- **接收器 R5**：把既有已离线验证的 W6/R5 镜像封装为 `release/LOW-LATENCY-W6-R5` 手动包；R5 已真实刷入，更新器 PASS、重新枚举及配对版本读取正常。W6 鼠标包已生成但未刷入，鼠标当前仍为 E7；详见 `W6-R5-LIVE_RESULTS.md`。两者各仅减少 3 条报告路径执行指令，不宣称实测时延或 SensorLock。
- 新增回归：`test_phase_burst_e7.py` 7 项解析/拒绝测试；`phase_burst_e7.verify` 18 组真实 Thumb 用例检查内存范围、零外设写、SPI 读数对应、边界/时钟拒绝与栈恢复。新增 `PhaseE7Timing.cs` 临时率对照（自动恢复、不保存），`phase_hid_fused_package.py` 独立封装。

## [2026-12-25 · 后续只读研究，未发布固件]

- 新增 `phase_sensor_timing_gate_audit.py`：离线执行真实原厂 Thumb 启动、7 个配方与 8×4 模式分派，在 3 种读桩值下得到 84 个非空轨迹；全部以 Bank `07:40=0x41` 开始时序配置、以 `07:40=0x40` 结束，`07:42` 等写入均在括号内；原厂启动 Bank 07 组与公开 PAW3950 SDK 逐项一致。仅证明控制写序，不证明 bit0 是曝光/帧触发。输出见 `measurements/sensor-timing-gate-audit-20261225.json`，11 项测试通过。
- 新发现的风险差异：现有 FPS 自定义写入在原厂配方之后直接改 `06:53/06:62/07:42`，不建立 `07:40` 括号；未证明物理上安全，需实机波形验证，不擅自改现有发布包。
- 对照最新公开资料：Hyperdrako dev `0.5.2-alpha.10` 给出 PAW3950 + nRF54H20 上的真实帧锁运行记录（仍有罕见停帧）；Nuitfanee 的 `07:40` 两写一读方案只有设计文档且无代码/实测；US12293031B2 是方法级报告帧间隔调整专利。**用户随后确认 PAW NEXT I 是定制 PAW3955**：型号不确定性解除，PAW3955 的 `U/slow/fast` 模型、XBAB 对 3955 的 SensorLock 声明及 Hyperdrako 式 `MOTION→07:42` 方法成为第一优先参考；但定制差异、ORCUS 观测路径、写入安全窗和停帧恢复仍未实测，不能直接套用数值。仍无真实 SensorLock 执行器/观测器，不生成 W5/R5/V4，现有 W4/R4/V3 和回退包不变。详见 `SENSORLOCK_CONTINUATION_20261225.md`。
- **2026-12-26 · XA25 测试包复查**：从两个公开测试站取得 `xa25v1699.fw`（20,864 B，旧站）与 `xa25v0303.fw`（22,904 B，新站 v3.03），与正式 v2.02 做熵、块重复、压缩入口和跨版本差分；三个包均是设备端解密/签名的近似均匀封装，测试站脚本也无客户端解密或密钥。没有可用于反汇编的明文；详见 `XA25_PACKAGE_RESEARCH_20261226.md` 与 `xa25_public_package_audit.py`。

## [β10 后续 · 未发布的离线研究]

- 核对单寄存器 SPI veneer，排除两处被误称为动态 SPI 读点的 RAM getter；查清原厂 0xAA RF 正向伸长与恢复、证明 ACK 所有权缺陷（重复校正及未发送普通队列误删）。
- 新增只读 GPIO payload 分析与默认不使能的离线无线相位 servo。结合真实 Thumb 路径、合成时钟和未安装的 Python owner 完成 3×4000 合成时隙，P99 相位绝对误差 1.650–1.675 µs；27 项 phase 单测通过。未改固件或正式发布包，未实测延迟/帧锁。详见 [PHASE_SOFTWARE.md](PHASE_SOFTWARE.md)。

- 修复读取过早/过晚的离线帧龄模型，按真实帧时序选取数据，分离报告交付截止时刻。
- 相位分析避免稀疏边沿误判锁相，并保留每窗多帧统计；新增有线/无线样本 ID 关联、参考微帧偏差与排除原因分析。
- 纯内存有线 SOF 计数配对候选：288 组指令级回归，128 组保持原行为，160 组拒绝歧义计数（旧实现 128 组误接受）；原全部候选验证通过。未接入默认构建，无实机、无 SensorLock、无发布 HEX/安装包变更。详见 [PHASE_NEXT.md](PHASE_NEXT.md)。

- 两端 GRTC 原生读取已确认，并验证无等待取样原型；尚未接入 USB/RF IRQ 或实机。

## [ZERO β10]

- **接收器**：CPURAD 射频状态机 STATE 6 相位调度分支等价精简。`ldrh` 已零扩展，删除冗余 `uxth`，复用已在寄存器的 P 直接计算 `P−39/P−19`；所有外部跳转、字面量、外设写顺序与 76 字节块布局不变，CPUAPP 保持原厂字节。660 例 stock/patched 差分仿真（4 档 × 15 个 CC0 边界 × 11 个 CC5 时点）逐例比对 TIMER 写序列、结束 PC 与 r0/r1/r2/r3/r6/r7 全部一致，每条路径少 1–5 条指令（均值 2.667）。指令数不是微秒，不能换算为延迟收益。
- **研究**：新增 [SENSORLOCK_GAP.md](SENSORLOCK_GAP.md)，定位逐 SPI burst 软件反馈链（`0x0E07EEE0` 解码 → `k_msgq_put(0x2300DE70)` → `0x0E07EF64` 线程 → `0x0E072D64` 回调）、确认 `0x23002614` 是 GPIOTE Task 输出而非 MOTION 输入、查清接收器 SOF `0x0E0B1B50` init 由 `0x0E0B1D96` 调用而 `0x0E0B1B90` START 无任何静态调用者或函数指针常量、`STATE+13/14` 无下游消费者。新增 `phase_loop.py` 离线事件模型量化与 SensorLock 的差距。
- **鼠标**：仅把版本识别位从 `Usb[27]` bit 2 推进到 bit 1（`orr #254`），核心逻辑、原厂配方与 β9 相同。配置器识别 `ZERO β10`，输出 `OrcusConfig10.exe`。
- **未实现**：传感器帧捕获锁相、MOTION 逐帧反馈、无线 SOF 相位闭环、未知寄存器写入；无实机刷写或端到端延迟测量。详见 SENSORLOCK_GAP.md 的真机门槛。

## [ZERO β9]

- 缩短有线 SOF 与 SPI 时间戳入口，接收器 CPURAD 精简 USB 分流解码。保留原厂无线调度和 CPUAPP。
- 新增 GPIO、运动状态、SOF 启动和无线比较值仿真，增加离线波形分析工具。详见 PHASE_RESEARCH.md。
- 尚未确认可用的传感器逐帧反馈。无实机延迟结论。

## [ZERO β8]

- 有线 SOF 增加 ±1 μs 调相死区，减少微小扰动下的周期修正。允许小幅相位偏差。
- 无线 LOCK 在倒计时期间跳过队列快照，保留旧版 LOCK、校准与有线回退。
- Crystal 8K 的 CPURAD 将 CAPTURE1 提前至 CC2 写入之前。新增外设写顺序、倒计时与调相边界测试。
- 配置器识别鼠标 β8，升级包与 β7 分目录保存。仅离线验证，仍未实现 SensorLock 或实测端到端延迟。

## [ZERO β7] - 2026-12-24

**状态：鼠标与接收器固件、GUI 代码已完成；离线构建、指令仿真与双升级包完整性验证通过；未刷写 β7 实机。**

### 接收器修复

- **SOF 捕获“本次/上一次”次序写反**：Crystal 8K 的 CPURAD 中，stock 回调在稳态把 `TIMER131.CC0` 低字节写到 `STATE+13`（本次），把旧的 `STATE+13` 移到 `STATE+14`（上一次）。β6 的 IRQ 助手已留下 `CC1=本次、CC2=上一次`，但回调把 CC2 写到 `+13`、CC1 写到 `+14`。β7 交换两个目标偏移，不增加代码尺寸、RAM 或新寄存器写，恢复 stock 字段契约。
- **测试盲点移除**：`_compare_callbacks` 删除 state=3 时硬编码 `78 34` 并改写 stock 结果的归一化；现在直接断言 `(+13,+14)=(CC1低字节, CC2低字节)`，并检查其余内存不变。新增 `beta7_checks.py` 的 7 步 IRQ→回调端到端序列，同时对照 stock 的 CC0 语义；可捕获同类倒序回归。
- **CPUAPP 保持原厂**：继续只修改接收器 CPURAD；USB/HID、RF、TIMER131 与 SOF 状态全在 CPURAD，CPUAPP 为 IPC/系统控制/DVFS 侧，没有相应引用。接收器升级包会重新打包 CPUAPP 原厂 HEX 与修正后的 CPURAD。

### 鼠标与 GUI

- 有线状态应答 `Usb[27]` 新增仅应答位 bit 4（β7 标记）；保留 β6 的 bit 5、既有功能位和 bit 0 LOCK8。SLZ1、快照、板载记录与全部 β6 鼠标功能保持兼容。鼠标固件核心逻辑未改，β7 主要变化是识别标记与相应 GUI/说明。
- GUI 更新为 `OrcusConfig7.exe`，显示 `ZERO β7` 并向下识别 β6/β5；鼠标/接收器升级器定位为 `beta7` 文件。无已证明的新增传感器写调参项，未知帧时序寄存器继续只读。

### 验证与边界

- `verify_release.py` 通过：原厂配方、42 ABI、FPS、手感、快照、保存、消抖、运动路径、有线 SOF、无线 LOCK、ABS、冷启动重放、精细记录边界、接收器 callback/IRQ 与新增 SOF pair 序列均通过；升级包载荷与最终 HEX 逐字节匹配。
- 接收器 SOF 字段当前未找到消费者；修复的是原始时间戳的正确语义，不代表已经形成无线相位闭环或测得延迟收益。实际无线 1/2/4/8 kHz、休眠唤醒、断开重连、按键/滚轮、功耗与端到端延迟仍待实机验证。
- 未向真实设备写入寄存器、未刷写鼠标/接收器/bootloader；官方恢复包仍保留在 `D:\Orcus` 与 β5 前备份目录。

## [ZERO β6 · 软件同步研究增补] - 2026-12-24

**文档与研究增补，无固件字节、安装器载荷或设备配置变更；功能仍为 ZERO β6。**

- 阅读 xbabtech 的 smoothing、downshift、firmware、sensorlock 四篇文章，区分了传感器内部 Motion Sync（缓冲、会增加延迟）、SPI 读取对齐、Viper 硬件 Frame Sync、XA25 SensorLock 以及 Hyperdrako 软件帧锁。
- 从官方控制页下载 XA25 v2.02 的 `xa25v0202.fw`（20,680 字节，SHA-256 `78776743b65ed59d48d98cba93f719195de57e69302ab1294d743a250904eaab`）并只读检查：包是高熵加密/签名数据，控制页仅负责按 8 字节块转发给 bootloader，没有客户端解密逻辑；不能提取 SensorLock 算法或移植到不同 MCU 的 ORCUS。
- 核对本地 EL1/OP1 工具与公开 OpenMouse 协议资料：EL1 的 Motion Sync、Smoothing Tuning、CPI Downshift Tuning 是 EL1 配置字节，原始传感器映射未公开；本地 FWFILE 载荷高熵且没有解密路径，不能当作可直接移植的实现。新增 [SOFTWARE_SYNC_RESEARCH.md](SOFTWARE_SYNC_RESEARCH.md) 记录证据与边界。
- 参考 Hyperdrako/V6S 公开研究：其软件帧锁依赖 `MOTION` 相位反馈、每读 `07:42` U 调制、写入保护与停帧恢复，不能直接照搬。ORCUS 未找到可证明安全的相位观测源；本轮没有添加 Motion Sync 写寄存器、未知寄存器写入或逐读帧率调制。现有软件侧同步仍是有线 SOF 与无线 LOCK/8K LOCK，真实效果待实机测试。
- 在 [README.md](README.md) 增加 xbabtech 对 `06:6B` 与 `05:44` 的说明：`06:6B=0` 不能当作“零静止死区/零平滑”的已证结论；`05:44=0x45` 在其它 PAW3950 上被报道可禁用降档，但 ORCUS 未实机确认。

## [ZERO β6] - 2026-12-24

**状态：固件与 GUI 代码已完成；离线构建、指令仿真与升级包完整性验证通过；未刷写 β6 实机，未新增实机稳定性或延迟数据。**

### 修复

- **板载设置冷启动未真正重放**：β5 在队列初始化时恢复了 RAM 中的 FPS、LOCK、运动路径、消抖档选择、手感和自定义寄存器，并置为“待应用”，但此时传感器尚未就绪，且加载函数没有在传感器就绪后再请求配方。β6 在原厂传感器启动调用 `0x0E07F876`（原目标 `0x0E087D66`）后保留原调用，随后以当前传感器模式调用 `0x0E07EE48`，让传感器线程重新执行当前配置。相同逻辑也覆盖传感器工作线程重启；具体休眠/唤醒路径仍需实机确认。
- **板载精细记录越界**：加载校验现在重新组合 `0C:4D` 与 `18:54` 的平滑值并检查 `0..144`，越界记录不加载。校验器通过等价的短分支和校验和加法维持代码空间。GUI 的板载记录解析也执行相同边界检查。
- **主题切换丢失编辑**：重新构建界面后恢复全部尚未应用的输入（FPS、锁定/提前量、消抖、有线、寄存器和已选手感档），不再静默从设备值覆盖。
- **有线“刷新读数”偏离职责**：只刷新有线状态，不再重置寄存器页未提交输入，也不再误报“已应用并校验”；现在明确提示只读刷新。
- **一次失败误显示断开**：操作异常时保留最后一次已验证的设备显示，同时标记为失效；写入按钮禁用，重新读取成功前不能提交。重新读取操作始终可用。
- **滚轮误改数字输入**：接入共享 `WheelGuardFilter`，焦点在数值框时滚动不会改变参数。

### 版本识别与兼容性

- 有线状态应答的保留字节 `state[25]`（`Usb[27]`）新增仅应答中的 bit 5 版本标记；原有 bit 7/6/bit 0 含义不变。旧 β5 GUI 仍可识别并操作 β6；新 GUI 显示 `ZERO β6`，对 β5 仍回退显示 `ZERO β5`。
- 保留 β5 的 SLZ1 操作号、46 字节能力应答、40 字节传感器快照、板载记录版本 5 与格式；β6 未新增寄存器写权限或调参项。

### 文档与研究

- 新增 [FRAMESYNC_RESEARCH.md](FRAMESYNC_RESEARCH.md)：只读核对 Viper V4 Pro 原生传感器内部帧时序训练与 ORCUS 0.0.1.9 的差异；ORCUS 现有证据不足以安全实现同类硬件训练，`18:40/41/43/46` 与相关模式寄存器保持只读。
- 明确现有“帧率跟随”仅写标称 FPS 寄存器 `07:42/06:53/06:62`；有线 SOF 仅做软件时间戳与共享报告定时器调相；无线 LOCK 仅做报告定时器相对于无线时隙的比较相位，均不等同于传感器内部曝光/帧时序锁定。
- 更新刷写与回退说明；恢复仍使用对应型号的官方 0.0.1.9 升级器，不提供自动刷写或自动回滚。

### 离线验证

- 新增冷启动/启动重放 4 例（包含继续执行真实传感器工作线程并核对 FPS 与手感写回）和精细记录边界 7 例；完整原生回归报告还包含原厂配方、FPS、手感、快照、持久化、消抖、运动路径、有线 SOF、无线 LOCK、ABS 和接收器测试。
- GUI 原生编译通过；`ProtocolTest` 增加 β6 识别、精细值范围拒绝与全预设保存/回读路径；`GuiRegression.cs` 的 EMULATE 窗体回归确认主题重建保留草稿、失败后保留最后设备并禁用写入；升级包解包后逐字节比对载荷与构建产物。
- 仿真结果不能代替真实 USB 主机、中断/定时器抢占、传感器曝光、GPIO、功耗、按键、滚轮或长期稳定性测试。

## [ZERO β5] 及更早

β5 与早期版本的实现及说明保留在 `release/beta5/刷写说明.md` 及 Git 工作树/独立备份中。β5 的主要功能为静止死区、双平滑、CPI 降档 B 位、FPS 跟随 ×1/×2、8K LOCK、有线 SOF、扩展快照与高级设置保存；β6 未删除这些功能。

## 后续实机证据
经用户许可，实际有线 ZERO β7 完成四轮共 200 个 GPIO 快照；P0.08 静止 0/100 低电平，移动 17/100 低电平。第一轮移动未达到预设 20% 保守阈值，仍为优先研究线索而非已确认 MOTION/帧时钟。详见 [PHASE_LIVE.md](PHASE_LIVE.md)。该次仅查询已确认版本及原厂 GPIO GET，没有改配置或刷机；β10 实机仍未验证。
## P0.08 独立实机复测与被动候选证据
见 [PHASE_REPEAT_RESULTS.md](PHASE_REPEAT_RESULTS.md)：用户确认完整六轮及抬起时光标不动。静止0/183低、移动43/181低、抬起0/182低；两个预注册数值门槛通过，是有效表面追踪相关线索，非逐帧证明。仅内存验证安全recipe池可容纳被动夹取/一致性发布候选，且14B记录不超出现有15B算术尾部；44项离线phase回归及现有构建全套过。RAM独占、GPIO真实方向、观测挂钩、SOF/RF和曝光控制仍未证实，未安装、未刷写或启用新功能。
## 独立实验观测固件 MOTION-OBS-E1（未刷写）
[PHASE_OBS_E1.md](PHASE_OBS_E1.md) 记录用户授权准备的鼠标only、手动更新实验包、严格的一次性方向/GRTC观测GET及完整离线验证。已生成独立 release/ORCUS-H20-8K-MOTION-OBS-E1-MOUSE-ONLY.zip；47项phase单测和全套已有/29组新Thumb回归通过。没有运行updater或更改原正式β10、接收器或用户实际β7。不是SensorLock，不宣称实机提速，安装风险与β7恢复步骤见包内README。
