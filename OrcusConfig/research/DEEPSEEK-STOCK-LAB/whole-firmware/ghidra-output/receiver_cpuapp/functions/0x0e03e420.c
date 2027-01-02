
int FUN_0e03e420(void)

{
  ushort uVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  ushort *puVar5;
  
  iVar3 = FUN_0e03e31c();
  iVar2 = DAT_0e03e470;
  iVar3 = iVar3 + 8;
  uVar1 = *(ushort *)(DAT_0e03e470 + iVar3 * 2);
  if ((int)((uint)uVar1 << 0x17) < 0) {
    uVar4 = (uVar1 & 0x1fff) >> 9;
    *(ushort *)(DAT_0e03e470 + iVar3 * 2) = uVar1 & 0xe0ff;
    iVar3 = 0;
    puVar5 = (ushort *)(iVar2 + 0xe);
    while( true ) {
      puVar5 = puVar5 + 1;
      if (((*puVar5 & 0x100) != 0) && (uVar4 == (*puVar5 & 0x1fff) >> 9)) break;
      iVar3 = iVar3 + 1;
      if (iVar3 == 0x40) {
        *(undefined4 *)(iVar2 + uVar4 * 8) = 0;
        if ((int)((*DAT_0e03e474 >> uVar4) << 0x1f) < 0) {
          iVar2 = DAT_0e03e2f8;
        }
        else {
          do {
          } while (*DAT_0e03e474 != *DAT_0e03e474);
          *DAT_0e03e474 = 1 << uVar4 | *DAT_0e03e474;
          iVar2 = DAT_0e03e2f4;
        }
        return iVar2;
      }
    }
  }
  return iVar3;
}

