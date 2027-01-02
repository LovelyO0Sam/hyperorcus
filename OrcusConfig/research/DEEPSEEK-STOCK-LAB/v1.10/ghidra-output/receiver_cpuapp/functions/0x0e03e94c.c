
void FUN_0e03e94c(void)

{
  ushort uVar1;
  byte bVar2;
  byte bVar3;
  byte bVar4;
  byte bVar5;
  uint uVar6;
  int iVar7;
  uint uVar8;
  int iVar9;
  uint uVar10;
  uint uVar11;
  int *piVar12;
  int iVar13;
  byte *pbVar14;
  byte *pbVar15;
  bool bVar16;
  undefined8 uVar17;
  uint local_44;
  int local_40 [7];
  
  uVar6 = FUN_0e03e478(*(uint *)(DAT_0e03eae4 + 0x334) & 0xff | 0x80000,8);
  iVar13 = DAT_0e03eaf0;
  iVar7 = DAT_0e03eae4;
  if ((int)(uVar6 << 0xc) < 0) {
    FUN_0e042fe0(local_40,0,0x18);
    FUN_0e03e3b8(local_40,0x207);
    do {
      iVar13 = 0;
      piVar12 = local_40;
      pbVar14 = DAT_0e03eae8;
      do {
        if ((int)((uint)(*(byte *)(DAT_0e03eaec + (uint)(*pbVar14 >> 3)) >> (*pbVar14 & 7)) << 0x1f)
            < 0) {
          pbVar15 = (byte *)(iVar13 + DAT_0e03eaf4);
          while (iVar7 = *piVar12, iVar7 != 0) {
            bVar3 = (byte)iVar7;
            bVar4 = (byte)((uint)iVar7 >> 8);
            bVar5 = (byte)((uint)iVar7 >> 0x10);
            bVar2 = (byte)((uint)iVar7 >> 0x18);
            uVar8 = LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 |
                                             bVar3 >> 2 & 1) << 1 | bVar3 >> 3 & 1) << 1 |
                                           bVar3 >> 4 & 1) << 1 | bVar3 >> 5 & 1) << 1 |
                                         bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x18 |
                            (uint)(byte)((((((((bVar4 & 1) << 1 | bVar4 >> 1 & 1) << 1 |
                                             bVar4 >> 2 & 1) << 1 | bVar4 >> 3 & 1) << 1 |
                                           bVar4 >> 4 & 1) << 1 | bVar4 >> 5 & 1) << 1 |
                                         bVar4 >> 6 & 1) << 1 | bVar4 >> 7) << 0x10 |
                            (uint)(byte)((((((((bVar5 & 1) << 1 | bVar5 >> 1 & 1) << 1 |
                                             bVar5 >> 2 & 1) << 1 | bVar5 >> 3 & 1) << 1 |
                                           bVar5 >> 4 & 1) << 1 | bVar5 >> 5 & 1) << 1 |
                                         bVar5 >> 6 & 1) << 1 | bVar5 >> 7) << 8 |
                            (uint)(byte)((((((((bVar2 & 1) << 1 | bVar2 >> 1 & 1) << 1 |
                                             bVar2 >> 2 & 1) << 1 | bVar2 >> 3 & 1) << 1 |
                                           bVar2 >> 4 & 1) << 1 | bVar2 >> 5 & 1) << 1 |
                                         bVar2 >> 6 & 1) << 1 | bVar2 >> 7));
            uVar10 = uVar8 | (uint)*pbVar15 << 5;
            iVar7 = FUN_0e03e31c(uVar10);
            uVar1 = *(ushort *)(DAT_0e03eaf0 + (iVar7 + 8) * 2);
            *(byte *)((int)piVar12 + (uVar8 >> 3)) =
                 *(byte *)((int)piVar12 + (uVar8 >> 3)) & ~(byte)(1 << (uVar8 & 7));
            local_44 = uVar10;
            uVar17 = FUN_0e03e2fc(&local_44,uVar1 >> 2);
            uVar11 = (uVar1 & 0x1f) >> 2;
            uVar8 = (*(uint *)((int)uVar17 + (local_44 + 0x20) * 4) & 0x3ffff) >> 0x10;
            if ((int)((ulonglong)uVar17 >> 0x20) << 0x1d < 0) {
              FUN_0e03e330(uVar10,uVar11);
              local_44 = uVar10;
              iVar7 = FUN_0e03e2fc(&local_44);
              if (uVar8 == (*(uint *)(iVar7 + (local_44 + 0x20) * 4) & 0x3ffff) >> 0x10) {
                FUN_0e0428c8(uVar10,0);
                FUN_0e0428c8(uVar10,uVar8);
              }
            }
            else {
              if (uVar8 == 2) {
                FUN_0e0428c8(uVar10,3);
                bVar16 = (uVar11 & 5) == 1;
LAB_0e03ea96:
                if (!bVar16) goto LAB_0e03ea72;
              }
              else {
                FUN_0e0428c8(uVar10,2);
                if (uVar11 != 3) {
                  if (uVar8 != 3) goto LAB_0e03ea72;
                  bVar16 = uVar11 == 2;
                  goto LAB_0e03ea96;
                }
              }
              FUN_0e03e330(uVar10,uVar11);
            }
LAB_0e03ea72:
            local_44 = uVar10;
            iVar7 = FUN_0e03e2fc(&local_44);
            *(int *)(iVar7 + 0x20) = 1 << (local_44 & 0xff);
          }
        }
        iVar13 = iVar13 + 1;
        piVar12 = piVar12 + 1;
        pbVar14 = pbVar14 + 1;
      } while (iVar13 != 6);
      FUN_0e03e478(0x80000,0);
      iVar13 = FUN_0e03e3b8(local_40,0x207);
    } while (iVar13 != 0);
    uVar6 = uVar6 & 0xfff7ffff;
    iVar13 = DAT_0e03eaf0;
    iVar7 = DAT_0e03eae4;
  }
  for (; uVar6 != 0; uVar6 = uVar6 & ~(1 << iVar9)) {
    bVar3 = (byte)uVar6;
    bVar4 = (byte)(uVar6 >> 8);
    bVar5 = (byte)(uVar6 >> 0x10);
    bVar2 = (byte)(uVar6 >> 0x18);
    iVar9 = LZCOUNT((uint)(byte)((((((((bVar3 & 1) << 1 | bVar3 >> 1 & 1) << 1 | bVar3 >> 2 & 1) <<
                                     1 | bVar3 >> 3 & 1) << 1 | bVar3 >> 4 & 1) << 1 |
                                  bVar3 >> 5 & 1) << 1 | bVar3 >> 6 & 1) << 1 | bVar3 >> 7) << 0x18
                    | (uint)(byte)((((((((bVar4 & 1) << 1 | bVar4 >> 1 & 1) << 1 | bVar4 >> 2 & 1)
                                       << 1 | bVar4 >> 3 & 1) << 1 | bVar4 >> 4 & 1) << 1 |
                                    bVar4 >> 5 & 1) << 1 | bVar4 >> 6 & 1) << 1 | bVar4 >> 7) <<
                      0x10 | (uint)(byte)((((((((bVar5 & 1) << 1 | bVar5 >> 1 & 1) << 1 |
                                              bVar5 >> 2 & 1) << 1 | bVar5 >> 3 & 1) << 1 |
                                            bVar5 >> 4 & 1) << 1 | bVar5 >> 5 & 1) << 1 |
                                          bVar5 >> 6 & 1) << 1 | bVar5 >> 7) << 8 |
                    (uint)(byte)((((((((bVar2 & 1) << 1 | bVar2 >> 1 & 1) << 1 | bVar2 >> 2 & 1) <<
                                     1 | bVar2 >> 3 & 1) << 1 | bVar2 >> 4 & 1) << 1 |
                                  bVar2 >> 5 & 1) << 1 | bVar2 >> 6 & 1) << 1 | bVar2 >> 7));
    FUN_0e03e330(*(undefined2 *)(iVar13 + iVar9 * 2 + 0x9c),
                 (*(uint *)(iVar7 + (iVar9 + 0x144) * 4) & 0x3ffff) >> 0x10);
  }
  return;
}

