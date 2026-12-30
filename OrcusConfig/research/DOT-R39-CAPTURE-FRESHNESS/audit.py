"""Abstract capture attribution audit. No hardware, radio traffic, or firmware builds."""
import itertools, json

EVENTS=('capture_A','read_A','clear_A','capture_B','read_B','clear_B')


def ordered_schedules():
    for seq in itertools.permutations(EVENTS):
        i={v:n for n,v in enumerate(seq)}
        if (i['capture_A']<i['capture_B'] and i['capture_A']<i['read_A']<i['clear_A']<i['read_B']<i['clear_B'] and i['capture_B']<i['read_B']):
            yield seq


def replay(seq):
    # Phase numbers are invented for a normal accepted-window model, not measurements.
    captured=None; observed={}
    for action in seq:
        kind,label=action.split('_')
        if kind=='capture': captured=(label,20 if label=='A' else 22)
        elif kind=='read': observed[label]=captured
        else: captured=None
    return {'schedule':seq,'observed':observed,'wrong_identity':sum(v is not None and v[0]!=k for k,v in observed.items()),'missing':sum(v is None for v in observed.values())}


def admit(expected_identity, snapshot, last_identity):
    # Reference requires independently validated identity, not guessed from phase.
    if snapshot is None or snapshot[0] != expected_identity or expected_identity == last_identity:
        return None
    return snapshot[1]


def main():
    rows=[replay(s) for s in ordered_schedules()]
    print(json.dumps({'model_only':True,'physical_schedule_reachability_proven':False,'rows':rows,'wrong_schedules':sum(r['wrong_identity']>0 for r in rows),'missing_schedules':sum(r['missing']>0 for r in rows)},indent=2))

if __name__=='__main__':main()
