"""Compare three exact, locally available factory images. Read-only offline.

No actual sensor I/O: SPI/board GPIO/delay operations are explicitly emulated.
A matching recipe is not a product-identification result or a register datasheet.
"""
from pathlib import Path
import sys,hashlib,json
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'bin/source'),r'D:\SuperLamzu']
from ORCUS import target as O,sensor as S
from superlamzu import target as T
from superlamzu.hexfile import Image
from superlamzu.emulation import Arm,sensor_run,THORN_LAYOUT
from MAYA_X_V2 import target as Q,sensor as M
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS,CS_GRP_CALL
from capstone.arm import ARM_OP_IMM,ARM_REG_R0

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def identify(image,layout,probe,rd,services,gpio,expected):
    with Arm(image,layout=layout) as c:
        if gpio:c.uc.mem_map(0x5f938000,4096)
        for a in services:c.stub(a,value=0)
        reads=[];val=0
        def read(a):
            assert a.reg('r0')==0;reads.append(0)
            a.uc.mem_write(a.reg('r1'),bytes([val]));return 1
        c.stub(rd,effect=read)
        for val in range(256):
            reads.clear();c.run(probe)
            assert c.reg('r0')==expected.get(val,0)
            assert len(reads)==(1 if val in expected else 11)
    return dict(cases=256,product_id_return_map={hex(k):v for k,v in expected.items()},
                unrecognized_retries=11,actual_hardware_id_read=False)

def direct_reads(im,rd,extra,copies):
    cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);cs.detail=True
    def runtime(a):return next((d+a-f for f,d,n in copies if f<=a<f+n),a)
    targets={rd,*extra}
    for a in range(im.base,im.end-7,2):
        if im.get(a,4)==bytes.fromhex('5ff800f0') and im.u32(a+4)==rd|1:targets.update((a,runtime(a)))
    out=[]
    for a in range(im.base,im.end-3,2):
        raw=im.get(a,4)
        if int.from_bytes(raw[:2],'little')&0xf800!=0xf000:continue
        i=next(cs.disasm(raw,runtime(a),count=1),None)
        if not i or not i.group(CS_GRP_CALL) or i.operands[-1].type!=ARM_OP_IMM or i.operands[-1].imm not in targets:continue
        value=None
        for start in range(a-2,a-22,-2):
            seq=list(cs.disasm(im.get(start,a+4-start),runtime(start)))
            if not seq or seq[-1].address!=runtime(a):continue
            for j in reversed(seq[:-1]):
                if j.group(CS_GRP_CALL):break
                if ARM_REG_R0 not in j.regs_access()[1]:continue
                if j.mnemonic in ('movs','mov','mov.w','movw') and j.operands[-1].type==ARM_OP_IMM:value=j.operands[-1].imm
                break
            if value is not None:break
        assert value is not None,(hex(a),'unresolved direct read')
        out.append(dict(flash=hex(a),runtime=hex(runtime(a)),reg=hex(value)))
    assert all(e['reg']!='0x53' for e in out)
    return out

def status_gate(im):
    # The second motion-burst byte and singleton reg0x15 fill the same native
    # status cell. Actual entry accepts only B7/BF with the secondary flag clear.
    with Arm(im,layout=S.LAYOUT) as c:
        starts=[];fallback=[]
        def burst(a):starts.append((a.reg('r0'),a.reg('r1')));return 1
        def fail(a):fallback.append(1);return 0
        c.stub(0xe087d88,value=0);c.stub(0xe06dc34,effect=burst);c.stub(0xe07eeb4,effect=fail)
        for val in range(256):
            for flag in (0,1):
                c.uc.mem_write(0x2300f382,b'\x01');c.uc.mem_write(0x2300f377,bytes([val,flag]))
                c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
                starts.clear();fallback.clear();c.run(0xe07efbc)
                good=(val in (0xb7,0xbf) and flag==0)
                assert starts==([(0x16,6)] if good else []) and len(fallback)==int(not good)
    return dict(cases=512,accepted_status=['0xb7','0xbf'],flag0_only=True,start_reg='0x16',length=6,
                fallback_on_other_status=True,exposure_counter_verified=False)

