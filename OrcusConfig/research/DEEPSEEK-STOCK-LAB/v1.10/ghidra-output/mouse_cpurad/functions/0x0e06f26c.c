
undefined4 FUN_0e06f26c(uint param_1,int param_2)

{
  undefined4 uVar1;
  
  if ((param_1 == 0) || (param_2 == 0)) {
LAB_0e06f298:
    uVar1 = 0;
  }
  else {
    if (param_1 <= DAT_0e06f29c) {
      if (DAT_0e06f2a0 < param_1 - 0x1a9000) goto LAB_0e06f298;
      (*(code *)**(undefined4 **)(DAT_0e06f2a4 + 8))(DAT_0e06f2a4,param_1,param_2,5);
    }
    uVar1 = 1;
  }
  return uVar1;
}

