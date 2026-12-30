"""Verify the exact installer payloads and exercise the GUI against the built ARM code."""
from pathlib import Path
import hashlib
import json
import sys

root = Path(__file__).resolve().parent
sys.path[:0] = [str(root/'bin/source'),str(Path(sys.argv[1])/'vendor/hyperdrako')]
from ORCUS import package as pkg, mouse as M, sensor, build
from superlamzu.emulation import Arm
from superlamzu.verify import request
from superlamzu.hexfile import Image
import subprocess, base64

from superlamzu.advanced import PRESETS
names = (root/'Timings.cs').read_text(encoding='utf-8-sig')
for idx,(name,u,slow,fast) in enumerate(PRESETS[1:],1):
    assert f'"{idx:02d}    {name}     ·     {u} / {slow} / {fast}"' in names

release = root/'release'/'beta10'
report = json.loads((release/'installers.json').read_text())
for spec in pkg.PACKAGES.values():
    raw = pkg._run('C:/Program Files/7-Zip/7z.exe','x','-so',spec['name'],pkg.PAYLOAD,cwd=release)
    files = pkg._payload(raw,{*pkg.SUPPORT_FILES,*(pkg.T.IMAGES[k].filename for k in spec['roles'])})
    pkg._config(files[pkg.CONFIG],spec,manual=True)
    for role in spec['roles']:
        data = files[pkg.T.IMAGES[role].filename]
        assert hashlib.sha256(data).hexdigest() == report['firmware'][role]['sha256']
        assert data == (build.OUTPUT/build.FILENAMES[role]).read_bytes()
        print(role,'verified')

with Arm(Image(build.OUTPUT/build.FILENAMES['mouse']),layout=sensor.LAYOUT) as arm:
    regs = {(0,16):16}
    page = 0
    rec = bytearray(16)
    def wr(cpu):
        global page
        reg,value = cpu.reg('r0')&255,cpu.reg('r1')&255
        if reg == 127:
            page = value
        else:
            regs[page,reg] = value
        return 1

    def rd(cpu):
        cpu.uc.mem_write(cpu.reg('r1'),bytes([regs.get((page,cpu.reg('r0')),0)]))
        return 1

    def transfer(cpu,write):
        if write:
            rec[:] = cpu.uc.mem_read(cpu.reg('r1'),16)
        else:
            cpu.uc.mem_write(cpu.reg('r1'),bytes(rec))
        return 0

    arm.stub(M.NVM_WRITE,effect=lambda cpu:transfer(cpu,True))
    arm.stub(M.NVM_READ,effect=lambda cpu:transfer(cpu,False))
    arm.stub(M.SCHEDULE_SAVE)
    arm.stub(M.RELOAD_DB)
    arm.uc.mem_map(M.TIMER,4096)
    arm.stub(0x0E084544,value=0xFFFFFFEA)
    arm.stub(M.SET_SENSOR_MODE)
    for delay in sensor.LAYOUT.delays: arm.stub(delay,value=1)
    arm.stub(sensor.WRITE,effect=wr)
    arm.stub(sensor.READ,effect=rd)
    arm.uc.mem_write(M.SENSOR_MODE,bytes([4]))

    arm.uc.mem_write(M.TICKS,bytes([8]))
    arm.stub(M.SENSOR_POST,value=0)
    arm.uc.mem_write(M.SENSOR_READY,bytes([1]))
    assert request(arm,0x16,(0,5,50,1,1),target=M)[0] == 0xa0
    with subprocess.Popen([root/'bin/test.exe'], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as driver:
        for line in driver.stdout:
            report = base64.b64decode(line)
            assert len(report)==65 and report[0]==0 and report[5]==1
            cmd = report[6]
            data = report[7:7+report[4]]
            code,payload = request(arm,cmd,data,target=M)
            assert code == 0xa0
            if cmd == 0x16 and data[1] in (2,5,48):
                arm.run(arm.u32(M.RECIPE_PTR)&~1,4,2)
            if cmd == 0x16 and data[1] == 49:
                arm.uc.mem_write(sensor.LAYOUT.stack+4,(11).to_bytes(4,'little'))
                arm.ends.add(0x0E07F4F0)
                arm.run(0x0E07F3DE)
                arm.ends.remove(0x0E07F4F0)
                assert rec[6] == 255 and rec[8:11] == bytes([50,1,1])
                assert (regs[7,66],regs[6,83],regs[6,98]) == (50,1,1)
            reply=bytes([0,0xa1,0,0,len(payload),1,cmd])+payload
            driver.stdin.write(base64.b64encode(reply.ljust(65,bytes(1)))+bytes([10]))
            driver.stdin.flush()
        assert driver.wait()==0
    print('Native GUI: all presets, custom timing, LOCK, tracking, wired SOF, motion path, ABS, 3 debounce profiles, snapshots and saves verified')

    # Run the shipped dispatcher, including the original vendor recipes.
    for mode in (2,3,4,6,7):
        for variant in (1,2,3):
            for ticks in (1,2,4,8):
                arm.uc.mem_write(M.TICKS,bytes([ticks]))
                arm.uc.mem_write(M.SENSOR_MODE,bytes([mode]))
                for ratio in (1,2):
                    assert request(arm,0x16,(0,2,37+ratio),target=M)[0]==0xa0
                    assert request(arm,0x16,(0,48,88,39),target=M)[0]==0xa0
                    regs.clear()
                    arm.run(arm.u32(M.RECIPE_PTR)&~1,mode,variant,count=200000)
                    mult=32//ticks//ratio
                    assert (regs[7,66],regs[6,83],regs[6,98])==(25,mult,mult)
                    assert (regs[6,107],regs[12,77],regs[24,84],regs[5,68],page)==(16,39,39,4+(mode==2 or variant==1),0)
                    assert request(arm,0x96,(0,48),target=M)[1][2:]==bytes([23,88,39])
    print('Verified 120 combined ratio / fine tuning cases with native recipes')
