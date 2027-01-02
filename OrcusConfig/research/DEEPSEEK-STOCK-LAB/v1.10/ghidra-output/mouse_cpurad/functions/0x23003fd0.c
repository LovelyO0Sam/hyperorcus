
undefined4 FUN_23003fd0(int param_1,undefined1 *param_2,undefined4 param_3,undefined4 param_4)

{
  char *pcVar1;
  int iVar2;
  undefined4 uVar3;
  char *pcVar4;
  
  pcVar1 = DAT_23004040;
  if (*DAT_2300403c == '\0') {
    return 3;
  }
  pcVar4 = DAT_2300403c;
  if (param_1 == 5) {
LAB_23004026:
    iVar2 = FUN_23003f60(param_1,param_2 + 2,*param_2,pcVar4,param_4);
  }
  else {
    pcVar4 = (char *)(uint)(byte)DAT_2300403c[1];
    if (pcVar4 == (char *)0x0) {
      return 7;
    }
    if (param_1 == 7) {
      if (param_2[2] == *DAT_23004040) {
        return 1;
      }
      iVar2 = FUN_23004c54(0,param_2 + 2,1);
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
      if (param_1 != 9) goto LAB_23004026;
      uVar3 = 2;
      param_2 = param_2 + 4;
    }
    iVar2 = FUN_23004c54(uVar3,param_2);
  }
  if (iVar2 == 0) {
    return 6;
  }
  return 1;
}

