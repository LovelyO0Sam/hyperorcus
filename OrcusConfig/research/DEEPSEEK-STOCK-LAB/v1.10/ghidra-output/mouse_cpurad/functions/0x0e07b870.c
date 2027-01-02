
undefined4 FUN_0e07b870(void)

{
  undefined4 *puVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  uint uVar5;
  uint uVar6;
  
  puVar1 = DAT_0e07b928;
  if (*(char *)(DAT_0e07b928 + 0x18) == '\0') {
    *(undefined1 *)(DAT_0e07b928 + 0x18) = 1;
    FUN_0e07b664(0xff);
    iVar3 = DAT_0e07b930;
    iVar2 = DAT_0e07b92c;
    *(undefined4 *)(DAT_0e07b92c + 0x100) = 0;
    *(undefined4 *)(iVar2 + 0x104) = 0;
    *(undefined4 *)(iVar2 + 0x110) = 0;
    *(undefined4 *)(iVar2 + 0x114) = 0;
    iVar2 = DAT_0e07b934;
    uVar6 = 0x1c;
    do {
      if ((1 << (uVar6 >> 2 & 0xff) & 0x33U) != 0) {
        *(undefined4 *)(uVar6 + iVar3) = 0;
      }
      uVar5 = 1 << (uVar6 - 4 >> 2 & 0xff);
      if ((uVar5 & 0x33) != 0) {
        *(undefined4 *)(uVar6 + iVar2) = 0;
        uVar5 = *(uint *)(uVar6 + iVar2);
      }
      uVar6 = uVar6 + 8;
    } while (uVar6 != 0x5c);
    FUN_0e07580c(0x182,iVar3,uVar5);
    iVar3 = DAT_0e07b938;
    *puVar1 = 0;
    uVar4 = DAT_0e07b93c;
    iVar2 = DAT_0e07b92c;
    *(undefined4 *)(DAT_0e07b92c + 0x644) = *(undefined4 *)(iVar3 + 0x394);
    *(undefined4 *)(iVar2 + 0x640) = *(undefined4 *)(iVar3 + 0x388);
    *(undefined4 *)(iVar2 + 0x440) = *(undefined4 *)(iVar3 + 0x398);
    *(undefined4 *)(iVar2 + 0x444) = *(undefined4 *)(iVar3 + 0x39c);
    *(undefined4 *)(iVar2 + 0x448) = *(undefined4 *)(iVar3 + 0x3a0);
    *(undefined4 *)(iVar2 + 0x44c) = *(undefined4 *)(iVar3 + 0x3a4);
    *(undefined4 *)(iVar2 + 0x450) = *(undefined4 *)(iVar3 + 0x3a8);
  }
  else {
    uVar4 = DAT_0e07b940;
  }
  return uVar4;
}

