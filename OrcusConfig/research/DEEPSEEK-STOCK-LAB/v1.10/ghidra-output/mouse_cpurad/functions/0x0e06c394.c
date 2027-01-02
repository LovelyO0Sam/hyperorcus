
undefined4 FUN_0e06c394(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = (**(code **)(*(int *)(DAT_0e06c3c0 + 8) + 4))
                    (DAT_0e06c3c0,param_1 + -0xe000000,param_2,param_3);
  if (iVar1 == 0) {
    uVar2 = FUN_0e080396(param_1,param_2,param_3,param_4);
    return uVar2;
  }
  return 0;
}

