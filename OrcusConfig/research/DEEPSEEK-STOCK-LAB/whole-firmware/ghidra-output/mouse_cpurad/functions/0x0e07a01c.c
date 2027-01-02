
int FUN_0e07a01c(int param_1)

{
  code *pcVar1;
  int iVar2;
  uint uVar3;
  uint *puVar4;
  
  pcVar1 = DAT_0e07a024;
  puVar4 = *(uint **)(param_1 + 0x24);
  if (puVar4 != (uint *)0x0) {
    *(undefined1 *)(puVar4 + 1) = 3;
  }
  iVar2 = FUN_0e0811ee(param_1);
  if (iVar2 != 0) {
    iVar2 = (*pcVar1)(param_1,3);
    if ((iVar2 < 0) && (iVar2 != -0x86)) {
      return iVar2;
    }
    if (puVar4 == (uint *)0x0) {
      iVar2 = (*pcVar1)(param_1);
      return iVar2;
    }
    *(undefined1 *)(puVar4 + 1) = 1;
    uVar3 = *puVar4;
    if (-1 < (int)(uVar3 << 0x18)) {
      iVar2 = (*pcVar1)(param_1);
      *(char *)(puVar4 + 1) = (char)((uVar3 & 0xff) >> 7);
      return iVar2;
    }
  }
  return 0;
}

