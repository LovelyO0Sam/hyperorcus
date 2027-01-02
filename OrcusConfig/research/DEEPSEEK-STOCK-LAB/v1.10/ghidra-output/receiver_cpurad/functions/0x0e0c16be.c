
undefined4 FUN_0e0c16be(void)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  short sVar6;
  ushort uVar7;
  
  iVar4 = FUN_0e0c166e();
  if (iVar4 == 0) {
    return 0xffffffea;
  }
  uVar5 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar5 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  uVar7 = *(ushort *)(iVar4 + 0x18) & 7;
  if (uVar7 == 2) {
    sVar6 = *(short *)(iVar4 + 0x1a) + -1;
    *(short *)(iVar4 + 0x1a) = sVar6;
    uVar3 = 2;
    if (sVar6 == 0) {
      FUN_0e0b4aa0(iVar4,2,uVar5);
      return 2;
    }
  }
  else if (uVar7 == 1) {
    uVar3 = 0xfffffffb;
  }
  else {
    uVar3 = 0xffffff7a;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  return uVar3;
}

