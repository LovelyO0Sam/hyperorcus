
undefined4 FUN_0e079d94(void)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  
  iVar1 = DAT_0e079ddc;
  uVar3 = 0;
  iVar2 = DAT_0e079ddc + 0x100;
  *(undefined4 *)(DAT_0e079ddc + 0x308) = 0x1041;
  *(undefined4 *)(iVar1 + 0x318) = 0;
  *(undefined4 *)(iVar1 + 0x328) = 0;
  *(undefined4 *)(iVar1 + 0x338) = 0;
  do {
    if ((int)((0x1041U >> (uVar3 & 0xff)) << 0x1f) < 0) {
      *(undefined4 *)(iVar2 + uVar3 * 4) = 0;
    }
    uVar3 = uVar3 + 1;
  } while (uVar3 != 0x20);
  FUN_0e075850(0x60,1,0);
  FUN_0e07580c(0x60);
  return 0;
}

