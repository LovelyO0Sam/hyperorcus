
int FUN_0e07a08c(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  char cVar1;
  undefined1 *puVar2;
  char *pcVar3;
  int iVar4;
  int iVar5;
  int *piVar6;
  
  cVar1 = FUN_0e07ce50(0xffffffff,0xffffffff,param_3,param_4,param_4);
  if ((cVar1 == '\0') && (iVar4 = FUN_0e07cae0(DAT_0e07a0ec), iVar4 == 0)) {
    if (*DAT_0e07a0f0 != '\0') {
      FUN_0e07a078();
    }
    iVar5 = 0;
    piVar6 = DAT_0e07a0f4;
    do {
      pcVar3 = *(char **)(*piVar6 + 0x10);
      puVar2 = *(undefined1 **)(*piVar6 + 4);
      pcVar3[1] = '\x01';
      if ((*pcVar3 == '\0') && (iVar4 = FUN_0e07a01c(*puVar2), iVar4 != 0)) goto LAB_0e07a0d6;
      iVar5 = iVar5 + 1;
      piVar6 = piVar6 + 1;
    } while (iVar5 != 5);
    iVar4 = 0;
LAB_0e07a0d6:
    FUN_0e07a060();
  }
  else {
    iVar4 = -5;
  }
  return iVar4;
}

