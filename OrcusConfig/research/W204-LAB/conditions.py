from firmware import *
import re,itertools
sdk=LAB.parent/'FLASH-MOTION-LAB'/'sdk'
def audit():
 h=(sdk/'nrf54h20_application_peripherals.h').read_text('utf8')
 d=(sdk/'nrf54h20.dtsi').read_text('utf8')
 facts={}
 for key,val in dict(DPPIC133_CH_NUM_SIZE=8,TIMER131_CC_NUM_SIZE=6,TIMER131_PCLK_MHZ=16,SPIM130_CORE_FREQUENCY=16,SPIM130_MAX_DATARATE=8,SPIM130_FEATURE_HARDWARE_CSN_PRESENT=1).items():
  facts[key]=int(re.search(r'#define\s+'+key+r'\s+(\d+)',h)[1])
  assert facts[key]==val
 for name,addr in [('timer131','9a3000'),('spi130','9a5000'),('dppic133','9a1000')]:
  node=d.split(name+':')[1].split('};')[0]
  assert addr in node and 'status = "disabled"' in node
  if name=='spi130':assert 'DT_FREQ_M(8)' in node
 stock=Image(T.IMAGES['mouse'].path)
 assert stock.u32(0xe067000+4*(16+419))==0xe075985
 words={hex(a):hex(stock.u32(a)) for a in stock.mem if a%4==0 and a+3 in stock.mem and (stock.u32(a)&0xeffff000) in (0x4f9a1000,0x4f9a2000,0x4f9a3000,0x4f9a5000)}
 cfg={int(a,16):int(v,16) for a,v in json.loads((sdk.parent/'evidence/spi_grtc.json').read_text())['spim130_init_writes']}
 assert [cfg[x] for x in (0x610,0x554,0x52c,0x5b0)]==[0xffffffff,6,2,2]
 # All times are synthetic 16 MHz timer ticks. Demand pause inside the first byte.
 def check(at):
  valid=cases=0
  for a,b,c,s,r in itertools.product(range(5),repeat=5):
   cases+=1
   start=16+c+2
   valid+=96+b+2+32+2<156 and 96+b-32-a>=48 and start<at+s<start+16 and 96+r-start-16>=16 and 96+r+128+2<256
  return [valid,cases]
 assert check(28)==[3125,3125]
 return dict(defines=facts,aligned_possible_literals=words,cpurad_only=True,actual_grant=None,stock_csn='disconnected',stock_mhz=8,synthetic_ticks_jitter=[0,4],cc3_36=check(36),cc3_28=check(28),hardware=False)
if __name__=='__main__':
 r=audit();print(r);(LAB/'conditions.json').write_text(json.dumps(r,indent=2))
