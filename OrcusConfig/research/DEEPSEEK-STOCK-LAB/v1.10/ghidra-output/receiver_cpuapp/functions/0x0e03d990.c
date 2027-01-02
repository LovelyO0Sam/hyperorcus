
undefined4 FUN_0e03d990(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  
  if (*(int *)(*(int *)(param_1 + 4) + 0x10) != 0) {
    iVar2 = *(int *)(param_1 + 4) + 0x10;
    iVar1 = FUN_0e03e870(iVar2);
    if (iVar1 == 0) {
      iVar1 = FUN_0e03e828(iVar2,0);
      if (iVar1 != DAT_0e03d9d0) {
        return 0xfffffffb;
      }
      FUN_0e03e7e8(iVar2,DAT_0e03d9d4,0,DAT_0e03d9d0,param_4);
      FUN_0e03ced8(0x69,1,0);
    }
  }
  return 0;
}

