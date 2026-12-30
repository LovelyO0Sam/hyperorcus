"""W232 Thumb and transition histogram regression, no device access."""
from test231 import *
import recipe232

CC1=TIMER+0x544

def run_probe(b,im,signal,packet=None):
    with Arm(im,layout=S.LAYOUT) as m:
        if packet is None:
            start(m,int(signal=='independent'))
        else:
            init_hw(m)
            assert call(m,setpkt(0x7f5a))[0]==160
            assert call(m,packet)[0]==160
        assert frame(m,b,full=True)==70
        counts=[0]*4
        prev=0
        history=[0]*10+[1]
        for i in range(8188):
            bit=history[-1]
            history.append(history[-11]^history[-9])
            assert m.u32(CC1)==416+64*bit
            counts[2*prev+bit]+=1
            frames=1+prev-bit if signal=='linked' else 1
            x,y=(-32768,-32768) if signal=='max' else (-12*frames,0)
            assert frame(m,b,x,y,full=i<150)==70
            prev=bit
        assert counts==[2044,2048,2048,2048]
        assert m.u32(CC1)==416 and m.u32(HW+64)==0x10004
        reply=call(m,getpkt(4))
        assert reply[14:16]==bytes.fromhex('2c02')
        values=list(struct.unpack('<8H',reply[28:44]))
        expected=[0,2048,0,0,24528,0,49152,24576] if signal=='linked' else [0]*4+[n*(31 if signal=='max' else 12) for n in counts]
        assert values==expected,values
        print(signal,values)
        return reply


def guards(b,im):
    for offset in (8,100,121,124,None,'lift','stop'):
        with Arm(im,layout=S.LAYOUT) as m:
            start(m)
            frame(m,b,full=True)
            assert m.u32(CC1)==480
            if offset=='stop':
                assert call(m,setpkt(0x7f59))[0]==160 and m.u32(CC1)==0
                assert call(m,setpkt(0x7f5a))[0]==160 and m.u32(CC1)==416
                continue
            if isinstance(offset,int): m.uc.mem_write(HW+offset,b'\1')
            frame(m,b,status=0xac if offset=='lift' else 0xa4,quality=191 if offset else 0)
            assert m.byte(HW+64)==5 and m.u32(CC1)==416


if __name__=='__main__':
    b,im=recipe232.build()
    old,base=recipe231.build()
    assert Image(Path('W232.hex')).mem==im.mem
    assert Image(Path('W231.hex')).mem==base.mem
    for flags,fps in [(0,0)]+[(2,k) for k in range(13)]:
        for group in (0,1):
            assert sample(b,im,flags|group,fps)==sample(old,base,flags|group,fps)
    manual_boot(b,im,0x22c)
    guards(b,im)
    for signal in ("linked","independent","max"): run_probe(b,im,signal)
    regression(im)
    assert all(dict(exercise(recipe232.build)).values())
    sensor(im,0x22C)
    for fn in (stock_apply,smooth_apply,combined_apply,smooth_fail): fn(b,im)
    clocks(im,Image(Path('previous/W222.hex')),clock320.MOUSE)

    import factory_check as fc
    import test_wireless_cfg as wireless
    assert wireless.run(im,16,0x26,0x28)[:3]==(160,0x26,0x28)
    for entry in S.RECIPES.FLASH_RECIPES:
        assert test210.recipe_events(im,entry,target=S.RECIPES,runner=S.run)==test210.recipe_events(b.image,entry,target=S.RECIPES,runner=S.run)
    baseline=fc.run_image(b.source)
    assert len(baseline)==192 and fc.run_image(Path('W232.hex'))==baseline
    assert test210.check(im)==768
    results={'factory':192,'ordinary':768,'phase_profiles':28,'recipes':7}
    for name in ('hard_recovery repeated_stop takeover real_pipeline deferred_test register_guards '
                 'wrap_stats route_order realign bench_guard hw_pages reinit_cmd bench random_state_fallback hw_feed sync_fail').split():
        results[name]=getattr(test210,name)(b,im)
    import json,hashlib
    results['hex_sha256']=hashlib.sha256(Path('W232.hex').read_bytes()).hexdigest()
    Path('test232.json').write_text(json.dumps(results,indent=2))
    print(results)
