
undefined4 FUN_0e06f244(uint param_1,int param_2)

{
  undefined4 uVar1;
  
  if ((param_1 == 0) || (param_2 == 0)) {
LAB_0e06f270:
    uVar1 = 0;
  }
  else {
    if (param_1 <= DAT_0e06f274) {
      if (DAT_0e06f278 < param_1 - 0x1a9000) goto LAB_0e06f270;
      (*(code *)**(undefined4 **)(DAT_0e06f27c + 8))(DAT_0e06f27c,param_1,param_2,5);
    }
    uVar1 = 1;
  }
  return uVar1;
}

