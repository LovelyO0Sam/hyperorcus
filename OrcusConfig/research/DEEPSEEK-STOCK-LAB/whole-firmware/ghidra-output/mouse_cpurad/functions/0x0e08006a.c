
uint FUN_0e08006a(int param_1,uint param_2)

{
  longlong lVar1;
  longlong lVar2;
  uint uVar3;
  longlong lVar4;
  uint uVar5;
  uint uVar6;
  uint uVar7;
  int iVar8;
  uint uVar9;
  int iVar10;
  int iVar11;
  uint uVar12;
  uint uVar13;
  uint uVar14;
  uint uVar15;
  int iVar16;
  uint uVar17;
  uint uVar18;
  ulonglong uVar19;
  
  uVar5 = 100;
  if (param_1 != 0) {
    if ((uint)*(ushort *)(param_1 + 8) * 100 < param_2) {
      iVar10 = param_1 + (uint)*(byte *)(param_1 + 6) * 4;
      if (param_2 < (uint)*(ushort *)(iVar10 + 4) * 100) {
        uVar5 = 0;
        while (uVar5 < *(byte *)(param_1 + 6) - 1) {
          uVar17 = (uint)*(ushort *)(param_1 + 8 + (uVar5 + 1) * 4);
          if (param_2 <= uVar17 * 100) {
            param_1 = param_1 + uVar5 * 4;
            uVar14 = (uint)*(ushort *)(param_1 + 8);
            param_2 = param_2 + uVar14 * -100;
            uVar19 = FUN_0e068208(param_2 * 0x10000,param_2 >> 0x10,uVar17 * 100 + uVar14 * -100,0);
            lVar1 = (uVar19 & 0xffffffff) * (uVar19 & 0xffffffff);
            uVar15 = (int)((ulonglong)lVar1 >> 0x20) + (int)(uVar19 >> 0x20) * (int)uVar19 * 2;
            uVar13 = (uint)lVar1 >> 0x10 | uVar15 * 0x10000;
            iVar16 = (int)uVar15 >> 0x10;
            lVar1 = uVar19 * CONCAT44(iVar16,uVar13);
            iVar11 = (int)((ulonglong)lVar1 >> 0x20);
            uVar6 = (uint)lVar1 >> 0x10 | iVar11 * 0x10000;
            iVar11 = iVar11 >> 0x10;
            uVar5 = uVar6 * 2;
            iVar10 = iVar11 * 2 + (uint)CARRY4(uVar6,uVar6);
            uVar3 = uVar13 * -3;
            iVar8 = (iVar16 - (iVar16 << 2 | (uVar15 & 0xffff) >> 0xe)) -
                    (uint)(uVar13 < uVar13 * 4);
            uVar9 = uVar6 + uVar13 * -2;
            iVar11 = (iVar11 - (iVar16 * 2 + (uint)CARRY4(uVar13,uVar13))) -
                     (uint)(uVar6 < uVar13 * 2);
            uVar15 = *(uint *)(param_1 + 0x1c);
            uVar12 = uVar17 - uVar14;
            lVar4 = (uVar19 + CONCAT44(iVar11,uVar9)) *
                    CONCAT44((int)((ulonglong)uVar15 * (ulonglong)uVar12 >> 0x20) +
                             uVar12 * ((int)uVar15 >> 0x1f) + uVar15 * -(uint)(uVar17 < uVar14),
                             (int)((ulonglong)uVar15 * (ulonglong)uVar12));
            uVar15 = (uint)*(ushort *)(param_1 + 10) * 0x10000;
            uVar18 = (uint)*(ushort *)(param_1 + 0xe) * 0x10000;
            lVar1 = (ulonglong)(uVar6 * -2 + uVar13 * 3) * (ulonglong)uVar18;
            uVar7 = *(uint *)(param_1 + 0x20);
            uVar19 = (ulonglong)uVar7 * (ulonglong)uVar12;
            lVar2 = (uVar19 & 0xffffffff) * (ulonglong)(uVar9 + uVar13);
            lVar1 = (ulonglong)(uVar5 + uVar3 + 0x10000) * (ulonglong)uVar15 +
                    CONCAT44(uVar15 * (iVar10 + iVar8 + (uint)CARRY4(uVar5,uVar3) +
                                      (uint)(0xfffeffff < uVar5 + uVar3)),(int)lVar4) +
                    CONCAT44((int)((ulonglong)lVar4 >> 0x20),(int)lVar1) +
                    CONCAT44(uVar18 * (((-iVar10 - (uint)(uVar5 != 0)) - iVar8) -
                                      (uint)(uVar6 * -2 < uVar3)) + (int)((ulonglong)lVar1 >> 0x20),
                             (int)lVar2);
            iVar10 = (uVar9 + uVar13) *
                     (uVar12 * ((int)uVar7 >> 0x1f) + uVar7 * -(uint)(uVar17 < uVar14) +
                     (int)(uVar19 >> 0x20)) +
                     (int)uVar19 * (iVar11 + iVar16 + (uint)CARRY4(uVar9,uVar13)) +
                     (int)((ulonglong)lVar2 >> 0x20) + (int)((ulonglong)lVar1 >> 0x20);
            uVar5 = uVar15;
            if (uVar18 < uVar15) {
              uVar5 = uVar18;
            }
            uVar17 = (uint)lVar1 >> 0x10 | iVar10 * 0x10000;
            iVar10 = iVar10 >> 0x10;
            if ((int)(uint)(uVar17 < uVar5) <= iVar10) {
              if (uVar15 < uVar18) {
                uVar15 = uVar18;
              }
              uVar5 = uVar15;
              if (iVar10 < (int)(uint)(uVar17 < uVar15)) {
                uVar5 = uVar17;
              }
            }
            return uVar5 + 0x8000 >> 0x10;
          }
          uVar5 = uVar5 + 1;
        }
        uVar5 = 100;
      }
      else {
        uVar5 = (uint)*(ushort *)(iVar10 + 6);
      }
    }
    else {
      uVar5 = (uint)*(ushort *)(param_1 + 10);
    }
  }
  return uVar5;
}

