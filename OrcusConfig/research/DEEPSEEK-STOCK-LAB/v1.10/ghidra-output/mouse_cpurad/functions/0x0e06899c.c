
undefined1 FUN_0e06899c(uint param_1)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  
  if (2 < param_1) {
    return 0;
  }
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
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar3);
  }
  InstructionSynchronizationBarrier(0xf);
  return *(undefined1 *)(DAT_0e0689c4 + param_1 * 0x1c);
}

