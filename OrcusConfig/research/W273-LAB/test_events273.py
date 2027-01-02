"""Pure-logic model for W273: vote carryover + producer split.

Carryover: W271/W272 cleared HW+40 on push>36, but the pushed
marker byte (HW+43) was stored to HW+40 by the next poll's usable
path, so one large push could still cast one offset vote a poll
later. W273 sets HW+42; edge264 consumes it, that poll goes
stale and HW+40 is zeroed. Model the endpoint state machine.
Producer merge loop equivalence: saturating XY merge, lift drop.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "W272-LAB"))
from test_events272 import guard272


def endpoint_sim(carryover, pushes):
    """Poll-accurate: guard runs during poll i (push known), edge
    usable runs at poll i+1 loading old=HW+40, new=HW+43 (byte
    sampled in poll i). Guard push>36 clears HW+40 (and sets
    HW+42 in W273). Returns (votes, offset_votes)."""
    hw40, hw43, flag = 0, 0, False
    polluted43 = polluted40 = False
    votes = offset = 0
    for i, push in enumerate(pushes):
        # edge usable for byte sampled last poll
        if carryover and flag:
            flag, hw40, polluted40 = False, 0, False  # stale, no inherit
        else:
            if hw40 and hw43:
                votes += 1
                if polluted43 or polluted40:
                    offset += 1
            hw40, polluted40 = hw43, polluted43
        # guard + NEXT for this poll
        hw43, polluted43 = i + 1, push > 36
        if polluted43:
            hw40, polluted40 = 0, False
            if carryover:
                flag = True
    return votes, offset


def merge_sim(samples):
    """samples: (x,y,lift) into full depth-2 queue; spare=(10,-5)."""
    sx, sy, merges = 10, -5, 0
    for x, y, lift in samples:
        if lift:
            continue
        sx = max(-32768, min(32767, sx + x))
        sy = max(-32768, min(32767, sy + y))
        merges += 1
    return sx, sy, merges


def main():
    rows = []
    # Single large push in a clean stream.
    pushes = [0] * 20 + [80] + [0] * 20
    v272 = endpoint_sim(False, pushes)
    v273 = endpoint_sim(True, pushes)
    rows.append(('single-push', v272, v273))
    assert v272[1] >= 1 and v273[1] == 0
    # Chronic large push: no offset votes either way (freeze).
    pushes = [80] * 40
    assert endpoint_sim(True, pushes)[1] == 0
    # Clean stream: votes flow.
    v, o = endpoint_sim(True, [0] * 40)
    rows.append(('clean', v, o))
    assert v >= 38 and o == 0
    # Merge loop equivalence incl. saturation and lift drop.
    assert merge_sim([(5, 5, 0), (40000, -40000, 0), (7, 7, 1)]) == (32767, -32768, 2)
    assert merge_sim([]) == (10, -5, 0)
    # Guard semantics unchanged from W272.
    assert guard272(3, 1908, 1736, False) == 96
    for r in rows:
        print(r)
    print('PASS test_events273: carryover closed, merge loop equivalent')


if __name__ == '__main__':
    main()
