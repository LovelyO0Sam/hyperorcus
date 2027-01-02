
undefined4 FUN_0e0b8c40(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  
  if (*(int *)(*(int *)(param_1 + 4) + 0x10) != 0) {
    iVar2 = *(int *)(param_1 + 4) + 0x10;
    iVar1 = FUN_0e0b9cd8(iVar2);
    if (iVar1 == 0) {
      iVar1 = FUN_0e0b9c34(iVar2,0);
      if (iVar1 != DAT_0e0b8c80) {
        return 0xfffffffb;
      }
      FUN_0e0b9bdc(iVar2,DAT_0e0b8c84,0,DAT_0e0b8c80,param_4);
      FUN_0e0b5750(0x69,1,0);
    }
  }
  return 0;
}

