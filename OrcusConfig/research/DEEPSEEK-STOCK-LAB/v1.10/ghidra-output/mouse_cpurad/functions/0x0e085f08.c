
undefined4 FUN_0e085f08(int param_1,uint param_2)

{
  undefined4 uVar1;
  
  if ((1 < param_1 - 3U) && (1 < param_1 - 6U)) {
    if (param_2 < 0xfa1) {
      uVar1 = 1;
    }
    else {
      uVar1 = 2;
    }
    return uVar1;
  }
  if (param_2 < 0xfa1) {
    return 1;
  }
  if (param_2 < 0x2711) {
    uVar1 = 2;
  }
  else {
    uVar1 = 3;
  }
  return uVar1;
}

