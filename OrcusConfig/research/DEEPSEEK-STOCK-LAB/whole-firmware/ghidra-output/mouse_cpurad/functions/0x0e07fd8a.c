
uint FUN_0e07fd8a(int param_1,uint param_2)

{
  uint uVar1;
  
  if (param_1 < 1) {
    uVar1 = 0;
    if (param_1 != 0) {
      uVar1 = param_2 >> 0x1f;
    }
  }
  else if ((int)param_2 < 1) {
    uVar1 = 0;
  }
  else {
    uVar1 = 1;
  }
  return uVar1;
}

