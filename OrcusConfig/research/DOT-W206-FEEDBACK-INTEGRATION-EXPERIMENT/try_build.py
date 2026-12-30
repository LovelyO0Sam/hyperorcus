"""Compile existing candidate in memory only; no output firmware, no device access."""
import traceback,json
from firmware import build
try:
    builder,image=build()
    print(json.dumps({'status':'IN_MEMORY_BUILD_COMPLETED','changes':len(builder.changes),'hardware_tested':False,'artifact_written':False}))
except Exception as e:
    traceback.print_exc()
    print(json.dumps({'status':'BUILD_BLOCKED','exception':type(e).__name__,'message':str(e),'hardware_tested':False,'artifact_written':False}))
    raise SystemExit(1)
