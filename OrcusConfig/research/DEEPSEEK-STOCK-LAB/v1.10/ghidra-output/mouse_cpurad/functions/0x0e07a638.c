
void FUN_0e07a638(int param_1,undefined4 param_2)

{
  ushort uVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  ushort *puVar5;
  
  iVar3 = FUN_0e07a624(param_2);
  iVar2 = DAT_0e07a6a8;
  iVar3 = (uint)*(byte *)(param_1 + 4) * 0x58 + iVar3 + 8;
  uVar1 = *(ushort *)(DAT_0e07a6a8 + iVar3 * 2);
  if ((int)((uint)uVar1 << 0x17) < 0) {
    uVar4 = (uVar1 & 0x1fff) >> 9;
    *(ushort *)(DAT_0e07a6a8 + iVar3 * 2) = uVar1 & 0xe0ff;
    iVar3 = 0;
    puVar5 = (ushort *)((uint)*(byte *)(param_1 + 4) * 0xb0 + iVar2 + 0xe);
    while( true ) {
      puVar5 = puVar5 + 1;
      if (((*puVar5 & 0x100) != 0) && (uVar4 == (*puVar5 & 0x1fff) >> 9)) break;
      iVar3 = iVar3 + 1;
      if (iVar3 == 0x40) {
        *(undefined4 *)(iVar2 + ((uint)*(byte *)(param_1 + 4) * 0x16 + uVar4) * 8) = 0;
        FUN_0e07a52c((uint)*(byte *)(param_1 + 4) * 0xb0 + iVar2 + 0x98);
        return;
      }
    }
  }
  return;
}

