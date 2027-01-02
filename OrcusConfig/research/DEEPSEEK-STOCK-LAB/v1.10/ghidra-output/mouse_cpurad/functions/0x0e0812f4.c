
uint FUN_0e0812f4(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  uint uVar1;
  
  uVar1 = 0;
  if (*(int *)(param_1 + 0x24) != 0) {
    uVar1 = FUN_0e0812c4(*(int *)(param_1 + 0x24),5,param_3,param_4,param_4);
  }
  return uVar1 & 1;
}

