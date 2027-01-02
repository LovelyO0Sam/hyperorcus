from ORCUS import build
import inspect
exec(inspect.getsource(build._candidate).split('    receiver.install')[0]+'    return mouse_builder',build.__dict__)
b=build._candidate()
print([(hex(a),e-a) for a,e in b.pools]);print(b.allocations[-4:])
