from ORCUS import build
import inspect
exec(inspect.getsource(build._candidate).split('    receiver.install')[0]+'    return mouse_builder',build.__dict__)
from superlamzu.common import Builder
orig=Builder.code
def trace(b,name,*a):
 print(name,*[e-t for t,e in b.pools])
 return orig(b,name,*a)
Builder.code=trace
b=build._candidate()
print([(hex(a),e-a) for a,e in b.pools]);print(b.allocations[-4:])

