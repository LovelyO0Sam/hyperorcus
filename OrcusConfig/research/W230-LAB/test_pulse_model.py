from pulse_model import analyze, free_running, triggered
assert abs(analyze(free_running(8000, 93.75))[0] - 0.75) < 1e-12
assert abs(analyze(free_running(8000, 100.0))[1] - 0.8) < 1e-12
assert analyze(triggered(8000)) == (0.0, 0.0)
print('PASS synthetic cadence: 4/3 -> 0.75 three-beat, 5/4 -> 0.80 four-beat, triggered -> no beat')


def frame_ids(delay, offsets):
    # Ideal single result per trigger, read latches the latest completed ID.
    return [(125*n + offset - 26 - delay)//125 for n, offset in enumerate(offsets)]


def increments(ids):
    return [b-a for a,b in zip(ids, ids[1:])]


for delay in (40, 60):
    assert increments(frame_ids(delay, [70]*97)) == [1]*96
# Illustrative offsets only, no assertion about SPI timing feasibility.
assert increments(frame_ids(44, [68,72]*48+[68])) == [2,0]*48
assert increments(frame_ids(44, [72,68]*48+[72])) == [0,2]*48
print("PASS frame-age ambiguity and alternating read boundary model")
