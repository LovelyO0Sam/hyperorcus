
void FUN_0e07de80(int param_1)

{
  byte bVar1;
  bool bVar2;
  int iVar3;
  int iVar4;
  uint uVar5;
  int *piVar6;
  undefined4 uVar7;
  
  iVar3 = DAT_0e07df68;
  iVar4 = *(int *)(DAT_0e07df68 + 8);
  if (iVar4 == param_1) {
    uVar5 = 0;
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      uVar5 = getCurrentExceptionNumber();
      uVar5 = uVar5 & 0x1ff;
    }
    if (uVar5 == 0) {
      uVar7 = 0;
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        uVar7 = getBasePriority();
      }
      bVar2 = (bool)isCurrentModePrivileged();
      if ((bVar2) && (uVar5 = getBasePriority(), uVar5 == 0 || 0x60 < uVar5)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
      *(byte *)(iVar4 + 0xd) = *(byte *)(iVar4 + 0xd) & 0x7f | 0x10;
      FUN_0e0859f2();
      piVar6 = *(int **)(iVar3 + 0x1c);
      if ((piVar6 == (int *)(iVar3 + 0x1c)) || (piVar6 == (int *)0x0)) {
        piVar6 = *(int **)(iVar3 + 0xc);
      }
      if (piVar6 != (int *)*(int *)(iVar3 + 8)) {
        FUN_0e07e528(piVar6);
      }
      *(int **)(iVar3 + 0x18) = piVar6;
      goto LAB_0e07dece;
    }
  }
  uVar7 = 0;
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    uVar7 = getBasePriority();
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if ((bVar2) && (uVar5 = getBasePriority(), uVar5 == 0 || 0x60 < uVar5)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  bVar1 = *(byte *)(param_1 + 0xd);
  if (-1 < (int)((uint)bVar1 << 0x1b)) {
    if ((char)bVar1 < '\0') {
      *(byte *)(param_1 + 0xd) = bVar1 & 0x7f | 0x10;
      FUN_0e0859f2(param_1);
    }
    else {
      *(byte *)(param_1 + 0xd) = bVar1 | 0x10;
    }
    iVar4 = *(int *)(iVar3 + 0x1c);
    if ((iVar4 == DAT_0e07df6c) || (iVar4 == 0)) {
      iVar4 = *(int *)(iVar3 + 0xc);
    }
    if (*(int *)(iVar3 + 8) != iVar4) {
      FUN_0e07e528(iVar4);
    }
    *(int *)(iVar3 + 0x18) = iVar4;
    if (param_1 == *(int *)(iVar3 + 8)) {
      uVar5 = 0;
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        uVar5 = getCurrentExceptionNumber();
        uVar5 = uVar5 & 0x1ff;
      }
      if (uVar5 == 0) {
        if ((int)((uint)*(byte *)(param_1 + 0xc) << 0x1f) < 0) {
          bVar2 = (bool)isCurrentModePrivileged();
          if (bVar2) {
            setBasePriority(uVar7);
          }
          InstructionSynchronizationBarrier(0xf);
          bVar2 = (bool)isCurrentModePrivileged();
          if (bVar2) {
            setBasePriority(0);
          }
          InstructionSynchronizationBarrier(0xf);
          software_interrupt(2);
          uVar7 = 0;
          bVar2 = (bool)isCurrentModePrivileged();
          if (bVar2) {
            uVar7 = getBasePriority();
          }
          bVar2 = (bool)isCurrentModePrivileged();
          if ((bVar2) && (uVar5 = getBasePriority(), uVar5 == 0 || 0x60 < uVar5)) {
            setBasePriority(0x60);
          }
          InstructionSynchronizationBarrier(0xf);
        }
LAB_0e07dece:
        FUN_0e07dcc8(uVar7);
        return;
      }
    }
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setBasePriority(uVar7);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

