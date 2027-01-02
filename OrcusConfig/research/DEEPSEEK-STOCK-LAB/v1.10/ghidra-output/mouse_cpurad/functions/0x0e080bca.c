
undefined4 FUN_0e080bca(int param_1)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  short sVar5;
  ushort uVar6;
  
  uVar4 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar4 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  uVar6 = *(ushort *)(param_1 + 0x18) & 7;
  if (uVar6 == 2) {
    sVar5 = *(short *)(param_1 + 0x1a) + -1;
    *(short *)(param_1 + 0x1a) = sVar5;
    uVar3 = 2;
    if (sVar5 == 0) {
      FUN_0e07477c(param_1,2,uVar4);
      return 2;
    }
  }
  else if (uVar6 == 1) {
    uVar3 = 0xfffffffb;
  }
  else {
    uVar3 = 0xffffff7a;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar4);
  }
  InstructionSynchronizationBarrier(0xf);
  return uVar3;
}

