
undefined4 FUN_0e08c9d8(int param_1,undefined1 *param_2,undefined4 param_3,undefined4 param_4)

{
  char *pcVar1;
  int iVar2;
  undefined4 uVar3;
  char *pcVar4;
  
  pcVar1 = DAT_0e08ca48;
  if (*DAT_0e08ca44 == '\0') {
    return 3;
  }
  pcVar4 = DAT_0e08ca44;
  if (param_1 == 5) {
LAB_0e08ca2e:
    iVar2 = FUN_0e08c968(param_1,param_2 + 2,*param_2,pcVar4,param_4);
  }
  else {
    pcVar4 = (char *)(uint)(byte)DAT_0e08ca44[1];
    if (pcVar4 == (char *)0x0) {
      return 7;
    }
    if (param_1 == 7) {
      if (param_2[2] == *DAT_0e08ca48) {
        return 1;
      }
      iVar2 = FUN_0e08d65c(0,param_2 + 2,1);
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
      if (param_1 != 9) goto LAB_0e08ca2e;
      uVar3 = 2;
      param_2 = param_2 + 4;
    }
    iVar2 = FUN_0e08d65c(uVar3,param_2);
  }
  if (iVar2 == 0) {
    return 6;
  }
  return 1;
}

