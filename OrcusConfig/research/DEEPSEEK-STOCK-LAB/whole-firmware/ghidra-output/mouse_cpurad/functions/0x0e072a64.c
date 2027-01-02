
undefined4 FUN_0e072a64(int param_1)

{
  undefined4 uVar1;
  
  if (param_1 == 4) {
    uVar1 = 0;
    if (*(code **)(DAT_0e072a78 + 0x4f) != (code *)0x0) {
      uVar1 = (**(code **)(DAT_0e072a78 + 0x4f))();
      return uVar1;
    }
  }
  else {
    uVar1 = 2;
  }
  return uVar1;
}

