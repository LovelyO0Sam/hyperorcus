
void FUN_0e07a2e4(undefined4 param_1,undefined4 param_2,uint param_3,uint param_4)

{
  byte bVar1;
  uint *puVar2;
  bool bVar3;
  uint *puVar4;
  undefined4 *puVar5;
  uint uVar6;
  int iVar7;
  undefined4 uVar8;
  uint uVar9;
  uint uVar10;
  int iVar11;
  int iVar12;
  undefined4 uVar13;
  uint uVar14;
  
  puVar4 = DAT_0e07a31c;
  uVar14 = *DAT_0e07a31c;
  puVar2 = DAT_0e07a31c + 1;
  uVar9 = (param_4 - *puVar2) - (uint)(param_3 < uVar14);
  uVar6 = param_3 - uVar14 >> 5;
  uVar10 = uVar6 * 0x20;
  *DAT_0e07a31c = uVar10 + uVar14;
  puVar4[1] = *puVar2 + (uVar9 & 0x1f) + (uint)CARRY4(uVar10,uVar14);
  puVar2 = DAT_0e07a320;
  *DAT_0e07a320 = param_3;
  puVar2[1] = param_4;
  puVar5 = DAT_0e07a324;
  *DAT_0e07a324 = 0;
  puVar5[1] = 0;
  puVar2 = DAT_0e07e848;
  uVar13 = 0;
  bVar3 = (bool)isCurrentModePrivileged();
  if (bVar3) {
    uVar13 = getBasePriority();
  }
  bVar3 = (bool)isCurrentModePrivileged();
  if ((bVar3) && (uVar10 = getBasePriority(), uVar10 == 0 || 0x60 < uVar10)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  *DAT_0e07e848 = uVar6 | uVar9 * 0x8000000;
  iVar7 = FUN_0e07e614();
  puVar4 = DAT_0e07e84c;
  while( true ) {
    uVar6 = *puVar2;
    uVar10 = *puVar4;
    uVar9 = puVar4[1];
    iVar11 = (int)uVar6 >> 0x1f;
    if (iVar7 == 0) break;
    uVar14 = *(uint *)(iVar7 + 0x10);
    iVar12 = *(int *)(iVar7 + 0x14);
    if ((int)((iVar11 - iVar12) - (uint)(uVar6 < uVar14)) < 0 !=
        (SBORROW4(iVar11,iVar12) != SBORROW4(iVar11 - iVar12,(uint)(uVar6 < uVar14)))) {
      *(uint *)(iVar7 + 0x10) = uVar14 - uVar6;
      *(uint *)(iVar7 + 0x14) = (iVar12 - iVar11) - (uint)(uVar14 < uVar6);
      break;
    }
    *(undefined4 *)(iVar7 + 0x10) = 0;
    *(undefined4 *)(iVar7 + 0x14) = 0;
    *puVar4 = uVar14 + uVar10;
    puVar4[1] = uVar9 + ((int)uVar14 >> 0x1f) + (uint)CARRY4(uVar14,uVar10);
    iVar7 = FUN_0e07e638();
    bVar3 = (bool)isCurrentModePrivileged();
    if (bVar3) {
      setBasePriority(uVar13);
    }
    InstructionSynchronizationBarrier(0xf);
    (**(code **)(iVar7 + 8))();
    uVar13 = 0;
    bVar3 = (bool)isCurrentModePrivileged();
    if (bVar3) {
      uVar13 = getBasePriority();
    }
    bVar3 = (bool)isCurrentModePrivileged();
    if ((bVar3) && (uVar6 = getBasePriority(), uVar6 == 0 || 0x60 < uVar6)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    *puVar2 = *puVar2 - uVar14;
    iVar7 = FUN_0e07e614();
  }
  *puVar4 = uVar6 + uVar10;
  puVar4[1] = uVar9 + iVar11 + (uint)CARRY4(uVar6,uVar10);
  *puVar2 = 0;
  uVar8 = FUN_0e085bfa(0);
  FUN_0e07a3f0(uVar8,0);
  bVar3 = (bool)isCurrentModePrivileged();
  if (bVar3) {
    setBasePriority(uVar13);
  }
  InstructionSynchronizationBarrier(0xf);
  uVar13 = 0;
  bVar3 = (bool)isCurrentModePrivileged();
  if (bVar3) {
    uVar13 = getBasePriority();
  }
  bVar3 = (bool)isCurrentModePrivileged();
  if ((bVar3) && (uVar6 = getBasePriority(), uVar6 == 0 || 0x60 < uVar6)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  iVar11 = *(int *)(DAT_0e07e5cc + 8);
  iVar7 = *DAT_0e07e5d0;
  if (*DAT_0e07e5d0 != iVar11) {
    bVar1 = *(byte *)(DAT_0e07e5cc + 0x10);
    *DAT_0e07e5d0 = 0;
    if ((*(char *)(DAT_0e07e5d4 + (uint)bVar1) == '\0') ||
       (iVar7 = FUN_0e07e4ec(iVar11), iVar7 == 0)) goto LAB_0e07e598;
    if ((*(byte *)(iVar11 + 0xd) & 0x1f) == 0) {
      FUN_0e07ddf0(iVar11);
    }
    iVar7 = iVar11;
  }
  FUN_0e07e528(iVar7);
LAB_0e07e598:
  bVar3 = (bool)isCurrentModePrivileged();
  if (bVar3) {
    setBasePriority(uVar13);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

