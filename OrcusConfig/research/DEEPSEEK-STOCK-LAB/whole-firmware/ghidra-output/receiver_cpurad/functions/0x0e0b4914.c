
longlong FUN_0e0b4914(int param_1)

{
  short sVar1;
  uint uVar2;
  short *psVar3;
  uint uVar4;
  bool bVar5;
  
  psVar3 = DAT_0e0b4944;
  uVar4 = 0;
  bVar5 = (bool)isCurrentModePrivileged();
  if (bVar5) {
    uVar4 = getBasePriority();
  }
  bVar5 = (bool)isCurrentModePrivileged();
  if ((bVar5) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  sVar1 = *DAT_0e0b4944;
  bVar5 = sVar1 == 1;
  if (bVar5) {
    param_1 = DAT_0e0b4948;
  }
  if (bVar5) {
    *(undefined4 *)(param_1 + 0x44) = 1;
    param_1 = param_1 + 0x20000;
  }
  if (bVar5) {
    *(undefined4 *)(param_1 + 0x44) = 1;
  }
  *psVar3 = sVar1 + -1;
  bVar5 = (bool)isCurrentModePrivileged();
  if (bVar5) {
    setBasePriority(uVar4);
  }
  InstructionSynchronizationBarrier(0xf);
  return (ulonglong)uVar4 << 0x20;
}

