
undefined4 FUN_0e08c8e8(int param_1,undefined1 *param_2,undefined4 param_3,undefined4 param_4)

{
  char *pcVar1;
  int iVar2;
  undefined4 uVar3;
  char *pcVar4;
  
  pcVar1 = DAT_0e08c958;
  if (*DAT_0e08c954 == '\0') {
    return 3;
  }
  pcVar4 = DAT_0e08c954;
  if (param_1 == 5) {
LAB_0e08c93e:
    iVar2 = FUN_0e08c878(param_1,param_2 + 2,*param_2,pcVar4,param_4);
  }
  else {
    pcVar4 = (char *)(uint)(byte)DAT_0e08c954[1];
    if (pcVar4 == (char *)0x0) {
      return 7;
    }
    if (param_1 == 7) {
      if (param_2[2] == *DAT_0e08c958) {
        return 1;
      }
      iVar2 = FUN_0e08d56c(0,param_2 + 2,1);
      if (iVar2 == 0) {
        return 6;
      }
      *pcVar1 = param_2[2];
      return 1;
    }
    if (param_1 == 8) {
      uVar3 = 1;
      param_2 = param_2 + 3;
    }
    else {
      if (param_1 != 9) goto LAB_0e08c93e;
      uVar3 = 2;
      param_2 = param_2 + 4;
    }
    iVar2 = FUN_0e08d56c(uVar3,param_2);
  }
  if (iVar2 == 0) {
    return 6;
  }
  return 1;
}

