
int FUN_0e075754(int param_1)

{
  byte bVar1;
  byte bVar2;
  bool bVar3;
  int iVar4;
  int iVar5;
  uint uVar6;
  undefined4 uVar7;
  int iVar8;
  
  iVar8 = DAT_0e07577c;
  if (*(int *)(DAT_0e075778 + 8) == param_1) {
    uVar6 = 0;
    bVar3 = (bool)isCurrentModePrivileged();
    if (bVar3) {
      uVar6 = getCurrentExceptionNumber();
      uVar6 = uVar6 & 0x1ff;
    }
    if (uVar6 != 0) {
      *(uint *)(DAT_0e07577c + 4) = *(uint *)(DAT_0e07577c + 4) | 0x10000000;
      *(uint *)(iVar8 + 0x24) = *(uint *)(iVar8 + 0x24) & 0xffff7fff;
    }
  }
  bVar1 = *(byte *)(param_1 + 0xc);
  uVar7 = 0;
  bVar3 = (bool)isCurrentModePrivileged();
  if (bVar3) {
    uVar7 = getBasePriority();
  }
  bVar3 = (bool)isCurrentModePrivileged();
  if ((bVar3) && (uVar6 = getBasePriority(), uVar6 == 0 || 0x60 < uVar6)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  bVar2 = *(byte *)(param_1 + 0xd);
  if ((int)((uint)bVar2 << 0x1c) < 0) {
    bVar3 = (bool)isCurrentModePrivileged();
    if (bVar3) {
      setBasePriority(uVar7);
    }
    InstructionSynchronizationBarrier(0xf);
    return param_1;
  }
  if ((char)bVar2 < '\0') {
    *(byte *)(param_1 + 0xd) = bVar2 & 0x7f | 8;
    FUN_0e085a5e();
  }
  else {
    *(byte *)(param_1 + 0xd) = bVar2 | 8;
  }
  if (*(int *)(param_1 + 8) != 0) {
    FUN_0e085a6e(param_1);
  }
  iVar5 = FUN_0e085c94(param_1 + 0x18);
  iVar8 = *(int *)(param_1 + 0x58);
  iVar4 = DAT_0e07e4d4;
  while ((DAT_0e07e4d4 = iVar4, param_1 + 0x58 != iVar8 && (iVar8 != 0))) {
    FUN_0e085a6e(iVar8);
    FUN_0e085c94(iVar8 + 0x18);
    *(undefined4 *)(iVar8 + 0x88) = 0;
    iVar5 = FUN_0e07dd34(iVar8);
    iVar4 = DAT_0e07e4d4;
    iVar8 = *(int *)(param_1 + 0x58);
  }
  if (param_1 == *(int *)(iVar4 + 8)) {
    uVar6 = 0;
    bVar3 = (bool)isCurrentModePrivileged();
    if (bVar3) {
      uVar6 = getCurrentExceptionNumber();
      uVar6 = uVar6 & 0x1ff;
    }
    bVar3 = false;
    if (uVar6 != 0) {
      bVar3 = true;
    }
  }
  else {
    bVar3 = false;
  }
  iVar8 = *(int *)(iVar4 + 0x1c);
  if ((iVar8 == DAT_0e07e4d8) || (iVar8 == 0)) {
    iVar8 = *(int *)(iVar4 + 0xc);
  }
  if (*(int *)(iVar4 + 8) != iVar8) {
    iVar5 = FUN_0e07e560(iVar8);
  }
  *(int *)(iVar4 + 0x18) = iVar8;
  if (bVar3) {
    iVar5 = FUN_0e07dce0(DAT_0e07e4dc);
  }
  if (param_1 == *(int *)(iVar4 + 8)) {
    uVar6 = 0;
    bVar3 = (bool)isCurrentModePrivileged();
    if (bVar3) {
      uVar6 = getCurrentExceptionNumber();
      uVar6 = uVar6 & 0x1ff;
    }
    if (uVar6 == 0) {
      if ((int)((uint)*(byte *)(param_1 + 0xc) << 0x1f) < 0) {
        bVar3 = (bool)isCurrentModePrivileged();
        if (bVar3) {
          setBasePriority(uVar7);
        }
        InstructionSynchronizationBarrier(0xf);
        bVar3 = (bool)isCurrentModePrivileged();
        if (bVar3) {
          setBasePriority(0);
        }
        InstructionSynchronizationBarrier(0xf);
        software_interrupt(2);
        uVar7 = 0;
        bVar3 = (bool)isCurrentModePrivileged();
        if (bVar3) {
          uVar7 = getBasePriority();
        }
        bVar3 = (bool)isCurrentModePrivileged();
        if ((bVar3) && (uVar6 = getBasePriority(), uVar6 == 0 || 0x60 < uVar6)) {
          setBasePriority(0x60);
        }
        InstructionSynchronizationBarrier(0xf);
      }
      iVar5 = FUN_0e07dd00(uVar7);
      goto LAB_0e07e478;
    }
  }
  bVar3 = (bool)isCurrentModePrivileged();
  if (bVar3) {
    setBasePriority(uVar7);
  }
  InstructionSynchronizationBarrier(0xf);
LAB_0e07e478:
  if ((int)((uint)bVar1 << 0x1f) < 0) {
    bVar3 = (bool)isCurrentModePrivileged();
    if (bVar3) {
      setBasePriority(0);
    }
    InstructionSynchronizationBarrier(0xf);
    iVar5 = 4;
    software_interrupt(2);
  }
  return iVar5;
}

