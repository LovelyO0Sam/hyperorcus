
undefined4 FUN_0e0bf61c(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  FUN_0e0bb4ec(param_1 + 4,param_2,0xffffffff,0xffffffff,param_4);
  if (*(int *)(param_1 + 0x1c) == 0) {
    *(undefined4 *)(param_1 + 0x1c) = param_2;
    uVar1 = 0;
  }
  else {
    uVar1 = 0xffffff88;
  }
  FUN_0e0bb5dc(param_1 + 4);
  return uVar1;
}

