
undefined4 FUN_0e07a0c0(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 extraout_r2;
  undefined4 extraout_r3;
  undefined1 *puVar2;
  undefined1 *puVar3;
  
  puVar2 = *(undefined1 **)(param_1 + 0x10);
  puVar3 = *(undefined1 **)(param_1 + 4);
  uVar1 = 0;
  if (*DAT_0e07a0ec != '\0') {
    FUN_0e07a040();
    uVar1 = extraout_r3;
    param_3 = extraout_r2;
  }
  if (puVar2[1] == '\0') {
    *puVar2 = (char)param_2;
    uVar1 = 0;
  }
  else {
    uVar1 = FUN_0e079fe4(*puVar3,param_2,param_3,uVar1,param_4);
  }
  FUN_0e07a028();
  return uVar1;
}

