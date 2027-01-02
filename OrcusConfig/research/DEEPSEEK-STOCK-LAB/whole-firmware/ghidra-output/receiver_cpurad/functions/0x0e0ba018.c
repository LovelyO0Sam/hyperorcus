
void FUN_0e0ba018(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  byte bVar1;
  byte bVar2;
  byte bVar3;
  byte bVar4;
  int iVar5;
  int iVar6;
  int *piVar7;
  code *pcVar8;
  undefined4 uVar9;
  uint uVar10;
  undefined4 uVar11;
  uint uVar12;
  int iVar13;
  uint uVar14;
  uint *puVar15;
  
  iVar5 = DAT_0e0ba0c0;
  uVar14 = *(uint *)(DAT_0e0ba0bc + 0x35c);
  puVar15 = (uint *)(DAT_0e0ba0c0 + 0x78);
  while (uVar14 != 0) {
    bVar2 = (byte)uVar14;
    bVar3 = (byte)(uVar14 >> 8);
    bVar4 = (byte)(uVar14 >> 0x10);
    bVar1 = (byte)(uVar14 >> 0x18);
    iVar6 = LZCOUNT((uint)(byte)((((((((bVar2 & 1) << 1 | bVar2 >> 1 & 1) << 1 | bVar2 >> 2 & 1) <<
                                     1 | bVar2 >> 3 & 1) << 1 | bVar2 >> 4 & 1) << 1 |
                                  bVar2 >> 5 & 1) << 1 | bVar2 >> 6 & 1) << 1 | bVar2 >> 7) << 0x18
                    | (uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 | bVar3 >> 2 & 1)
                                       << 1 | bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1) << 1 |
                                    bVar3 >> 5 & 1) << 1 | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) <<
                      0x10 | (uint)(byte)((((((((bVar4 & 1) << 1 | bVar4 >> 1 & 1) << 1 |
                                              bVar4 >> 2 & 1) << 1 | bVar4 >> 3 & 1) << 1 |
                                            bVar4 >> 4 & 1) << 1 | bVar4 >> 5 & 1) << 1 |
                                          bVar4 >> 6 & 1) << 1 | bVar4 >> 7) << 8 |
                    (uint)(byte)((((((((bVar1 & 1) << 1 | bVar1 >> 1 & 1) << 1 | bVar1 >> 2 & 1) <<
                                     1 | bVar1 >> 3 & 1) << 1 | bVar1 >> 4 & 1) << 1 |
                                  bVar1 >> 5 & 1) << 1 | bVar1 >> 6 & 1) << 1 | bVar1 >> 7));
    uVar14 = uVar14 & ~(1 << iVar6);
    uVar12 = (uint)*(byte *)(iVar5 + iVar6 + 0x48);
    piVar7 = (int *)(DAT_0e0ba0c4 + iVar6 * 4);
    if (*(int *)(uVar12 * 0xc + iVar5 + 0xc) == 0) {
      if (*piVar7 != 0) {
        *piVar7 = 0;
      }
    }
    else {
      uVar10 = *puVar15;
      *puVar15 = uVar10 & ~(1 << iVar6);
      if ((int)((uVar10 >> iVar6) << 0x1f) < 0) {
        uVar11 = *(undefined4 *)(iVar6 * 0x10 + 0x5f99c524);
        uVar9 = *(undefined4 *)(iVar6 * 0x10 + 0x5f99c520);
      }
      else {
        uVar9 = *(undefined4 *)(iVar5 + (uVar12 + 0xb) * 8);
        uVar11 = *(undefined4 *)(iVar5 + (uVar12 + 0xb) * 8 + 4);
      }
      if (*piVar7 != 0) {
        *piVar7 = 0;
        iVar13 = uVar12 * 0xc + iVar5;
        pcVar8 = *(code **)(iVar13 + 0xc);
        (*pcVar8)(iVar6,pcVar8,uVar9,uVar11,*(undefined4 *)(iVar13 + 0x10),param_2,param_3);
      }
    }
  }
  return;
}

