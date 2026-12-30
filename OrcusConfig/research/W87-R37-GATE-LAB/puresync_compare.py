"""Read-only PureSync code fingerprint and stock ORCUS recipe census."""
import json,sys
from pathlib import Path
from intelhex import IntelHex
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
sys.path.insert(0,'../DEEPSEEK-FRAME-LAB')
from sensor_stock_audit import S,T,Image,READ_STUBS,sha256,EXPECTED_SHA
def check(path):
    im=IntelHex(path)
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
    for start,sig in {0x3fc06:'022d40f04480b4f962000630218a884280f201800846421d618a8a4200f220800122a275',
                      0x3fc54:'01201865d3f850150531628a914240f20680002084f840001c2000f00fb8207a617a00f097f80028',
                      0x3fc94:'d3f84821002a00f031800022c3f8482194f85500002840f03d80a579002d00f01e80032d80f01b8094f84000002800f01680207a617a022d40f00180a17a00f069f80028',
                      0x3fe24:'44f0800030707570a6f208020223002007f20071ce630b644a608b60',
                      0x3f308:'7f200721b84740204121b8477f200621b847532096f8e810b847542096f8e910b847'}.items():
        data=bytes.fromhex(sig)
        if im.gets(start,len(data))!=data: raise ValueError(hex(start))
        for i in md.disasm(data,start):print(hex(i.address),i.mnemonic,i.op_str)
def census():
    path=T.IMAGES['mouse'].path
    assert sha256(path)==EXPECTED_SHA
    im=Image(path)
    output={}
    for stub in READ_STUBS:
        groups={}
        for m in range(1,9):
            for v in range(4):
                events=S.run(im,S.DISPATCH,args=(m,v),rd_value=stub)
                key=' '.join('%02X/%02X=%02X'%(e['page'],e['reg'],e['value']) for e in events
                    if e['op']=='write' and (e['page'],e['reg']) in [(6,83),(6,84),(7,66),(7,64)])
                groups.setdefault(key or 'none',[]).append([m,v])
        output[str(stub)]=groups
    assert len(output)==3 and all(sum(map(len,g.values()))==32 for g in output.values())
    Path('puresync_profiles.json').write_text(json.dumps(output,indent=2))
    print('identical groups across read stubs',all(x==output['0'] for x in output.values()))
    for key,g in output['0'].items():print(key,len(g))
if __name__=='__main__':
    if len(sys.argv)>1:check(sys.argv[1])
    census()

