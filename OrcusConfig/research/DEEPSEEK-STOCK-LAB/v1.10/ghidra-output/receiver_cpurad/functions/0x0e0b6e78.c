
int FUN_0e0b6e78(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  
  iVar1 = FUN_0e0bfeda(*(undefined4 *)(param_1 + 0x18),DAT_0e0b6ea4,param_1,param_4,param_4);
  if (iVar1 == 0) {
    *(undefined1 *)(param_1 + 0x3c) = 0;
    iVar1 = FUN_0e0beed2(param_1);
    if (iVar1 != 0) {
      FUN_0e0bff38(*(undefined4 *)(param_1 + 0x18));
    }
  }
  return iVar1;
}

