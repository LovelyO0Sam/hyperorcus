
void FUN_0e06a688(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined1 uVar1;
  int *piVar2;
  undefined4 *puVar3;
  undefined4 uVar4;
  int iVar5;
  undefined1 local_14 [3];
  undefined1 uStack_11;
  undefined4 uStack_10;
  
  puVar3 = DAT_0e06a6cc;
  piVar2 = DAT_0e06a6c4;
  iVar5 = *DAT_0e06a6c4;
  uVar1 = *(undefined1 *)(iVar5 + 5);
  uVar4 = *DAT_0e06a6cc;
  *DAT_0e06a6c8 = uVar1;
  uStack_11 = (undefined1)((uint)param_2 >> 0x18);
  local_14 = (undefined1  [3])CONCAT12(0,CONCAT11(1,uVar1));
  uStack_10 = param_3;
  FUN_0e07aca8(uVar4,*(undefined2 *)(iVar5 + 3),DAT_0e06a6d0,local_14,param_1);
  FUN_0e085030(*puVar3,*(undefined2 *)(*piVar2 + 3));
  return;
}

