
int FUN_0e0c17a8(int param_1,int param_2,undefined4 param_3)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined4 uVar4;
  short sVar5;
  ushort uVar6;
  undefined4 unaff_r4;
  int iVar7;
  undefined4 unaff_lr;
  
  iVar7 = *(int *)(param_1 + 0x10);
  if ((param_2 != 0) && (iVar3 = FUN_0e0c173e(*(undefined4 *)(param_1 + 4)), iVar3 == 0)) {
    return -0x16;
  }
  iVar3 = FUN_0e0bda38(iVar7,param_3);
  if (iVar3 != -0x78) {
    return iVar3;
  }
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
  uVar6 = *(ushort *)(iVar7 + 0x18) & 7;
  if (uVar6 == 2) {
    sVar5 = *(short *)(iVar7 + 0x1a) + -1;
    *(short *)(iVar7 + 0x1a) = sVar5;
    iVar3 = 2;
    if (sVar5 == 0) {
      FUN_0e0b4aa0(iVar7,2,uVar4,0,unaff_r4,unaff_lr);
      return 2;
    }
  }
  else if (uVar6 == 1) {
    iVar3 = -5;
  }
  else {
    iVar3 = -0x86;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar4);
  }
  InstructionSynchronizationBarrier(0xf);
  return iVar3;
}

