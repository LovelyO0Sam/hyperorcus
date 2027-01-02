import updater as u
from unittest.mock import patch
from pathlib import Path
import tempfile,shutil
with tempfile.TemporaryDirectory() as td:
 u.ROOT=Path(td).resolve()
 directory=u.ROOT/'Recovery/OEM-1.10'
 directory.mkdir(parents=True)
 for _,name,_ in u.OEM.values():shutil.copy2(Path('D:/Orcus/1.10')/name,directory)
 for path,src in zip(u.IMAGES,['W215.hex','rx/R42.hex','../DEEPSEEK-STOCK-LAB/v1.10/inputs/receiver_cpuapp.hex']):
  p=u.ROOT/path;p.parent.mkdir(exist_ok=True);shutil.copy2(src,p)
 u.verify()
 with patch.object(u.subprocess,'Popen') as run,patch.object(u.w167_diag,'find_mouse') as find:
  for role in u.OEM:
   for matches in ([],[1,2]):
    find.return_value=matches
    try:u.launch(role,lambda x:True)
    except ValueError:pass
    else:raise AssertionError()
   find.return_value=[1]
   assert not u.launch(role,lambda x:False)
   run.assert_not_called()
   assert u.launch(role,lambda x:True)
   path=u.original(role)
   run.assert_called_once_with([str(path)],cwd=path.parent,shell=False)
   run.reset_mock()
   def alter(_):
    path.write_bytes(b'bad')
    return True
   try:u.launch(role,alter)
   except ValueError:pass
   else:raise AssertionError()
   run.assert_not_called()
print('PASS both roles, absent/duplicate devices, cancel, mock launch, modified file rejected. No OEM tool ran.')
