
void FUN_0e08489e(int param_1,uint param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 extraout_r2;
  uint uVar1;
  uint *puVar2;
  undefined8 uVar3;
  
  puVar2 = *(uint **)(*(int *)(param_1 + 4) + 4);
  uVar1 = *puVar2;
  uVar3 = FUN_0e075154();
  if ((int)uVar3 < 0) {
    return;
  }
  puVar2[1] = param_2 & ~uVar1;
  puVar2[2] = uVar1 & param_2;
  FUN_0e075044(param_1,(int)((ulonglong)uVar3 >> 0x20),extraout_r2,param_4);
  return;
}

