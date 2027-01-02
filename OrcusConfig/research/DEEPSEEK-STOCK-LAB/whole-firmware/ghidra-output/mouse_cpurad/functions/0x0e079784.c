
int FUN_0e079784(int param_1)

{
  code *pcVar1;
  int iVar2;
  uint uVar3;
  int iVar4;
  uint *puVar5;
  
  if (*(int *)(*(int *)(param_1 + 4) + 0x10) != 0) {
    iVar4 = *(int *)(param_1 + 4) + 0x10;
    iVar2 = FUN_0e07ae94(iVar4);
    if (iVar2 == 0) {
      iVar2 = FUN_0e07adf0(iVar4,0);
      if (iVar2 != DAT_0e0797d0) {
        return -5;
      }
      FUN_0e07ad98(iVar4,DAT_0e0797d4,0);
      FUN_0e075828(0x69,1,0);
    }
  }
  pcVar1 = DAT_0e0797d8;
  puVar5 = *(uint **)(param_1 + 0x24);
  if (puVar5 != (uint *)0x0) {
    *(undefined1 *)(puVar5 + 1) = 3;
  }
  iVar2 = FUN_0e0811ee(param_1);
  if (iVar2 != 0) {
    iVar2 = (*pcVar1)(param_1,3);
    if ((iVar2 < 0) && (iVar2 != -0x86)) {
      return iVar2;
    }
    if (puVar5 == (uint *)0x0) {
      iVar2 = (*pcVar1)(param_1);
      return iVar2;
    }
    *(undefined1 *)(puVar5 + 1) = 1;
    uVar3 = *puVar5;
    if (-1 < (int)(uVar3 << 0x18)) {
      iVar2 = (*pcVar1)(param_1);
      *(char *)(puVar5 + 1) = (char)((uVar3 & 0xff) >> 7);
      return iVar2;
    }
  }
  return 0;
}

