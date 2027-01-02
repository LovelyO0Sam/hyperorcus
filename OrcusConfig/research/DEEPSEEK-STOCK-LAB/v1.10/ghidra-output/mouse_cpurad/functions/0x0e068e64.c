
undefined4 FUN_0e068e64(uint param_1)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  
  if (param_1 < 3) {
    uVar3 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar3 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    FUN_0e07ffb0(DAT_0e068eb4 + param_1 * 0x1c);
    *(int *)(DAT_0e068eb8 + param_1 * 4) = *(int *)(DAT_0e068eb8 + param_1 * 4) + 1;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar3);
    }
    InstructionSynchronizationBarrier(0xf);
    if (*(byte *)(DAT_0e068ebc + 4) == param_1) {
      FUN_0e068c18();
    }
    uVar3 = 1;
  }
  else {
    uVar3 = 0;
  }
  return uVar3;
}

