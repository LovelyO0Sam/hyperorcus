
undefined4 FUN_23002974(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  int extraout_r2;
  int *extraout_r3;
  
  iVar1 = func_0x2300000c(DAT_230029a8,param_2,DAT_230029a8,param_1,param_4);
  if (iVar1 == 0) {
    uVar2 = 3;
  }
  else if (extraout_r3 == (int *)0x0) {
    uVar2 = 5;
  }
  else if (*(char *)(extraout_r2 + 4) == '\0') {
    uVar2 = 7;
  }
  else {
    iVar1 = thunk_FUN_0e0b4970(0,*extraout_r3 + 1);
    if (iVar1 == 0) {
      uVar2 = 6;
    }
    else {
      uVar2 = 1;
    }
  }
  return uVar2;
}

