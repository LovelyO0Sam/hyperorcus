from analysis64 import *
from checks64 import verify
import segments,stress
if not __debug__:raise RuntimeError()
meas,meta=wired()
assert json.loads((base/'results.json').read_bytes())==json.loads(json.dumps(dict(real=meas,offline_routes=paths(meta),offline_0742=scripts())))
assert json.loads((base/'bounds.json').read_bytes())==json.loads(json.dumps(dict(model_only=True,bracket_compatible_1us_pulses=stress.alias(),segmented=stress.segmented())))
assert json.loads(json.dumps(segments.run()))==json.loads((LAB/'segments.json').read_bytes())
print(verify(*build())[0])
print('PASS')
