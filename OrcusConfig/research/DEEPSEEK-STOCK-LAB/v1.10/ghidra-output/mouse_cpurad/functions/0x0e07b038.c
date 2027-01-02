
void FUN_0e07b038(void)

{
  ushort uVar1;
  byte bVar2;
  byte bVar3;
  byte bVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  byte bVar8;
  undefined4 uVar9;
  uint uVar10;
  byte *pbVar11;
  uint uVar12;
  int iVar13;
  uint uVar14;
  int iVar15;
  uint uVar16;
  int *piVar17;
  bool bVar18;
  undefined8 uVar19;
  byte *local_58;
  uint local_44;
  int local_40 [7];
  
  iVar6 = DAT_0e07b044;
  iVar5 = DAT_0e07b040;
  uVar12 = (uint)(DAT_0e07b040 - DAT_0e07a98c) / 0xb0;
  switch(*(undefined1 *)(uVar12 * 0xc + DAT_0e07a990 + 8)) {
  case 0:
    bVar8 = (byte)*(undefined4 *)(DAT_0e07b044 + 0x304);
    break;
  case 1:
    bVar8 = (byte)*(undefined4 *)(DAT_0e07b044 + 0x314);
    break;
  case 2:
    bVar8 = (byte)*(undefined4 *)(DAT_0e07b044 + 0x324);
    break;
  case 3:
    bVar8 = (byte)*(undefined4 *)(DAT_0e07b044 + 0x334);
    break;
  case 4:
    bVar8 = (byte)*(undefined4 *)(DAT_0e07b044 + 0x344);
    break;
  case 5:
    bVar8 = (byte)*(undefined4 *)(DAT_0e07b044 + 0x354);
    break;
  case 6:
    bVar8 = (byte)*(undefined4 *)(DAT_0e07b044 + 0x364);
    break;
  default:
    uVar10 = 0;
    goto LAB_0e07a7b0;
  }
  uVar10 = (uint)bVar8;
LAB_0e07a7b0:
  iVar13 = uVar12 * 0xc;
  iVar15 = DAT_0e07a990 + iVar13;
  uVar12 = FUN_0e084fda(DAT_0e07b044,uVar10 | (uint)*(byte *)(iVar15 + 9) << 0x15,
                        *(undefined4 *)(DAT_0e07a990 + iVar13));
  if ((int)(uVar12 << 10) < 0) {
    FUN_0e0886b6(local_40,0,0x18);
    uVar9 = *(undefined4 *)(iVar15 + 4);
    FUN_0e07a6ac(local_40,uVar9);
    do {
      iVar15 = 0;
      piVar17 = local_40;
      local_58 = DAT_0e07a994;
      do {
        if ((int)((uint)(*(byte *)(DAT_0e07a990 + iVar13 + 4 + (uint)(*local_58 >> 3)) >>
                        (*local_58 & 7)) << 0x1f) < 0) {
          pbVar11 = (byte *)(DAT_0e07a998 + iVar15);
          while (iVar7 = *piVar17, iVar7 != 0) {
            bVar2 = (byte)iVar7;
            bVar3 = (byte)((uint)iVar7 >> 8);
            bVar4 = (byte)((uint)iVar7 >> 0x10);
            bVar8 = (byte)((uint)iVar7 >> 0x18);
            uVar14 = LZCOUNT((uint)(byte)((((((((bVar2 & 1) << 1 | bVar2 >> 1 & 1) << 1 |
                                              bVar2 >> 2 & 1) << 1 | bVar2 >> 3 & 1) << 1 |
                                            bVar2 >> 4 & 1) << 1 | bVar2 >> 5 & 1) << 1 |
                                          bVar2 >> 6 & 1) << 1 | bVar2 >> 7) << 0x18 |
                             (uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 |
                                              bVar3 >> 2 & 1) << 1 | bVar3 >> 3 & 1) << 1 |
                                            bVar3 >> 4 & 1) << 1 | bVar3 >> 5 & 1) << 1 |
                                          bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x10 |
                             (uint)(byte)((((((((bVar4 & 1) << 1 | bVar4 >> 1 & 1) << 1 |
                                              bVar4 >> 2 & 1) << 1 | bVar4 >> 3 & 1) << 1 |
                                            bVar4 >> 4 & 1) << 1 | bVar4 >> 5 & 1) << 1 |
                                          bVar4 >> 6 & 1) << 1 | bVar4 >> 7) << 8 |
                             (uint)(byte)((((((((bVar8 & 1) << 1 | bVar8 >> 1 & 1) << 1 |
                                              bVar8 >> 2 & 1) << 1 | bVar8 >> 3 & 1) << 1 |
                                            bVar8 >> 4 & 1) << 1 | bVar8 >> 5 & 1) << 1 |
                                          bVar8 >> 6 & 1) << 1 | bVar8 >> 7)) | (uint)*pbVar11 << 5;
            uVar19 = FUN_0e07a624(uVar14);
            uVar16 = (uint)((ulonglong)uVar19 >> 0x20);
            uVar1 = *(ushort *)(iVar5 + ((int)uVar19 + 8) * 2);
            uVar10 = uVar16 >> 3;
            *(byte *)((int)piVar17 + uVar10) =
                 *(byte *)((int)piVar17 + uVar10) & ~(byte)(1 << (uVar16 & 7));
            local_44 = uVar14;
            iVar7 = FUN_0e07a604(&local_44);
            uVar16 = (uVar1 & 0x1f) >> 2;
            uVar10 = (*(uint *)(iVar7 + (local_44 + 0x20) * 4) & 0x3ffff) >> 0x10;
            if ((int)((uint)(uVar1 >> 2) << 0x1d) < 0) {
              FUN_0e084f9c(iVar5,uVar14,uVar16);
              local_44 = uVar14;
              iVar7 = FUN_0e07a604(&local_44);
              if (uVar10 == (*(uint *)(iVar7 + (local_44 + 0x20) * 4) & 0x3ffff) >> 0x10) {
                FUN_0e084f7e(uVar14,0);
                FUN_0e084f7e(uVar14,uVar10);
              }
            }
            else {
              if (uVar10 == 2) {
                FUN_0e084f7e(uVar14,3);
                bVar18 = (uVar16 & 5) == 1;
LAB_0e07a92c:
                if (!bVar18) goto LAB_0e07a906;
              }
              else {
                FUN_0e084f7e(uVar14,2);
                if (uVar16 != 3) {
                  if (uVar10 != 3) goto LAB_0e07a906;
                  bVar18 = uVar16 == 2;
                  goto LAB_0e07a92c;
                }
              }
              FUN_0e084f9c(iVar5,uVar14,uVar16);
            }
LAB_0e07a906:
            local_44 = uVar14;
            iVar7 = FUN_0e07a604(&local_44);
            *(int *)(iVar7 + 0x20) = 1 << (local_44 & 0xff);
          }
        }
        iVar15 = iVar15 + 1;
        piVar17 = piVar17 + 1;
        local_58 = local_58 + 1;
      } while (iVar15 != 6);
      FUN_0e084fda(iVar6,0x200000,0);
      iVar15 = FUN_0e07a6ac(local_40,uVar9);
    } while (iVar15 != 0);
    uVar12 = uVar12 & 0xffdfffff;
  }
  for (; uVar12 != 0; uVar12 = uVar12 & ~(1 << iVar13)) {
    bVar2 = (byte)uVar12;
    bVar3 = (byte)(uVar12 >> 8);
    bVar4 = (byte)(uVar12 >> 0x10);
    bVar8 = (byte)(uVar12 >> 0x18);
    iVar13 = LZCOUNT((uint)(byte)((((((((bVar2 & 1) << 1 | bVar2 >> 1 & 1) << 1 | bVar2 >> 2 & 1) <<
                                      1 | bVar2 >> 3 & 1) << 1 | bVar2 >> 4 & 1) << 1 |
                                   bVar2 >> 5 & 1) << 1 | bVar2 >> 6 & 1) << 1 | bVar2 >> 7) << 0x18
                     | (uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 | bVar3 >> 2 & 1)
                                        << 1 | bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1) << 1 |
                                     bVar3 >> 5 & 1) << 1 | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) <<
                       0x10 | (uint)(byte)((((((((bVar4 & 1) << 1 | bVar4 >> 1 & 1) << 1 |
                                               bVar4 >> 2 & 1) << 1 | bVar4 >> 3 & 1) << 1 |
                                             bVar4 >> 4 & 1) << 1 | bVar4 >> 5 & 1) << 1 |
                                           bVar4 >> 6 & 1) << 1 | bVar4 >> 7) << 8 |
                     (uint)(byte)((((((((bVar8 & 1) << 1 | bVar8 >> 1 & 1) << 1 | bVar8 >> 2 & 1) <<
                                      1 | bVar8 >> 3 & 1) << 1 | bVar8 >> 4 & 1) << 1 |
                                   bVar8 >> 5 & 1) << 1 | bVar8 >> 6 & 1) << 1 | bVar8 >> 7));
    FUN_0e084f9c(iVar5,*(undefined2 *)(iVar5 + iVar13 * 2 + 0x9c),
                 (*(uint *)(iVar6 + (iVar13 + 0x144) * 4) & 0x3ffff) >> 0x10);
  }
  return;
}

