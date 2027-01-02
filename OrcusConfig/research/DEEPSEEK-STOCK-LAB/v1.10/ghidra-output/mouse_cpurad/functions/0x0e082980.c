
undefined4 FUN_0e082980(int param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 extraout_r2;
  undefined4 extraout_r3;
  int iVar2;
  undefined8 uVar3;
  undefined1 local_14;
  undefined3 uStack_13;
  undefined4 local_10;
  int iStack_c;
  
  iVar2 = *(int *)(param_1 + 0x10);
  _local_14 = CONCAT31((int3)((uint)param_2 >> 8),6);
  local_10 = param_2;
  iStack_c = param_1;
  uVar3 = FUN_0e082874(iVar2);
  if ((int)uVar3 == 0) {
    uVar1 = 0xffffffff;
  }
  else {
    *(undefined4 *)((int)((ulonglong)uVar3 >> 0x20) + 0x1e) = extraout_r2;
    uVar1 = (**(code **)(iVar2 + 0x98))(extraout_r3,&local_14);
  }
  return uVar1;
}

