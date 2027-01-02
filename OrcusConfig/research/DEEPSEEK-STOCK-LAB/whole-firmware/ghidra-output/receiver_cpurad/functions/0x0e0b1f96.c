
undefined4 FUN_0e0b1f96(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  int extraout_r2;
  undefined1 *extraout_r3;
  
  iVar1 = FUN_0e0b17a8(param_3,param_2,param_3,param_1,param_4);
  if (iVar1 == 0) {
    uVar2 = 3;
  }
  else if (*(char *)(extraout_r2 + 4) == '\0') {
    uVar2 = 7;
  }
  else {
    uVar2 = 1;
    *extraout_r3 = *DAT_0e0b1fbc;
  }
  return uVar2;
}

