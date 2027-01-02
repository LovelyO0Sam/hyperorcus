def make(margin,phase=3,mode="ok",n=24000):
 ev=[]
 def add(t,e,**kv):ev.append(dict(time_us=t,event=e,**kv))
 # Shift the first SOF to allow a pre-SOF ready for the first token.
 for k in range(n):
    s=1000+k*125;tid=str(k);rid="r"+tid
    add(s,"sof")
    token=s+phase+(3 if mode=="jitter" and k%2 else 0)
    if mode!="missing" or k!=100:add(token,"host_in",endpoint="motion",token_id=tid)
    if mode=="duplicate" and k==100:add(token+4,"host_in",endpoint="motion",token_id="duplicate")
    rt=token-margin
    if mode=="deadline" and k==100:rt=token+1
    if mode=="identity" and k==100:target="bogus"
    else:target=tid
    add(rt,"ready",endpoint="motion",report_id=rid,expected_token_id=target)
    if not(mode=="no_ack" and k==100):
       if mode=="skip" and k==100:add(token+125.5,"data_ack",endpoint="motion",report_id=rid,token_id=str(k+1))
       else:add(token+1.5,"data_ack",endpoint="motion",report_id=rid,token_id=tid)
    if mode=="gap" and k==100:add(s+2,"gap")
 add(1000+n*125,"sof")
 return sorted(ev,key=lambda r:r["time_us"])
