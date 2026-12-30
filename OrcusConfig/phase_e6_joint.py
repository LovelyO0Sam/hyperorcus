"""E6 cross-tabulation, never assigning a timestamp to SPI or a frame ID."""
from collections import Counter


def joint_observation(rows):
    counts = Counter()
    events = Counter()
    for row in rows:
        obs=row['observation']
        counts['windows']+=1
        if not obs['valid']:
            counts['diagnostic']+=1
            continue
        ts,levels,seq=obs['ticks_before_gpio'],obs['levels'],obs['spi_low']
        if len(ts)!=24 or len(levels)!=24 or len(seq)!=24:
            raise ValueError('E6 requires 24 samples per window')
        if any(b not in (0,1) for b in levels) or any(not isinstance(x,int) or not 0<=x<=255 for x in seq):
            raise ValueError('bad E6 data')
        gaps=[t-(ts[i-1] if i else 0) for i,t in enumerate(ts)]
        if not all(3<=g<=127 for g in gaps):
            raise ValueError('invalid E6 gap')
        deltas=[(b-a)&255 for a,b in zip(seq,seq[1:])]
        if any(d>1 for d in deltas):
            counts['ambiguous']+=1
            continue
        if not any(deltas):
            counts['no_counter_change']+=1
        counts['usable']+=1
        for i,delta in enumerate(deltas,1):
            edge=('rise' if levels[i] else 'fall') if levels[i]!=levels[i-1] else 'same'
            # A preemption between the counter timestamp, GPIO and SPI
            # counter load can move an observation across either boundary.
            quality='long' if gaps[i]>15 or gaps[i-1]>15 or (i<23 and gaps[i+1]>15) else 'short'
            events[(quality,delta,edge)]+=1
    return dict(windows=dict(counts),
                intervals=[dict(gap_context=q,spi_increment=d,level_change=e,n=n)
                    for (q,d,e),n in sorted(events.items())],frame_clock_verified=False)
