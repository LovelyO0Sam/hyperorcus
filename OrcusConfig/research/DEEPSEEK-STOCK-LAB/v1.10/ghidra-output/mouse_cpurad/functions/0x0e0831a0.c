
void FUN_0e0831a0(int param_1,undefined4 *param_2)

{
  int iVar1;
  int iVar2;
  undefined4 *puVar3;
  undefined4 *local_c;
  
  iVar2 = param_1;
  local_c = param_2;
  iVar1 = FUN_0e077930();
  if (iVar1 == 0) {
    puVar3 = *(undefined4 **)(*(int *)(param_1 + 4) + 0x14);
    if ((puVar3 != (undefined4 *)0x0) &&
       (iVar2 = FUN_0e0849be(puVar3,0,&local_c,*(int *)(param_1 + 4),iVar2), -1 < iVar2)) {
      FUN_0e079e00(*local_c,*(undefined1 *)(local_c + 1),*puVar3);
    }
  }
  return;
}

