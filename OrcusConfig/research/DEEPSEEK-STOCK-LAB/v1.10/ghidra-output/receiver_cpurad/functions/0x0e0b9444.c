
uint FUN_0e0b9444(int param_1,undefined4 param_2)

{
  ushort uVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  uint *puVar5;
  uint uVar6;
  ushort *puVar7;
  
  iVar3 = FUN_0e0b9430(param_2);
  iVar2 = DAT_0e0b94b4;
  iVar3 = (uint)*(byte *)(param_1 + 4) * 0x58 + iVar3 + 8;
  uVar1 = *(ushort *)(DAT_0e0b94b4 + iVar3 * 2);
  uVar4 = (uint)uVar1;
  if ((int)(uVar4 << 0x17) < 0) {
    uVar6 = (uVar4 & 0x1fff) >> 9;
    *(ushort *)(DAT_0e0b94b4 + iVar3 * 2) = uVar1 & 0xe0ff;
    iVar3 = 0;
    uVar4 = (uint)*(byte *)(param_1 + 4);
    puVar7 = (ushort *)(uVar4 * 0xb0 + iVar2 + 0xe);
    while( true ) {
      puVar7 = puVar7 + 1;
      if (((*puVar7 & 0x100) != 0) && (uVar6 == (*puVar7 & 0x1fff) >> 9)) break;
      iVar3 = iVar3 + 1;
      if (iVar3 == 0x40) {
        *(undefined4 *)(iVar2 + (uVar4 * 0x16 + uVar6) * 8) = 0;
        puVar5 = (uint *)((uint)*(byte *)(param_1 + 4) * 0xb0 + iVar2 + 0x98);
        if ((int)((*puVar5 >> uVar6) << 0x1f) < 0) {
          uVar4 = DAT_0e0b9398;
        }
        else {
          do {
          } while (*puVar5 != *puVar5);
          *puVar5 = 1 << uVar6 | *puVar5;
          uVar4 = DAT_0e0b9394;
        }
        return uVar4;
      }
    }
  }
  return uVar4;
}

