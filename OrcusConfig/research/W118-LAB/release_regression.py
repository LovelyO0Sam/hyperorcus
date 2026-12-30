"""Exactly versioned W118 release image: rerun affected and prior lifecycle paths."""
import audit as a
import lifecycle as l
import importlib.util,json
def main():
 _,old=a.pinned('W113');off=a.candidate(old);new=a.Image(a.LAB/'W118-RELEASE.hex')
 assert a.sha(a.LAB/'W118-RELEASE.hex')=='aed6ff05a38aa90441ea62708ed9e7b726d0ec97e3c713b7c01f79cbe04195e7'
 assert a.sha(a.LAB/'W118-FROM-W113-OFFLINE.hex')=='ec2985bee20419ef44c8866ccdfc45f55ec5b85cace863eec46b5ee93315a994'
 assert off.mem==a.Image(a.LAB/'W118-FROM-W113-OFFLINE.hex').mem
 assert new.mem.keys()==off.mem.keys() and new.entry==off.entry and {p for p in off.mem if off.mem[p]!=new.mem[p]}=={0xe08616e}
 assert off.get(0xe08616c,4).hex()=='40f21310' and new.get(0xe08616c,4).hex()=='40f21810'
 static=a.static(old,off)
 comp=a.compare(old,new)
 om,oc=a.matrix(old,a.P);nm,nc=a.matrix(new,a.P)
 assert om==nm and len(om)==2304 and len(oc)==len(nc)==8
 assert all(o[:-1]==n[:-1]for o,n in zip(oc,nc))
 ol,nl=a.mouse_life(old,a.P),a.mouse_life(new,a.P);assert ol==nl
 x,y=l.button_life(old),l.button_life(new);assert x==y
 c,d=l.aux_life(old),l.aux_life(new);assert c==d
 e,f=l.nested(old,False),l.nested(new,True);assert e==f
 spec=importlib.util.spec_from_file_location('prior_native_cancel',a.LAB.parent/'W113-LAB'/'verify113.py')
 q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
 oo,nn=q.ordinary(old),q.ordinary(new);assert oo==nn and len(oo)==512
 s,t=q.purge_status(old),q.purge_status(new);assert s==t==0xffffffdd
 u,v=q.failures(old,True,s),q.failures(new,True,t);assert u==v
 result=dict(release_sha256=a.sha(a.LAB/'W118-RELEASE.hex'),base_sha256='78f588d4780a3f8f0378079b4fffb200c4db71834b3ef9c4b36761fb12b97137',schema='0x0118',schema_byte_only_vs_offline=True,changed_bytes_vs_original_W113=21,patch=static,comparison=comp,type3_cases=len(om),control_routes=len(oc),normal_USB_life=len(ol),button_USB_life=len(x),aux_life=len(c),nested=len(e),motion_queue_cases=len(oo),cancellation=v,device_access=False,physical_latency_measured=False)
 (a.LAB/'release-regression.json').write_text(json.dumps(result,indent=2)+'\n','utf-8')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