def run():
    paths=(O.IMAGES['mouse'].path,Path(r'D:\SuperLamzu\firmware')/T.STOCK.name,Q.STOCK)
    want=(O.IMAGES['mouse'].sha256,'d1149721c9ab73cd7fa55c8114fc3cbe9c7cf651ad22dabed7fc1b1d575becfd',
          'f09bb0222f8ca3f2c2a886d8ba7bf9f6ad8abbd184859dd0002b60249d1220b1')
    assert tuple(map(digest,paths))==want
    images=tuple(map(Image,paths));a,b,c=images
    tr=lambda im,e,args=(),rd_value=0xa5:sensor_run(im,e,T.WR,T.RD,rd_value=rd_value,args=args,mapped=True,layout=THORN_LAYOUT)
    facts=(('ORCUS',a,S.run,S.STARTUP,S.RECIPES.FLASH_RECIPES,S.LAYOUT,0xe0729b0,S.READ,(),(0xe0728b8,0xe085394),True,{0x51:1,0x53:2,0x6e:4},27),
           ('THORN',b,tr,0xe086f7a,T.FLASH_RECIPES,THORN_LAYOUT,0xe071a14,T.RD,(),(0xe071a08,0xe084576),True,{0x51:1,0x53:2,0x6e:4},27),
           ('MAYA',c,M.run,Q.SENSOR_STARTUP,Q.FLASH_RECIPES,M.LAYOUT,0x2007b444,Q.NATIVE_RD,(Q.RD,),(0x2007b430,0x2007b41c,0x2007b416),False,{0x51:2,0x53:3,0x6e:4},34))
    results={};lists={}
    for (name,im,runner,init,recipes,layout,probe,rd,extra,services,gpio,idmap,num),h in zip(facts,want):
        rx=direct_reads(im,rd,extra,layout.copies);assert len(rx)==num
        traces=[]
        for rv in (0,0xa5,0xff):
            traces.append([tuple((e['op'],e['page'],e['reg'],e['value']) for e in runner(im,entry,rd_value=rv)) for entry in (init,*recipes)])
        lists[name]=traces
        bank18=tuple((r,v) for op,page,r,v in traces[0][0] if page==0x18 and r!=0x7f)
        assert len(traces[0][0])==268 and len(bank18)==47
        assert all(len(s)==136 for s in traces[0][1:])
        assert all(not(op=='write' and page==0x18 and r==0x40) for seq in traces for script in seq for op,page,r,v in script)
        results[name]=dict(stock_sha256=h,probe=identify(im,layout,probe,rd,services,gpio,idmap),direct_reads=rx,
             startup_bank18={hex(k):hex(v) for k,v in bank18},startup_transactions=268,recipe_transactions=136,
             native_recipes=len(recipes),no_bank18_reg40_write=True)
    assert lists['ORCUS']==lists['THORN']
    for index in range(3):assert lists['ORCUS'][index][0]==lists['MAYA'][index][0]
    matches=[]
    for i,k in enumerate((0,1,2,3,4,5,6,9)):
        first,second=lists['ORCUS'][1][i],lists['MAYA'][1][k]
        matches.append(dict(orcus_script=i,maya_script=k,differences=[(x,y) for x,y in zip(first,second) if x!=y]))
    return dict(references=results,orcus_thorn_identical_transactions_24_scripts=True,all_startup_transactions_identical=True,
                maya_corresponding_script_differences=matches,orcus_burst_second_byte=status_gate(a),
                hardware_measurement=False,public_register_semantics_not_proven=True)

if __name__=='__main__':print(json.dumps(run(),indent=2))