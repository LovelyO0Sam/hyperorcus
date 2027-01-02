
undefined4 FUN_23002936(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 *puVar3;
  int extraout_r2;
  uint extraout_r3;
  undefined8 uVar4;
  
  uVar4 = func_0x2300000c(DAT_23002970,param_2,DAT_23002970,param_1,param_4);
  puVar3 = (undefined1 *)((ulonglong)uVar4 >> 0x20);
  if ((int)uVar4 == 0) {
    uVar2 = 3;
  }
  else if (*(char *)(extraout_r2 + 4) == '\0') {
    uVar2 = 7;
  }
  else if ((extraout_r3 < 4) || (puVar3 == (undefined1 *)0x0)) {
    uVar2 = 5;
  }
  else {
    iVar1 = FUN_230028c0(extraout_r3,puVar3 + 1,*puVar3);
    if (iVar1 == 0) {
      uVar2 = 6;
    }
    else {
      uVar2 = 1;
    }
  }
  return uVar2;
}

