
int FUN_0e0c1696(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  short sVar6;
  ushort uVar7;
  undefined4 unaff_r4;
  undefined4 unaff_lr;
  
  iVar3 = FUN_0e0c166e();
  if (iVar3 == 0) {
    return -0x16;
  }
  iVar4 = FUN_0e0bda38(iVar3,param_3);
  if (iVar4 != -0x78) {
    return iVar4;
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
  uVar7 = *(ushort *)(iVar3 + 0x18) & 7;
  if (uVar7 == 2) {
    sVar6 = *(short *)(iVar3 + 0x1a) + -1;
    *(short *)(iVar3 + 0x1a) = sVar6;
    iVar4 = 2;
    if (sVar6 == 0) {
      FUN_0e0b4aa0(iVar3,2,uVar5,0,unaff_r4,unaff_lr);
      return 2;
    }
  }
  else if (uVar7 == 1) {
    iVar4 = -5;
  }
  else {
    iVar4 = -0x86;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  return iVar4;
}

