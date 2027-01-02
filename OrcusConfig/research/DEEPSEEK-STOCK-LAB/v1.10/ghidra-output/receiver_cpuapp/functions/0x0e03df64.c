
int FUN_0e03df64(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  char cVar1;
  undefined1 *puVar2;
  char *pcVar3;
  int iVar4;
  int iVar5;
  int *piVar6;
  
  cVar1 = FUN_0e03f408(0xffffffff,0xffffffff,param_3,param_4,param_4);
  if ((cVar1 == '\0') && (iVar4 = FUN_0e03eee8(DAT_0e03dfc4), iVar4 == 0)) {
    if (*DAT_0e03dfc8 != '\0') {
      FUN_0e03df50();
    }
    iVar5 = 0;
    piVar6 = DAT_0e03dfcc;
    do {
      pcVar3 = *(char **)(*piVar6 + 0x10);
      puVar2 = *(undefined1 **)(*piVar6 + 4);
      pcVar3[1] = '\x01';
      if ((*pcVar3 == '\0') && (iVar4 = FUN_0e03df00(*puVar2), iVar4 != 0)) goto LAB_0e03dfae;
      iVar5 = iVar5 + 1;
      piVar6 = piVar6 + 1;
    } while (iVar5 != 5);
    iVar4 = 0;
LAB_0e03dfae:
    FUN_0e03df38();
  }
  else {
    iVar4 = -5;
  }
  return iVar4;
}

