"""Verify this handoff's existing ordinary files and declared references only.
No import/execution of reference components, prior fixtures, device or firmware access.
"""
from pathlib import Path
import ast,hashlib,json
HERE=Path(__file__).resolve().parent;R=HERE.parent.resolve()
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text('utf-8-sig'))
def rel(p):
 q=(R/p).resolve()
 assert R in q.parents and q.is_file(),p
 return q
def main():
 m=read(HERE/'manifest.json')
 assert m['schema']=='ORCUS-ordinary-software-sync-handoff-v1'
 assert m['existing_regressions_read_not_rerun'] and len(m['components'])==7
 assert m['current_status']['software_reference_code_exists']
 assert not any(v for k,v in m['current_status'].items()if k!='software_reference_code_exists')
 for path,f in m['component_file_pins'].items():
  q=rel(path);assert sha(q)==f['sha256'] and q.stat().st_size==f['bytes'],path
 for path,p in m['source_module_declared_pins'].items():assert sha(rel(path))==p['sha256'],path
 n=0;apis=0;deprefs=0
 found=set()
 for c in m['components']:
  d=c['path'];assert Path(d).name==d
  e=read(rel(d+'/'+c['evidence']))
  for k,v in c['evidence_assertions'].items():assert e[k]==v,(d,k)
  assert all(d+'/'+f in m['component_file_pins']for f in c['files'])
  if d in m['component_prior_manifests']:
   p=rel(d+'/SHA256SUMS.txt');nrows=0
   assert sha(p)==m['component_prior_manifests'][d]['manifest_sha256']
   for line in p.read_text('utf-8-sig').splitlines():
    h,f=line.split('  ',1);assert Path(f).name==f and f in c['files']
    assert m['component_file_pins'][d+'/'+f]['sha256']==h
    nrows+=1
   assert nrows==m['component_prior_manifests'][d]['verified_rows'];n+=nrows
  if c['api']:
   # AST of exactly four already reviewed pure reference modules; no execution.
   tree=ast.parse(rel(d+'/'+c['source']).read_text('utf-8-sig'))
   classes={x.name:{m.name for m in x.body if isinstance(m,ast.FunctionDef)} for x in tree.body if isinstance(x,ast.ClassDef)}
   for cls,methods in c['api'].items():
    assert cls in classes and set(methods)<=classes[cls],(d,cls)
    apis+=1+len(methods)
   pins=next(ast.literal_eval(x.value)for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PINS'for t in x.targets))
   for p,h in pins.items():
    x=m['source_module_declared_pins'][p]
    assert x['sha256']==h and d+'/'+c['source'] in x['referenced_by']
    found.add(p);deprefs+=1
 assert len(found)==m['distinct_direct_declared_dependencies']==18
 assert len(m['component_file_pins'])==m['component_files_count']==43 and n==32 and deprefs==23
 assert all(not g['actual_ORCUS_proven']for g in m['evidence_required'])
 print(json.dumps(dict(verified_components=7,verified_declared_component_files=43,verified_prior_manifests=6,
  prior_manifest_rows=n,verified_distinct_declared_dependencies=len(found),dependency_reference_rows=deprefs,
  verified_reference_class_and_method_declarations=apis,actual_ORCUS_gates_unproven=len(m['evidence_required']),
  previous_test_metadata_checked=True,prior_scripts_executed=False,device_access=False,firmware_output=False,
  reference_scope='Existing ordinary design and evidence handoff only'),sort_keys=True))
if __name__=='__main__':main()
