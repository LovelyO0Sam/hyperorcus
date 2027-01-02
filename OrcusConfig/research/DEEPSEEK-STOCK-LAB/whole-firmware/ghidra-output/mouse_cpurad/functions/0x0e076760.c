
void FUN_0e076760(void)

{
  short sVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  uint uVar5;
  
  uVar3 = FUN_0e085e56(DAT_0e0767bc,0xf,0,0,0,0);
  iVar2 = DAT_0e0767c0;
  uVar4 = 0;
  uVar5 = 0;
  do {
    if (-1 < (int)((uVar3 >> (uVar4 & 0xff)) << 0x1f)) {
      FUN_0e079058(iVar2 + uVar4 * 0x20,0x20);
      DataMemoryBarrier(0x1f);
      sVar1 = *(short *)(uVar4 * 0x20 + iVar2);
      if ((sVar1 != 0) && (sVar1 != 6)) {
        uVar5 = uVar5 | 1 << (uVar4 & 0xff);
      }
    }
    uVar4 = uVar4 + 1;
  } while (uVar4 != 4);
  FUN_0e085e3c(DAT_0e0767bc,uVar5);
  return;
}

