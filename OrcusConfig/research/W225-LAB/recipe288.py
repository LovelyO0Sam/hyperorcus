"""W288: dispatcher page extraction fix (schema 0x0263).

W282 folded the b2 magic compare to magic+10 to fit the
merged body3 check, but dropped the subtraction that turned
packet+12 (magic+page) into the page number in r7. Every
downstream dispatcher compare uses the page (run 8/9/15,
get_tail 4, get_cfg/run_tail 8), so on W282-W287 GET page4
and page8 fell through to the reject tail and SET page8/9/15
fell through to the stock pass path; only the page10 feed
route (compared against magic+10 directly) still worked.
Unicorn route tracing confirms this against W281.

W288 restores the extraction for +2B (movw magic; subs;
cmp #10 instead of movw magic+10; cmp), absorbed by the
2B pool fragment after the merged b2.
Producer, guard, edge and all mode paths are W287 verbatim.
"""
import recipe287

share_tails = recipe287.share_tails
consumer = recipe287.consumer
guard = recipe287.guard
install = recipe287.install
delivery = recipe287.delivery
TX = recipe287.TX
NEXT = recipe287.NEXT
AFTER_READ = []
IDLE_FLAG = recipe287.IDLE_FLAG
should_probe = recipe287.should_probe
barrier_action = recipe287.barrier_action
producer = recipe287.producer
