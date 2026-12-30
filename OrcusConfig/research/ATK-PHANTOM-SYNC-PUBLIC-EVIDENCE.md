# ATK Phantom Sync public package evidence (2026-12-26)

Official public lists:
- https://api-hub-cloud.atk.pro/firmware/14139/4882/phantom/list
- https://api-hub-cloud.atk.pro/firmware/14139/4853/dongle/list

Official release notes for mouse 1.1.9 and GEM receiver 3.1.9 announce Absolute Shark Sync BETA and require each other. Source packages (four unmodified files) are under D:\atk\ATK-PHANTOM-SYNC-RESEARCH. The immediately preceding versions were retained for comparison.

| Package | Length | SHA-256 |
|---|---:|---|
| Phantom 1.1.9 | 399142 | 767f97731f63edeb60ddcd3a77390d229c5fae08d1ed3d1f14630be659f776f0 |
| Phantom 1.1.8 | 352683 | babaa319a60ba23d8cec74fd77146305ef05e67ca4e4d2e30eb67c0c09818039 |
| GEM 3.1.9 | 265415 | 057e915836ba5371a59fb509235cf2b3ccfa51e3e306801dcb8fa8f74f956053 |
| GEM 3.1.8 | 248051 | 6ff2b3aa2ba118173ff2d456466e73f87dae1e48730eff80b0d9dfa32b0513b3 |

Both new files have a plaintext MCUboot image at file offset 0x400 with 2048-byte header, encryption flag clear, and SHA-256, KEYHASH, ECDSA signature TLV types present. The original SHA-256 image digests match. Signatures themselves have not been verified against a trusted key; no signing or protected mechanism was altered. See https://docs.mcuboot.com/design.html . Older packages do not expose the same valid MCUboot header/string records; their packaging may differ.

Read-only corroboration of the *already published* Nuitfanee reference: mouse 1.1.9 contains one exact nine-byte motion burst command at offset 0x60e70 and one exact two-write command pair at 0x60e7c. The latter is 12 bytes later. Neither complete byte string is directly visible in the preceding 1.1.8 package. Neither full reference configuration string is directly present in 1.1.9; this comparison does not establish runtime ordering, frame semantics, or identical configurations. New image string pixart_phase_worker is present at offset 0x5eb7c. Five known string addresses support candidate image link base 0x10800. No protected portion was decrypted; no device was used.

ORCUS comparison: stock synchronous register helper already implements ordinary two-byte writes, but it transitions through a synchronous transfer routine that calls a wait helper with both timeout words set to all ones. It is not a demonstrated bounded 4-us hardware comparator path. Using that existing blocking helper twice in the timed frame is not an acceptable substitute for verified nonblocking SPI ownership and completion. W15 existing burst start/END replay has verified 7/9-byte basic DMA completion, but only the first six motion bytes are consumed. R3 provides the reference status/quality acceptance and 8 Mbps schedule model. Next step is a bounded asynchronous execution and restore mechanism under existing verified SPI ownership; no flashable frame-sync image is asserted.
