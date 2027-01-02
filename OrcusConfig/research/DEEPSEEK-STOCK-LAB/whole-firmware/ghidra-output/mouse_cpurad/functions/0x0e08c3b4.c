
undefined4 FUN_0e08c3b4(int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  if (*DAT_0e08c3e4 == '\0') {
    uVar1 = 3;
  }
  else if (DAT_0e08c3e4[1] == '\0') {
    uVar1 = 7;
  }
  else if (param_1 == (int *)0x0) {
    uVar1 = 5;
  }
  else {
    iVar2 = *param_1;
    if ((iVar2 == 0) ||
       (iVar2 = FUN_0e08d73c(0,iVar2 + 1,iVar2,DAT_0e08c3e4[1],param_4), iVar2 == 0)) {
      uVar1 = 6;
    }
    else {
      uVar1 = 1;
    }
  }
  return uVar1;
}

