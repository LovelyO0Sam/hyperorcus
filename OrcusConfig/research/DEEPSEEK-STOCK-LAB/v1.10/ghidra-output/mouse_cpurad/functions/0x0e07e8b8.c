
void FUN_0e07e8b8(int *param_1)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  int extraout_r1;
  uint uVar4;
  int *piVar5;
  int iVar6;
  undefined4 uVar7;
  bool bVar8;
  undefined8 uVar9;
  
  uVar7 = 0;
  bVar8 = (bool)isCurrentModePrivileged();
  if (bVar8) {
    uVar7 = getBasePriority();
  }
  bVar8 = (bool)isCurrentModePrivileged();
  if ((bVar8) && (uVar4 = getBasePriority(), uVar4 == 0 || 0x60 < uVar4)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  if (*param_1 == 0) {
    uVar4 = param_1[10];
    iVar6 = param_1[0xb];
    uVar2 = iVar6 + (uint)(0xfffffffe < uVar4);
    bVar8 = 1 < uVar4 + 1;
    iVar3 = uVar2 - !bVar8;
    if (uVar2 != 0 || uVar2 < bVar8) {
      if (iVar6 < (int)(uint)(uVar4 == 0)) {
        uVar4 = 1;
        iVar6 = 0;
      }
      uVar2 = uVar4 - 1;
      iVar6 = iVar6 + -1 + (uint)(uVar4 != 0);
      uVar9 = thunk_FUN_0e07e888();
      uVar4 = (uint)uVar9 + 1;
      if ((int)(iVar6 + (int)((ulonglong)uVar9 >> 0x20) + (uint)(0xfffffffe < (uint)uVar9) +
                        (uint)CARRY4(uVar4,uVar2)) < (int)(uint)(uVar4 + uVar2 == 0)) {
        iVar3 = -2;
        iVar6 = -1;
      }
      else {
        uVar9 = thunk_FUN_0e07e888();
        uVar4 = (uint)uVar9 + 1;
        iVar1 = uVar4 + uVar2;
        iVar3 = -2 - iVar1;
        iVar6 = (-1 - (iVar6 + (int)((ulonglong)uVar9 >> 0x20) + (uint)(0xfffffffe < (uint)uVar9) +
                               (uint)CARRY4(uVar4,uVar2))) - (uint)(iVar1 == -1);
      }
      FUN_0e07e6a8(param_1,DAT_0e07e994,iVar3,iVar6);
      iVar3 = extraout_r1;
    }
    param_1[0xc] = param_1[0xc] + 1;
    if (param_1[8] != 0) {
      bVar8 = (bool)isCurrentModePrivileged();
      if (bVar8) {
        setBasePriority(uVar7);
      }
      InstructionSynchronizationBarrier(0xf);
      (*(code *)param_1[8])(param_1,iVar3);
      uVar7 = 0;
      bVar8 = (bool)isCurrentModePrivileged();
      if (bVar8) {
        uVar7 = getBasePriority();
      }
      bVar8 = (bool)isCurrentModePrivileged();
      if ((bVar8) && (uVar4 = getBasePriority(), uVar4 == 0 || 0x60 < uVar4)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
    }
    piVar5 = (int *)param_1[6];
    if ((piVar5 != param_1 + 6) && (piVar5 != (int *)0x0)) {
      FUN_0e085af0(piVar5);
      piVar5[0x22] = 0;
      bVar8 = (bool)isCurrentModePrivileged();
      if (bVar8) {
        setBasePriority(uVar7);
      }
      InstructionSynchronizationBarrier(0xf);
      FUN_0e085ad2(piVar5);
      return;
    }
  }
  bVar8 = (bool)isCurrentModePrivileged();
  if (bVar8) {
    setBasePriority(uVar7);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

