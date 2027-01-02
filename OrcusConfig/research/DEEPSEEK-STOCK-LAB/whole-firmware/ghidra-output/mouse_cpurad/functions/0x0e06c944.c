
void FUN_0e06c944(void)

{
  undefined1 *puVar1;
  ushort uVar2;
  undefined1 uVar3;
  int iVar4;
  int iVar5;
  
  iVar4 = DAT_0e06c9a8;
  if (*(char *)(DAT_0e06c9a8 + 9) != '\0') {
    *(undefined1 *)(DAT_0e06c9a8 + 7) = 1;
    uVar2 = *(short *)(iVar4 + 4) + 1;
    *(ushort *)(iVar4 + 4) = uVar2;
    if (2999 < uVar2) {
      *(undefined2 *)(iVar4 + 4) = 0;
      *(undefined1 *)(iVar4 + 7) = 0;
      *(undefined1 *)(iVar4 + 9) = 0;
    }
    puVar1 = DAT_0e06c9b0;
    iVar5 = (uint)*(byte *)(DAT_0e06c9ac + 4) * 0xe9;
    if (*(char *)(iVar4 + 7) == '\0') {
      *DAT_0e06c9b0 = 0;
      puVar1[1] = 0;
      uVar3 = 0;
    }
    else {
      iVar4 = DAT_0e06c9ac + (uint)*(byte *)(DAT_0e06c9ac + iVar5 + 0x40) * 3 + iVar5;
      *DAT_0e06c9b0 = *(undefined1 *)(iVar4 + 0x60);
      uVar3 = *(undefined1 *)(iVar4 + 0x62);
      puVar1[1] = *(undefined1 *)(iVar4 + 0x61);
    }
    puVar1[2] = uVar3;
  }
  return;
}

