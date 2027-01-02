
undefined4 FUN_0e07d594(int *param_1,undefined4 param_2,int param_3,int param_4)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  int extraout_r3;
  int *piVar5;
  undefined4 uVar6;
  
  iVar3 = DAT_0e07d67c;
  uVar6 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar6 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  if (param_1[3] == 0) {
    iVar4 = (int)*(char *)(*(int *)(DAT_0e07d67c + 8) + 0xe);
LAB_0e07d5d8:
    param_1[3] = param_1[3] + 1;
    iVar3 = *(int *)(iVar3 + 8);
    param_1[4] = iVar4;
    param_1[2] = iVar3;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar6);
    }
    InstructionSynchronizationBarrier(0xf);
    return 0;
  }
  if (param_1[2] == *(int *)(DAT_0e07d67c + 8)) {
    iVar4 = param_1[4];
    goto LAB_0e07d5d8;
  }
  if (param_3 == 0 && param_4 == 0) {
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar6);
    }
    InstructionSynchronizationBarrier(0xf);
    return 0xfffffff0;
  }
  iVar3 = (int)*(char *)(*(int *)(DAT_0e07d67c + 8) + 0xe);
  iVar4 = (int)*(char *)(param_1[2] + 0xe);
  if (iVar4 <= iVar3) {
    iVar3 = iVar4;
  }
  if (iVar3 < -0x7f) {
    iVar3 = -0x7f;
  }
  if (iVar3 < iVar4) {
    iVar3 = FUN_0e08570c();
    iVar4 = extraout_r3;
  }
  else {
    iVar3 = 0;
  }
  iVar4 = FUN_0e07dfa8(DAT_0e07d680,uVar6,param_1,iVar4,param_3,param_4);
  if (iVar4 == 0) {
    return 0;
  }
  uVar6 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar6 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  if (param_1[2] != 0) {
    piVar5 = (int *)*param_1;
    iVar4 = param_1[4];
    if ((param_1 != piVar5) && (piVar5 != (int *)0x0)) {
      if (*(char *)((int)piVar5 + 0xe) <= iVar4) {
        iVar4 = (int)*(char *)((int)piVar5 + 0xe);
      }
      if (iVar4 < -0x7f) {
        iVar4 = -0x7f;
      }
    }
    iVar4 = FUN_0e08570c(param_1[2],iVar4);
    if (iVar4 != 0) goto LAB_0e07d65c;
  }
  if (iVar3 == 0) {
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar6);
    }
    InstructionSynchronizationBarrier(0xf);
    return 0xfffffff5;
  }
LAB_0e07d65c:
  FUN_0e07e0d0(DAT_0e07d680,uVar6);
  return 0xfffffff5;
}

