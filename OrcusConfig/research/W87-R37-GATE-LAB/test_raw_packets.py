from raw_packets import *
import tempfile
frame=bytes(i%251 for i in range(SIZE))
other=frame[::-1]
def row(i,b,start=0,s='s',t=None):
    return dict(zip(FIELDS,[i if t is None else t,s,i,str(start),b.hex()]))
def check(rows,expected):
    got=[]
    r=unpack(rows,lambda m,b:got.append(b))
    assert got==expected and r['frames']==len(expected)
for n in (1,13,63,64,512,1296,2592,3000):
    data=frame+other+b'abc'
    check([row(k,data[j:j+n],int(k==0)) for k,j in enumerate(range(0,len(data),n))],[frame,other])
for k in range(1,SIZE):
    check([row(0,frame[:k],1),row(2,frame[k:]),row(3,other,1)],[other])
a=row(0,b'x',1)
for b in (row(1,frame,s='r'),row(1,frame,t=10001),row(2,frame)):
    check([a,b],[])
check([a,row(1,other,1)],[other])
check([row(0,frame) ],[])
for rows in ([a,a],[row(0,b'x',t=1),row(1,other,t=0)],[row(0,b'')],[row(0,frame,2)]):
    try:check(rows,[])
    except ValueError:continue
    raise AssertionError()
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'a.csv'
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,FIELDS);w.writeheader();w.writerow(row(0,frame+other,1))
    out=p.parent/'out'
    convert(p,out,10000)
    assert (out/'frames.gray').read_bytes()==frame+other
    try:convert(p,out,10000)
    except FileExistsError:pass
    else:raise AssertionError()
Path('raw_packets_test.json').write_text(json.dumps(dict(synthetic=True,gap_positions=SIZE-1,chunk_sizes=8,rejects=4)))
print('PASS fragmented and coalesced packets')
