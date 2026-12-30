import ctypes,json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from bounded_observer import module as f,build
from start_observer import BASE
b,im=build()
o={}
for name in ("ring","native_rate"):
 ns=dict(f.__dict__);ns['__name__']='bounded_'+name
 src=(BASE/(name+'.py')).read_text(encoding='utf-8-sig').replace('from firmware import *','')
 exec(compile(src,name,'exec'),ns)
 o[name]=ns[name](b,im)
print(json.dumps(dict(model_only=True,physical_tested=False,**o),indent=2))
