
undefined4 FUN_0e03dd04(void)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  uint uVar4;
  
  uVar2 = DAT_0e03dd4c;
  iVar1 = DAT_0e03dd48;
  uVar4 = 0;
  iVar3 = DAT_0e03dd48 + 0x100;
  *(uint *)(DAT_0e03dd48 + 0x308) = DAT_0e03dd4c;
  *(undefined4 *)(iVar1 + 0x318) = 0;
  *(undefined4 *)(iVar1 + 0x328) = 0;
  *(undefined4 *)(iVar1 + 0x338) = 0;
  do {
    if ((int)((uVar2 >> (uVar4 & 0xff)) << 0x1f) < 0) {
      *(undefined4 *)(iVar3 + uVar4 * 4) = 0;
    }
    uVar4 = uVar4 + 1;
  } while (uVar4 != 0x20);
  FUN_0e03ced8(0x60,1,0);
  FUN_0e03cebc(0x60);
  return 0;
}

