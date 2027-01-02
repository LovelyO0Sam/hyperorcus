"""ABBA GPIO pattern analysis. Not an exposure lock or optical measurement."""
import math,json,sys
def fisher_two_sided(a,b,c,d):
    n=a+b+c+d;k=a+c;row=a+b
    if not n or not row or row==n:return None
    denominator=math.comb(n,row)
    def numerator(x):return math.comb(k,x)*math.comb(n-k,row-x)
    observed=numerator(a)
    return sum(numerator(x) for x in range(max(0,row-(n-k)),min(row,k)+1) if numerator(x)<=observed)/denominator
def analyze(a,b):
    if any(len(v)!=8 or any(type(x)!=int or not 0<=x<=255 for x in v) for v in (a,b)):raise ValueError("8 nonnegative count bins per profile")
    def summarize(v):
        return dict(total=sum(v),fall_64_74=v[4],fall_74_84=v[6],
                    rising=v[1]+v[3],nonmonotonic=v[2]+v[5],constant=v[0]+v[7])
    x,y=summarize(a),summarize(b)
    early_late=[x["fall_64_74"],x["fall_74_84"],y["fall_64_74"],y["fall_74_84"]]
    sufficient=(x["total"]==y["total"]==16 and min(sum(early_late[:2]),sum(early_late[2:]))>=8 and
                x["nonmonotonic"]==y["nonmonotonic"]==0)
    p=fisher_two_sided(*early_late) if sufficient else None
    direction=None
    if sufficient:
        dx=early_late[0]/sum(early_late[:2])-early_late[2]/sum(early_late[2:])
        direction="G37 earlier falling edge" if dx>0 else "G35 earlier falling edge" if dx<0 else "no direction"
    return dict(sensorlock_verified=False,gpio_transition_only=True,g37=x,g35=y,
        enough_observed_falls=sufficient,p_value_exploratory_iid=p,direction=direction,
        needs_independent_optical_measurement=True,
        caution="Samples within one ABBA trial are serially correlated; Fisher p value is exploratory only. Constants are not exposure edges.")
if __name__=="__main__":
    a=json.loads(sys.argv[1]);b=json.loads(sys.argv[2]);print(json.dumps(analyze(a,b),indent=2))