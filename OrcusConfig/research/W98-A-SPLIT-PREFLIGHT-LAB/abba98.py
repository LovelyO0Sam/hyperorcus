from pathlib import Path
import inspect
from split98 import make,init,trigger; from dual97 import pretrigger96
trace93=pretrigger96.trace93
abba=trace93.abba
lab=Path(__file__).resolve().parent if '__file__' in globals() and __file__!='<stdin>' else Path.cwd()
body=inspect.getsource(abba.main)
ns=dict(abba.__dict__);ns.update(make=make,fresh_init=init,LAB=lab,trigger=trigger)
exec(body,ns);ns['main']()




