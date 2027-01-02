
void FUN_0e07b5c8(void)

{
  int iVar1;
  int *piVar2;
  uint uVar3;
  
  piVar2 = DAT_0e07b628;
  iVar1 = DAT_0e07b624;
  *(undefined4 *)(DAT_0e07b624 + 0x500) = 0;
  uVar3 = *(uint *)(iVar1 + 0x304);
  *(undefined1 *)(piVar2 + 0x18) = *(undefined1 *)((int)piVar2 + 0x61);
  uVar3 = uVar3 & 0xffffffcc;
  if (*piVar2 != 0) {
    uVar3 = uVar3 | 0x23;
  }
  *(undefined4 *)(iVar1 + 0x11c) = 0;
  *(undefined4 *)(iVar1 + 0x118) = 0;
  *(undefined4 *)(iVar1 + 0x108) = 0;
  if ((int)((uint)*(byte *)((int)piVar2 + 0x65) << 0x1f) < 0) {
    uVar3 = uVar3 | 0x80;
  }
  if ((int)((uint)*(byte *)((int)piVar2 + 0x66) << 0x1f) < 0) {
    uVar3 = uVar3 | 0x40;
  }
  *(uint *)(DAT_0e07b624 + 0x300) = uVar3;
  return;
}

