
void FUN_0e07cfc0(void)

{
  char *pcVar1;
  bool bVar2;
  int iVar3;
  
  DataMemoryBarrier(0x1f);
  iVar3 = 0;
  pcVar1 = DAT_0e07cff4;
  do {
    pcVar1 = pcVar1 + -1;
    if (*pcVar1 != *(char *)(DAT_0e07cff8 + iVar3)) {
      bVar2 = true;
      goto LAB_0e07cfde;
    }
    iVar3 = iVar3 + 1;
  } while (iVar3 != 0x10);
  bVar2 = false;
LAB_0e07cfde:
  DataMemoryBarrier(0x1f);
  if (bVar2) {
    FUN_0e07cecc();
    return;
  }
  return;
}

