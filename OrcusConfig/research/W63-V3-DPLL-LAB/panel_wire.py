from build import *
from start_deadline import load
gui=ROOT/'control-studio-w63-r27'
with tempfile.TemporaryDirectory(dir=HERE) as folder:
 t=Path(folder);frames=[]
 for version in (49,50,51,52,53,54,55,56,57,58,59,60,61,62,63):
  p=HERE if version==63 else HERE.parent/'W62-MOTION-SNAPSHOT-LAB' if version==62 else HERE.parent/'W61-RING-READ-LAB' if version==61 else HERE.parent/'W60-RING-BOUNDS-LAB' if version==60 else HERE.parent/'W59-QUEUE-TAIL-LAB' if version==59 else HERE.parent/'W58-PACKED-QUEUE-LAB' if version==58 else HERE.parent/'W57-QUEUE-LAB' if version==57 else HERE.parent/f'W{version}-R27'
  _,im,fn,_=load('wire_mouse'+str(version),p/'mouse23.py').mouse()
  r=load('wire_runner'+str(version),p/'replay.py')
  for mode in (1,11,13,15,2,72,12,14,16):
   with Arm(im,layout=S.LAYOUT) as m:
    st,sensor=r.init(m,im,fn,mode)
    r.stop(m,fn,sensor)
    def get(op=None):return r.command(m,fn,op,3 if op and op>=2 else None)
    frames.extend([get(),get(),get(mode)])
    m.put32(M.TIMER+0x304,0x10000);m.run(fn['worker'])
    frames.extend([get(),get(),get(0)])
    m.put32(M.TIMER+0x304,0x10000);m.run(fn['worker'])
    frames.append(get())
 (t/'frames.bin').write_bytes(b''.join(frames))
 sources=[HERE/'WireCheck.cs',gui/'Panel29.cs',gui/'test-output/NativeMockDevice.cs',HERE/'Control.cs',HERE/'NativeProtocol.cs',ROOT/'control-studio-v3/OrcusTransport.cs',ROOT/'Advanced.cs',ROOT/'Timings.cs',ROOT/'WiredProtocol.cs']
 subprocess.run(['C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe','/nologo','/define:EMULATE','/main:OrcusConfig.WireCheck','/out:WireCheck.exe',*sources],cwd=t,check=True)
 result=subprocess.check_output([t/'WireCheck.exe'],cwd=t)
 print(result);(HERE/'panel_wire.log').write_bytes(result)
