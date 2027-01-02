
undefined4 FUN_0e0856a0(int *param_1,int param_2)

{
  byte bVar1;
  bool bVar2;
  uint uVar3;
  int iVar4;
  undefined4 *puVar5;
  int iVar6;
  int iVar7;
  undefined4 *puVar8;
  int *piVar9;
  undefined4 *puVar10;
  int *piVar11;
  undefined4 uVar12;
  undefined4 uVar13;
  undefined8 uVar14;
  
  iVar7 = DAT_0e07e094;
  if (*(char *)((int)param_1 + 0xe) == param_2) {
    return 0;
  }
  uVar13 = 0;
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    uVar13 = getBasePriority();
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if ((bVar2) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  bVar1 = *(byte *)((int)param_1 + 0xd);
  if ((bVar1 & 0x1f) == 0) {
    uVar12 = 1;
    *(byte *)((int)param_1 + 0xd) = bVar1 & 0x7f;
    uVar14 = FUN_0e0859f2();
    iVar6 = (int)((ulonglong)uVar14 >> 0x20);
    iVar4 = (int)uVar14;
    *(char *)(iVar4 + 0xe) = (char)((ulonglong)uVar14 >> 0x20);
    *(byte *)(iVar4 + 0xd) = *(byte *)(iVar4 + 0xd) | 0x80;
    puVar10 = (undefined4 *)(iVar7 + 0x1c);
    puVar8 = (undefined4 *)*puVar10;
    if (puVar8 == puVar10) {
      puVar5 = *(undefined4 **)(iVar7 + 0x20);
    }
    else {
      puVar5 = *(undefined4 **)(iVar7 + 0x20);
      for (; puVar8 != (undefined4 *)0x0; puVar8 = (undefined4 *)*puVar8) {
        if ((iVar6 != *(char *)((int)puVar8 + 0xe)) && (iVar6 < *(char *)((int)puVar8 + 0xe))) {
          puVar5 = (undefined4 *)puVar8[1];
          *param_1 = (int)puVar8;
          param_1[1] = (int)puVar5;
          *puVar5 = param_1;
          puVar8[1] = param_1;
          goto LAB_0e07e024;
        }
        if (puVar5 == puVar8) break;
      }
    }
    *param_1 = (int)puVar10;
    param_1[1] = (int)puVar5;
    *puVar5 = param_1;
    *(int **)(iVar7 + 0x20) = param_1;
LAB_0e07e024:
    puVar8 = *(undefined4 **)(iVar7 + 0x1c);
    if ((puVar8 == puVar10) || (puVar8 == (undefined4 *)0x0)) {
      puVar8 = *(undefined4 **)(iVar7 + 0xc);
    }
    if (puVar8 != *(undefined4 **)(iVar7 + 8)) {
      FUN_0e07e528(puVar8);
    }
    *(undefined4 **)(iVar7 + 0x18) = puVar8;
  }
  else {
    uVar12 = 0;
    if ((int)((uint)bVar1 << 0x1e) < 0) {
      piVar11 = (int *)param_1[2];
      uVar14 = FUN_0e0859f2();
      iVar7 = (int)((ulonglong)uVar14 >> 0x20);
      *(char *)((int)uVar14 + 0xe) = (char)((ulonglong)uVar14 >> 0x20);
      piVar9 = (int *)*piVar11;
      if (piVar11 != piVar9) {
        for (; piVar9 != (undefined4 *)0x0; piVar9 = (int *)*piVar9) {
          if ((iVar7 != *(char *)((int)piVar9 + 0xe)) && (iVar7 < *(char *)((int)piVar9 + 0xe))) {
            puVar10 = (undefined4 *)piVar9[1];
            *param_1 = (int)piVar9;
            param_1[1] = (int)puVar10;
            *puVar10 = param_1;
            piVar9[1] = (int)param_1;
            goto LAB_0e07e03c;
          }
          if (piVar9 == (undefined4 *)piVar11[1]) break;
        }
      }
      puVar10 = (undefined4 *)piVar11[1];
      *param_1 = (int)piVar11;
      param_1[1] = (int)puVar10;
      *puVar10 = param_1;
      piVar11[1] = (int)param_1;
    }
    else {
      *(char *)((int)param_1 + 0xe) = (char)param_2;
    }
  }
LAB_0e07e03c:
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setBasePriority(uVar13);
  }
  InstructionSynchronizationBarrier(0xf);
  return uVar12;
}

