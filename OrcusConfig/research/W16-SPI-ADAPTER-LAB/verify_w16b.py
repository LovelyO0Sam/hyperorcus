"""Check component images plus the actual lifecycle image without device I/O."""
import json
from pathlib import Path
import config_worker_replay,split_burst_replay,split_timer_replay,sof_timebase_replay
import worker_handoff_replay,lifecycle_replay

def checks(candidate):
    if not __debug__:raise RuntimeError('Run without -O')
    results={}
    for mod in (config_worker_replay,split_burst_replay,split_timer_replay,sof_timebase_replay,lifecycle_replay):
        results[mod.__name__]=mod.run_tests() if mod is split_burst_replay else mod.main()
    results['final_image_sessions']=worker_handoff_replay.main(candidate[:3])
    return results

if __name__=='__main__':print(json.dumps(checks(lifecycle_replay.build_lifecycle()),indent=2))

