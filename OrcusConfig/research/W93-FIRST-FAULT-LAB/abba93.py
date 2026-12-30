from pathlib import Path
import inspect
from trace93 import abba,make,init
lab=Path(__file__).resolve().parent if '__file__' in globals() and __file__!='<stdin>' else Path.cwd()
body=inspect.getsource(abba.main)
ns=dict(abba.__dict__);ns.update(make=make,fresh_init=init,LAB=lab)
exec(body,ns);ns['main']()
