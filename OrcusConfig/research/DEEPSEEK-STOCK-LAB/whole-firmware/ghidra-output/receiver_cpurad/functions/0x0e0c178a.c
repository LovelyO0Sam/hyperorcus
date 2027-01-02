
undefined4 FUN_0e0c178a(int param_1,int param_2)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  short sVar6;
  ushort uVar7;
  undefined4 unaff_r4;
  int iVar8;
  undefined4 unaff_lr;
  
  iVar8 = *(int *)(param_1 + 0x10);
  if ((param_2 != 0) && (iVar4 = FUN_0e0c173e(*(undefined4 *)(param_1 + 4)), iVar4 == 0)) {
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
  uVar7 = *(ushort *)(iVar8 + 0x18) & 7;
  if (uVar7 == 2) {
    sVar6 = *(short *)(iVar8 + 0x1a) + -1;
    *(short *)(iVar8 + 0x1a) = sVar6;
    uVar3 = 2;
    if (sVar6 == 0) {
      FUN_0e0b4aa0(iVar8,2,uVar5,0,unaff_r4,unaff_lr);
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

