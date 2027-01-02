
int FUN_0e07a11c(int param_1)

{
  code *pcVar1;
  uint uVar2;
  int iVar3;
  uint *puVar4;
  
  FUN_0e075828(0x1a4,1,0);
  iVar3 = *(int *)(param_1 + 4);
  FUN_0e084b5e(*(undefined4 *)(iVar3 + 0x38),1);
  iVar3 = FUN_0e07b3ec(iVar3,iVar3 + 8,DAT_0e07a15c,*(undefined4 *)(param_1 + 0x10));
  pcVar1 = DAT_0e07a164;
  if (iVar3 != DAT_0e07a160) {
    return -0x10;
  }
  puVar4 = *(uint **)(param_1 + 0x24);
  if (puVar4 != (uint *)0x0) {
    *(undefined1 *)(puVar4 + 1) = 3;
  }
  iVar3 = FUN_0e0811ee(param_1);
  if (iVar3 != 0) {
    iVar3 = (*pcVar1)(param_1,3);
    if ((iVar3 < 0) && (iVar3 != -0x86)) {
      return iVar3;
    }
    if (puVar4 == (uint *)0x0) {
      iVar3 = (*pcVar1)(param_1);
      return iVar3;
    }
    *(undefined1 *)(puVar4 + 1) = 1;
    uVar2 = *puVar4;
    if (-1 < (int)(uVar2 << 0x18)) {
      iVar3 = (*pcVar1)(param_1);
      *(char *)(puVar4 + 1) = (char)((uVar2 & 0xff) >> 7);
      return iVar3;
    }
  }
  return 0;
}

