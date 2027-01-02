
uint FUN_0e085c66(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  uint extraout_r2;
  uint uVar2;
  
  iVar1 = FUN_0e07e64c(param_1,param_2,param_1,param_4,param_4);
  if (iVar1 != 0) {
    uVar2 = *(uint *)(iVar1 + 0x10) - extraout_r2;
    iVar1 = (*(int *)(iVar1 + 0x14) - ((int)extraout_r2 >> 0x1f)) -
            (uint)(*(uint *)(iVar1 + 0x10) < extraout_r2);
    if (iVar1 < (int)(uint)(uVar2 < 0x80000000)) {
      if (iVar1 < 0) {
        return 0;
      }
      return uVar2;
    }
  }
  return 0x7fffffff;
}

