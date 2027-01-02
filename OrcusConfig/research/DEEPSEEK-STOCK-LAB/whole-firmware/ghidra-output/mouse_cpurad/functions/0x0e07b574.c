
undefined4 FUN_0e07b574(uint param_1,char *param_2)

{
  undefined4 uVar1;
  uint uVar2;
  char cVar3;
  int iVar4;
  
  uVar1 = DAT_0e07b5a4;
  iVar4 = 8;
  uVar2 = 1;
  cVar3 = '\0';
  do {
    if ((param_1 & uVar2) != 0) {
      if ((*(byte *)(DAT_0e07b5a0 + 0x62) & uVar2) == 0) {
        return DAT_0e07b5a8;
      }
      cVar3 = cVar3 + '\x01';
    }
    iVar4 = iVar4 + -1;
    uVar2 = uVar2 << 1;
  } while (iVar4 != 0);
  *param_2 = cVar3;
  return uVar1;
}

