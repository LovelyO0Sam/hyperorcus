
int FUN_0e07752c(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  
  iVar1 = FUN_0e082d88(*(undefined4 *)(param_1 + 0x18),DAT_0e077558,param_1,param_4,param_4);
  if (iVar1 == 0) {
    *(undefined1 *)(param_1 + 0x3c) = 0;
    iVar1 = FUN_0e081d80(param_1);
    if (iVar1 != 0) {
      FUN_0e082de6(*(undefined4 *)(param_1 + 0x18));
    }
  }
  return iVar1;
}

