
void FUN_0e07fe3c(int param_1)

{
  ushort uVar1;
  ushort uVar2;
  ulonglong uVar3;
  longlong lVar4;
  undefined4 uVar5;
  uint uVar6;
  int iVar7;
  uint uVar8;
  uint uVar9;
  uint uVar10;
  int iVar11;
  int *piVar12;
  uint *puVar13;
  uint uVar14;
  uint *puVar15;
  int *piVar16;
  undefined4 *puVar17;
  uint uVar18;
  undefined8 uVar19;
  int local_48 [9];
  
  uVar10 = (uint)*(byte *)(param_1 + 6);
  if (uVar10 < 2) {
    *(undefined4 *)(param_1 + 0x1c) = 0;
  }
  else {
    piVar12 = local_48;
    puVar13 = (uint *)(local_48 + 4);
    uVar14 = 0;
    uVar8 = uVar10 - 1;
    iVar11 = param_1;
    puVar15 = puVar13;
    piVar16 = piVar12;
    do {
      uVar2 = *(ushort *)(iVar11 + 0xe);
      iVar7 = (uint)*(ushort *)(iVar11 + 0xc) - (uint)*(ushort *)(iVar11 + 8);
      uVar1 = *(ushort *)(iVar11 + 10);
      uVar14 = uVar14 + 1;
      *piVar16 = iVar7;
      uVar18 = 0;
      if (iVar7 != 0) {
        uVar18 = (uint)uVar2 - (uint)uVar1;
        uVar18 = FUN_0e068208(uVar18 * 0x10000,((int)uVar18 >> 0x1f) << 0x10 | uVar18 >> 0x10,iVar7,
                              0);
      }
      *puVar15 = uVar18;
      iVar11 = iVar11 + 4;
      puVar15 = puVar15 + 1;
      piVar16 = piVar16 + 1;
    } while (uVar14 < uVar8);
    if (uVar10 == 2) {
      *(int *)(param_1 + 0x1c) = local_48[4];
      *(int *)(param_1 + 0x20) = local_48[4];
    }
    else {
      uVar5 = FUN_0e07fda2(local_48[4],local_48[5],local_48[0],local_48[1]);
      *(undefined4 *)(param_1 + 0x1c) = uVar5;
      uVar5 = FUN_0e07fda2(local_48[uVar10 + 2],local_48[uVar10 + 1],local_48[uVar10 - 2],
                           local_48[uVar10 - 3]);
      uVar10 = 1;
      puVar17 = (undefined4 *)(param_1 + 0x1c);
      *(undefined4 *)(param_1 + uVar8 * 4 + 0x1c) = uVar5;
      do {
        uVar18 = *puVar13;
        puVar13 = puVar13 + 1;
        uVar19 = FUN_0e07fd8a(uVar18,*puVar13);
        uVar14 = (uint)((ulonglong)uVar19 >> 0x20);
        uVar5 = 0;
        if ((int)uVar19 != 0) {
          uVar6 = *piVar12 + piVar12[1] * 2;
          uVar9 = piVar12[1] + *piVar12 * 2;
          lVar4 = (ulonglong)uVar18 * (ulonglong)uVar9 +
                  CONCAT44(uVar9 * ((int)uVar18 >> 0x1f),(int)((ulonglong)uVar14 * (ulonglong)uVar6)
                          );
          if ((int)lVar4 == 0 &&
              uVar6 * ((int)uVar14 >> 0x1f) + (int)((ulonglong)uVar14 * (ulonglong)uVar6 >> 0x20) +
              (int)((ulonglong)lVar4 >> 0x20) == 0) {
            uVar5 = 0;
          }
          else {
            uVar3 = (ulonglong)(uVar6 + uVar9) * (ulonglong)uVar18;
            lVar4 = (uVar3 & 0xffffffff) * (ulonglong)uVar14;
            uVar5 = FUN_0e068208((int)lVar4,
                                 (int)((ulonglong)lVar4 >> 0x20) +
                                 uVar14 * (uVar18 * CARRY4(uVar6,uVar9) +
                                           (uVar6 + uVar9) * ((int)uVar18 >> 0x1f) +
                                          (int)(uVar3 >> 0x20)) + (int)uVar3 * ((int)uVar14 >> 0x1f)
                                );
          }
        }
        uVar10 = uVar10 + 1;
        puVar17 = puVar17 + 1;
        *puVar17 = uVar5;
        piVar12 = piVar12 + 1;
      } while (uVar10 < uVar8);
    }
  }
  return;
}

