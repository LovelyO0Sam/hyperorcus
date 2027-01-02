
void FUN_0e075e30(int param_1,undefined4 param_2,undefined4 param_3)

{
  byte bVar1;
  int iVar2;
  undefined4 extraout_r2;
  undefined4 unaff_lr;
  
  iVar2 = DAT_0e075e68;
  bVar1 = *(byte *)(param_1 + 10);
  if (*(int *)(param_1 + 0x14) != 0) {
    if (-1 < (int)((uint)*(byte *)(param_1 + 9) << 0x1f)) {
      (**(code **)(**(int **)((uint)bVar1 * 0x24 + DAT_0e075e68 + 0x1c) + 8))();
      param_3 = extraout_r2;
    }
    *(undefined4 *)(param_1 + 0x14) = 0;
  }
  FUN_0e085744(iVar2 + (uint)bVar1 * 0x24,0,param_1,0,0,param_1,param_3,unaff_lr);
  return;
}

