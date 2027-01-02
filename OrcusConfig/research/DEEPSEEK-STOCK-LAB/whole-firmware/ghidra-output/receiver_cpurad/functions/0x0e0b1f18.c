
undefined4 FUN_0e0b1f18(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 *extraout_r3;
  
  iVar1 = FUN_0e0b17a8(DAT_0e0b1f38,param_2,param_3,param_1,param_4);
  if (iVar1 == 0) {
    uVar2 = 3;
  }
  else if (extraout_r3 == (undefined1 *)0x0) {
    uVar2 = 5;
  }
  else {
    uVar2 = 1;
    *extraout_r3 = *(undefined1 *)(DAT_0e0b1f3c + 0xf);
  }
  return uVar2;
}

