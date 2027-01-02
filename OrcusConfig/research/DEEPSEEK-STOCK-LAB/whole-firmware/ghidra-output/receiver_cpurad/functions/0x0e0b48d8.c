
undefined4 FUN_0e0b48d8(void)

{
  short sVar1;
  bool bVar2;
  uint uVar3;
  short *psVar4;
  int iVar5;
  undefined4 uVar6;
  
  iVar5 = DAT_0e0b4910;
  psVar4 = DAT_0e0b490c;
  uVar6 = 0;
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    uVar6 = getBasePriority();
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if ((bVar2) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  sVar1 = *DAT_0e0b490c;
  if (sVar1 == 0) {
    *(undefined4 *)(DAT_0e0b4910 + 0x40) = 1;
    *(undefined4 *)(iVar5 + 0x20040) = 1;
  }
  *psVar4 = sVar1 + 1;
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  return 0;
}

