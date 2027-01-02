
void FUN_0e0b27f8(void)

{
  byte bVar1;
  bool bVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  uint uVar6;
  int *piVar7;
  undefined4 uVar8;
  
  FUN_0e0bcf8a();
  FUN_0e0b27a4();
  FUN_0e0b2774();
  uVar8 = DAT_0e0b2874;
  FUN_0e0bbbe0(DAT_0e0b2874,DAT_0e0b287c,0x400,DAT_0e0b2878,0,0,0,0xfffffff3,0);
  FUN_0e0c236c(uVar8,DAT_0e0b2880);
  FUN_0e0bc2ac(uVar8);
  iVar3 = DAT_0e0b2884;
  FUN_0e0bbbe0(DAT_0e0b2884,DAT_0e0b288c,0x400,DAT_0e0b2888,0,0,0,3,0);
  FUN_0e0c236c(iVar3,DAT_0e0b2890);
  iVar4 = DAT_0e0bbef8;
  iVar5 = *(int *)(DAT_0e0bbef8 + 8);
  if (iVar5 == iVar3) {
    uVar6 = 0;
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      uVar6 = getCurrentExceptionNumber();
      uVar6 = uVar6 & 0x1ff;
    }
    if (uVar6 == 0) {
      uVar8 = 0;
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        uVar8 = getBasePriority();
      }
      bVar2 = (bool)isCurrentModePrivileged();
      if ((bVar2) && (uVar6 = getBasePriority(), uVar6 == 0 || 0x60 < uVar6)) {
        setBasePriority(0x60);
      }
      InstructionSynchronizationBarrier(0xf);
      *(byte *)(iVar5 + 0xd) = *(byte *)(iVar5 + 0xd) & 0x7f | 0x10;
      FUN_0e0c2372();
      piVar7 = *(int **)(iVar4 + 0x18);
      if ((piVar7 == (int *)(iVar4 + 0x18)) || (piVar7 == (int *)0x0)) {
        piVar7 = *(int **)(iVar4 + 0xc);
      }
      if (piVar7 != (int *)*(int *)(iVar4 + 8)) {
        FUN_0e0bc4b8(piVar7);
      }
      *(int **)(iVar4 + 0x14) = piVar7;
      goto LAB_0e0bbe5e;
    }
  }
  uVar8 = 0;
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    uVar8 = getBasePriority();
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if ((bVar2) && (uVar6 = getBasePriority(), uVar6 == 0 || 0x60 < uVar6)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  bVar1 = *(byte *)(iVar3 + 0xd);
  if (-1 < (int)((uint)bVar1 << 0x1b)) {
    if ((char)bVar1 < '\0') {
      *(byte *)(iVar3 + 0xd) = bVar1 & 0x7f | 0x10;
      FUN_0e0c2372(iVar3);
    }
    else {
      *(byte *)(iVar3 + 0xd) = bVar1 | 0x10;
    }
    iVar5 = *(int *)(iVar4 + 0x18);
    if ((iVar5 == DAT_0e0bbefc) || (iVar5 == 0)) {
      iVar5 = *(int *)(iVar4 + 0xc);
    }
    if (*(int *)(iVar4 + 8) != iVar5) {
      FUN_0e0bc4b8(iVar5);
    }
    *(int *)(iVar4 + 0x14) = iVar5;
    if (iVar3 == *(int *)(iVar4 + 8)) {
      uVar6 = 0;
      bVar2 = (bool)isCurrentModePrivileged();
      if (bVar2) {
        uVar6 = getCurrentExceptionNumber();
        uVar6 = uVar6 & 0x1ff;
      }
      if (uVar6 == 0) {
        if ((int)((uint)*(byte *)(iVar3 + 0xc) << 0x1f) < 0) {
          bVar2 = (bool)isCurrentModePrivileged();
          if (bVar2) {
            setBasePriority(uVar8);
          }
          InstructionSynchronizationBarrier(0xf);
          bVar2 = (bool)isCurrentModePrivileged();
          if (bVar2) {
            setBasePriority(0);
          }
          InstructionSynchronizationBarrier(0xf);
          software_interrupt(2);
          uVar8 = 0;
          bVar2 = (bool)isCurrentModePrivileged();
          if (bVar2) {
            uVar8 = getBasePriority();
          }
          bVar2 = (bool)isCurrentModePrivileged();
          if ((bVar2) && (uVar6 = getBasePriority(), uVar6 == 0 || 0x60 < uVar6)) {
            setBasePriority(0x60);
          }
          InstructionSynchronizationBarrier(0xf);
        }
LAB_0e0bbe5e:
        FUN_0e0bbc58(uVar8);
        return;
      }
    }
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setBasePriority(uVar8);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

