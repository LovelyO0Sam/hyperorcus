# W115 final scheduled calibration poll (offline hypothesis only)
W113 versioned HEX SHA256 78f588d4780a3f8f0378079b4fffb200c4db71834b3ef9c4b36761fb12b97137. W112 has the same original calibration bytes. No device access, no firmware updater, no deployment.

## Original behavior and limited change
The native calibration function 0x0E07F078 is called by original initialization at 0x0E07F278 and runtime recovery at 0x0E07F312. It initializes a count of 46, each loop requests a 1000-unit native delay then successfully or unsuccessfully reads the original 0x6C status. At 0x0E07F0F2 it tests exhausted count *before* checking exact 0x80 ready. Consequently the final already-issued status read can return genuine ready and still take timeout cleanup. Original native READ at 0x0E06DB2C returns one only after both SPI transfers succeed and writes the output byte then; failed read returns zero without replacing it.

This prototype checks successful READ and exact 0x80 before exhaustion. It retains the existing maximum of 46 polls and the identical delay loop. The original timeout close and original successful cleanup remain, with same operations/order. Only if the previously rejected terminal poll successfully returns exact ready, the prototype takes the already existing success branch. No extension, shortened delay, new register, permission or hardware routing. In-place 44-byte block at 0x0E07F0F2 and 2-byte success return branch at 0x0E07F182; 32 bytes actually differ. No new RAM or state; same W113 diagnostic schema, candidate only.

## Verified offline
- Native READ contract across readiness and two transfer failure stages, 16 cases.
- 48 ready-poll indices in ordinary and original boot caller (96 comparisons); 47 unchanged indices each. Final ready at 46 accepted only by prototype after same 46 requests. Overlimit readiness remains rejected.
- Exhaustive 256 final values: only exact 0x80 changes. Sixty failed-read untouched-output cases all preserve stock timeout; additional intentionally contract-inconsistent failed-output mutation demonstrates the new guard rejects it, not a claim of native reachable stale-ready.
- 125 three-attempt native recovery plans. 31 plans avoid at least one retry; seven original final reset branches become the normal eight restoration requests. One all-overlimit plan still uses the exact original reset branch. Sixteen ordinary read/trigger cases unchanged.
- Ordinary W113 512 worker cases and 48 cancellation recoveries unchanged; original diagnostic, route, 96 recipe, 46 unchanged calibration cases, 7 CS and unaffected recovery subset pass.

## Critical limitation and decision
A count-first branch could enforce a deliberate manufacturer deadline. The original code issues the 46th read but enforces a 45th eligible status boundary. Whether late-ready is an invalid sensor clock trim is unknown for ORCUS PAW NEXT I. Nominal delay calls are not an actual measured wall-clock deadline.
[HyperDrako plan/73 at pinned commit 54d2896](https://gitlab.jaceee.dev/open/hyperdrako/-/blob/54d2896430812595195869ed84557678c38374e3/plan/73-review3-followup.md) describes PAW3950 reference-board measurements, where calibration read intervals affected actual frame clock. The reference data are not transferable as ORCUS timing or deadline guarantees. They are reason to treat a late-ready completion as potentially unsafe even without any additional wait. There is no supplied ORCUS manufacturer limit or optical/physical frame acceptance evidence establishing late completion validity.

Do not package or flash W115. Retain original production deadline until actual supported calibration specification or independent physical phase/clock measurements establish that terminal completion is valid. The candidate illustrates the conditional missed completion, not a verified physical bug or SensorLock improvement.

Candidate SHA256: 874d0e897aeb072bdf15da62380b01b323cd73f0aabb51d89f602746ba16192d. Reproduce with python -B verify115.py. The JSON records the branch behavior and the seven avoided modeled reset paths.
