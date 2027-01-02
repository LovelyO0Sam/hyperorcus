
undefined4 FUN_0e03eb60(void)

{
  char *pcVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  uint uVar5;
  int iVar6;
  bool bVar7;
  
  iVar2 = DAT_0e03ebbc;
  pcVar1 = DAT_0e03ebb8;
  if (*DAT_0e03ebb8 == '\0') {
    iVar6 = 5;
    uVar4 = 0x10;
    uVar5 = 0;
    do {
      iVar6 = iVar6 + -1;
      uVar5 = uVar5 + (uVar4 & 1) & 0xff;
      uVar4 = uVar4 >> 1;
    } while (iVar6 != 0);
    if (uVar5 == 1) {
      DAT_0e03ebb8[0x14] = '\x04';
      pcVar1[0x28] = '\0';
      iVar6 = 0;
      do {
        while (bVar7 = iVar6 == 0x10, iVar6 = iVar6 + 4, bVar7) {
          *(undefined4 *)(iVar2 + 0x10) = 0;
        }
      } while (iVar6 != 0x40);
      FUN_0e03cebc(0x6d);
      uVar3 = DAT_0e03ebc0;
      *pcVar1 = '\x01';
    }
    else {
      uVar3 = DAT_0e03ebc8;
    }
  }
  else {
    uVar3 = DAT_0e03ebc4;
  }
  return uVar3;
}

