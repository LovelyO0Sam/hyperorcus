from pathlib import Path
import ast,json,unittest,hashlib
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
SOURCE=ROOT/'release/W210C-R41-EXPERIMENTAL/Tools/w167_diag.py'
PATCH=P/'w167_diag.py'
def extract(path,clock):
    tree=ast.parse(path.read_text(encoding='utf8'))
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('interval','monitor')]
    ns={'time':clock,'stats':lambda _:clock.get(),'wait_active':lambda _:None}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
    return ns
def s(f=0,d=None,e=0,cb=None,mode=3,pending=0):
    return dict(frames=f,decoded=f if d is None else d,callbacks=f if cb is None else cb,errors=e,mode=mode,pending=pending)
class Clock:
    def __init__(self,durations,states):self.t=0;self.durations=iter(durations);self.states=iter(states)
    def perf_counter(self):return self.t
    def sleep(self,dt):self.t+=dt
    def get(self):self.t+=next(self.durations);return next(self.states)
class Test(unittest.TestCase):
    def test_original_reset(self):self.assertGreater(extract(SOURCE,None)['interval'](s(8000),s(4),1)['estimated_frame_hz'],4e9)
    def test_reset(self):
        with self.assertRaisesRegex(RuntimeError,'decreased'):extract(PATCH,None)['interval'](s(8000),s(4),1)
    def test_counters(self):
        for k in ('frames','decoded','callbacks','errors'):
            a,b=s(100,e=10),s(200,e=11);b[k]=0
            with self.assertRaisesRegex(RuntimeError,k):extract(PATCH,None)['interval'](a,b,1)
    def test_time(self):
        for dt in (0,-1,float('inf'),float('nan')):
            with self.assertRaises(ValueError):extract(PATCH,None)['interval'](s(),s(8000),dt)
    def test_residual(self):
        r=extract(PATCH,None)['interval'](s(100,pending=1),s(200,d=199,pending=2),1)
        self.assertEqual(r['pending_accounted_residual'],0);self.assertIsNone(r['rejected_reads']);self.assertFalse(r['exposure_lock_verified'])
    def test_old_slow_read(self):
        c=Clock([3],[s(100)])
        with self.assertRaises(UnboundLocalError):extract(SOURCE,c)['monitor'](None,1)
    def test_new_slow_read(self):
        c=Clock([3,.1],[s(100),s(10100)])
        with self.assertRaisesRegex(RuntimeError,'overlap'):extract(PATCH,c)['monitor'](None,1)
    def test_normal(self):
        c=Clock([.02,.02],[s(100),s(8100)])
        r=extract(PATCH,c)['monitor'](None,1)
        self.assertEqual(r['samples'],2);self.assertEqual(r['interval']['frames'],8000)
        lo,hi=r['interval']['frame_hz_bounds']
        self.assertLessEqual(lo,r['interval']['estimated_frame_hz']);self.assertGreaterEqual(hi,r['interval']['estimated_frame_hz'])
    def test_middle_decrease(self):
        c=Clock([.02,.02,.02],[s(100),s(99),s(8100)])
        with self.assertRaisesRegex(RuntimeError,'decreased'):extract(PATCH,c)['monitor'](None,2)
    def test_mode(self):
        c=Clock([.02,.02],[s(100),s(110,mode=0)])
        with self.assertRaisesRegex(RuntimeError,'inactive'):extract(PATCH,c)['monitor'](None,1)
    def test_no_progress(self):
        c=Clock([.02,.02],[s(100),s(100)])
        with self.assertRaisesRegex(RuntimeError,'no observed'):extract(PATCH,c)['monitor'](None,1)
if __name__=='__main__':
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='9d659890892203dc26bcf6e1d804175ebaee864d3b90d4f305be67472d786da4'
    unittest.main()

