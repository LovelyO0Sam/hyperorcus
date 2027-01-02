# AUDIT300 results

- sync_enter U selection / legacy sequences / axis retry: PASS
- failure injection 22 writes: PASS (axis retry excepted)
- occupied gate: **FAIL on W280–W292** (cbnz truncation,
  138B > +126) — fixed in W293, see W293-LAB.
- Firmware unchanged in this lab; pools 37B/8B (W292).
