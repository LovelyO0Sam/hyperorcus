
undefined4 FUN_0e0b1f40(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined1 *extraout_r3;
  
  iVar2 = FUN_0e0b17a8(DAT_0e0b1f70,param_2,param_3,param_1,param_4);
  iVar1 = DAT_0e0b1f74;
  if (iVar2 == 0) {
    uVar3 = 3;
  }
  else if (extraout_r3 == (undefined1 *)0x0) {
    uVar3 = 5;
  }
  else {
    uVar3 = 1;
    extraout_r3[3] = *(undefined1 *)(DAT_0e0b1f74 + 0x13);
    extraout_r3[2] = (char)*(undefined2 *)(iVar1 + 0x12);
    extraout_r3[1] = (char)((uint)*(undefined4 *)(iVar1 + 0x10) >> 8);
    *extraout_r3 = (char)*(undefined4 *)(iVar1 + 0x10);
  }
  return uVar3;
}

