
void FUN_0e082770(int param_1)

{
  int iVar1;
  undefined4 extraout_r2;
  undefined4 extraout_r2_00;
  undefined4 uVar2;
  undefined4 unaff_lr;
  
  iVar1 = FUN_0e075e44(*(undefined1 *)(param_1 + 10));
  uVar2 = extraout_r2;
  if (*(int *)(param_1 + 0x14) != 0) {
    if (-1 < (int)((uint)*(byte *)(param_1 + 9) << 0x1f)) {
      (**(code **)(**(int **)(iVar1 + 0x1c) + 8))(param_1);
      uVar2 = extraout_r2_00;
    }
    *(undefined4 *)(param_1 + 0x14) = 0;
  }
  FUN_0e0856d8(iVar1,0,param_1,0,0,param_1,uVar2,unaff_lr);
  return;
}

