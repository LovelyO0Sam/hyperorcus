# W288 — dispatcher page extraction fix (protocol 0x0263)

Schema `0x0263`, configurator 1.72. Not verified on real
hardware; not a zero-bug claim. W276–W279 adaptive mode
remains do-not-flash; do not enable the idle probe on W285.

**W282–W287 dispatcher bug:** W282 folded the b2 magic
compare to magic+10 to fit the merged body3 check, but
dropped the subtraction that turned packet+12 (magic+page)
into the page number in r7. Every downstream compare uses
the page (run 8/9/15, get_tail 4, get_cfg/run_tail 8), so
GET page4 (sampling/delivery) and GET page8 (config read)
hit the reject tail, and SET page8 (APPLY), SET page9
(stop) and SET page15 (reinit) fell through to the stock
pass path. Only the page10 feed/arm route, compared
against magic+10 directly, still worked. Unicorn route
tracing against W281 confirms all of this; the W282 test
only exercised the feed route and body rejects, which is
how it shipped.

W288 restores the extraction (`movw` magic; `subs`;
`cmp #10`, +2B in b2 absorbed by the pool tail). Producer,
guard, edge, controller and all mode paths are W287
verbatim. Pools **23B/8B** (was 25B/8B).

Verification: `test_events288.py` (route tracing for
GET4/GET8/SET8/SET9/SET15/feed/reject/word8, W287
contrast, b2 disassembly, schema, historical W253–W287
rebuilds byte-identical). Driver source synced; not
compiled on Windows here, `test_r1_w288.ps1` added.

`W288.hex` SHA256:
`0f1886a8ae708f5c825b2aa823e0cbd1bc6987eb66182b897b1ef64a77bc7245`
