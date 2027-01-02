
void FUN_0e03f5b0(void)

{
  char *pcVar1;
  bool bVar2;
  int iVar3;
  
  DataMemoryBarrier(0x1f);
  iVar3 = 0;
  pcVar1 = DAT_0e03f5e4;
  do {
    pcVar1 = pcVar1 + -1;
    if (*pcVar1 != *(char *)(DAT_0e03f5e8 + iVar3)) {
      bVar2 = true;
      goto LAB_0e03f5ce;
    }
    iVar3 = iVar3 + 1;
  } while (iVar3 != 0x10);
  bVar2 = false;
LAB_0e03f5ce:
  DataMemoryBarrier(0x1f);
  if (bVar2) {
    FUN_0e03f4bc();
    return;
  }
  return;
}

