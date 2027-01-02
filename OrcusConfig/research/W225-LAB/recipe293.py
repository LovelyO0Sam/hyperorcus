"""W293: sync_enter occupied cbnz truncation fix (schema 0x0268).

W280 gate lead U selection grew sync_enter so the
occupied label sat 138B from its cbnz (forward range
+126); Keystone silently truncated the offset into
the not_ready check. W280-W292 therefore ignored an
occupied SPI BUSY gate at arm: sync/legacy table
writes proceeded concurrently with the BUSY owner,
and failure paths released the other owner's BUSY.
W293 uses cmp/bne (+2B in sync_enter). Rest delegates
recipe292. Driver 1.80 / schema 0x0268.
"""
import recipe292

producer = recipe292.producer
share_tails = recipe292.share_tails
delivery = recipe292.delivery
TX = recipe292.TX
NEXT = recipe292.NEXT
DMA = recipe292.DMA
END = recipe292.END
LENGTH = recipe292.LENGTH
install = recipe292.install
guard = recipe292.guard
