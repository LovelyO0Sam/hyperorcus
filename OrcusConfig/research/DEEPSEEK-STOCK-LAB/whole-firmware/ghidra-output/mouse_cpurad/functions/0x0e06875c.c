
void FUN_0e06875c(int param_1,short param_2,int param_3,uint param_4)

{
  ulonglong uVar1;
  longlong lVar2;
  uint uVar3;
  uint uVar4;
  uint uVar5;
  uint uVar6;
  uint uVar7;
  uint uVar8;
  uint uVar9;
  uint uVar10;
  bool bVar11;
  undefined8 uVar12;
  longlong lVar13;
  
  if (param_1 != 0) {
    uVar8 = param_4;
    if (param_4 == 0) {
      uVar8 = 1000;
    }
    uVar10 = 0;
    uVar7 = 0x40000000;
    if (param_4 != 0) {
      uVar8 = param_4;
    }
    lVar13 = (longlong)((int)param_2 * (int)param_2) + (longlong)param_3 * (longlong)param_3;
    uVar4 = (uint)((ulonglong)lVar13 >> 0x20);
    for (; uVar4 <= uVar7 && (uint)(uVar10 <= (uint)lVar13) <= uVar4 - uVar7; uVar7 = uVar7 >> 2) {
      uVar10 = uVar10 >> 2 | uVar7 << 0x1e;
    }
    uVar4 = 0;
    uVar9 = 0;
    while( true ) {
      uVar5 = (uint)((ulonglong)lVar13 >> 0x20);
      if (uVar10 == 0 && uVar7 == 0) break;
      uVar3 = uVar10 + uVar4;
      uVar6 = uVar7 + uVar9 + CARRY4(uVar10,uVar4);
      uVar4 = uVar4 >> 1 | uVar9 << 0x1f;
      uVar9 = uVar9 >> 1;
      if (uVar6 < uVar5 || uVar5 - uVar6 < (uint)(uVar3 <= (uint)lVar13)) {
        lVar13 = lVar13 - CONCAT44(uVar6,uVar3);
        bVar11 = CARRY4(uVar10,uVar4);
        uVar4 = uVar10 + uVar4;
        uVar9 = uVar7 + uVar9 + bVar11;
      }
      uVar10 = uVar10 >> 2 | uVar7 << 0x1e;
      uVar7 = uVar7 >> 2;
    }
    uVar1 = (ulonglong)*(ushort *)(param_1 + 0x40) * (ulonglong)uVar4;
    lVar13 = (uVar1 & 0xffffffff) * (ulonglong)DAT_0e068868;
    lVar2 = (ulonglong)*(ushort *)(param_1 + 0x42) * (ulonglong)uVar8;
    uVar12 = FUN_0e0682a8((int)lVar13,
                          DAT_0e068868 * (int)(uVar1 >> 0x20) + (int)((ulonglong)lVar13 >> 0x20),
                          (int)lVar2,(int)((ulonglong)lVar2 >> 0x20));
    uVar7 = (uint)uVar12;
    if ((int)((ulonglong)uVar12 >> 0x20) != 0) {
      uVar7 = 0xffffffff;
    }
    if ((*(char *)(param_1 + 0x46) == '\0') || (19999 < uVar8)) {
      *(uint *)(param_1 + 0x38) = uVar7;
      *(undefined1 *)(param_1 + 0x46) = 1;
    }
    else {
      lVar13 = FUN_0e0682a8(uVar8 << 0x10,uVar8 >> 0x10,uVar8 + 1000,0);
      uVar8 = *(uint *)(param_1 + 0x38);
      lVar13 = lVar13 * CONCAT44(-(uint)(uVar7 < uVar8),uVar7 - uVar8);
      *(uint *)(param_1 + 0x38) =
           uVar8 + ((uint)lVar13 >> 0x10 | (int)((ulonglong)lVar13 >> 0x20) * 0x10000);
    }
    uVar7 = FUN_0e08006a(param_1,*(undefined4 *)(param_1 + 0x38));
    uVar8 = (uint)*(ushort *)(param_1 + 0x3e);
    if (uVar7 <= *(ushort *)(param_1 + 0x3e)) {
      uVar8 = uVar7;
    }
    *(short *)(param_1 + 0x3c) = (short)uVar8;
  }
  return;
}

