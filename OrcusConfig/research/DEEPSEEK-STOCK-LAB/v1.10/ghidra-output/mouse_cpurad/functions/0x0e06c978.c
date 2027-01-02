
void FUN_0e06c978(void)

{
  undefined1 *puVar1;
  ushort uVar2;
  undefined1 uVar3;
  int iVar4;
  int iVar5;
  
  iVar4 = DAT_0e06c9dc;
  if (*(char *)(DAT_0e06c9dc + 9) != '\0') {
    *(undefined1 *)(DAT_0e06c9dc + 7) = 1;
    uVar2 = *(short *)(iVar4 + 4) + 1;
    *(ushort *)(iVar4 + 4) = uVar2;
    if (2999 < uVar2) {
      *(undefined2 *)(iVar4 + 4) = 0;
      *(undefined1 *)(iVar4 + 7) = 0;
      *(undefined1 *)(iVar4 + 9) = 0;
    }
    puVar1 = DAT_0e06c9e4;
    iVar5 = (uint)*(byte *)(DAT_0e06c9e0 + 4) * 0xe9;
    if (*(char *)(iVar4 + 7) == '\0') {
      *DAT_0e06c9e4 = 0;
      puVar1[1] = 0;
      uVar3 = 0;
    }
    else {
      iVar4 = DAT_0e06c9e0 + (uint)*(byte *)(DAT_0e06c9e0 + iVar5 + 0x40) * 3 + iVar5;
      *DAT_0e06c9e4 = *(undefined1 *)(iVar4 + 0x60);
      uVar3 = *(undefined1 *)(iVar4 + 0x62);
      puVar1[1] = *(undefined1 *)(iVar4 + 0x61);
    }
    puVar1[2] = uVar3;
  }
  return;
}

