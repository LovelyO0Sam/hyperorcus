
void FUN_0e084cd4(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  uint uVar5;
  int iVar6;
  
  iVar3 = *(int *)(param_1 + 0x10);
  iVar6 = **(int **)(param_1 + 4);
  if ((*(int *)(iVar6 + 0x304) << 5 < 0) && (*(int *)(iVar6 + 0x168) != 0)) {
    uVar4 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar4 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar5 = getBasePriority(), uVar5 == 0 || 0x60 < uVar5)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    if (*(int *)(iVar6 + 0x168) != 0) {
      *(undefined4 *)(iVar6 + 0x168) = 0;
      *(undefined4 *)(iVar6 + 0x54) = 1;
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar4);
    }
    InstructionSynchronizationBarrier(0xf);
  }
  if (*(int *)(iVar6 + 0x130) != 0) {
    uVar4 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar4 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar5 = getBasePriority(), uVar5 == 0 || 0x60 < uVar5)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    uVar5 = *(uint *)(iVar3 + 4);
    iVar2 = uVar5 << 0x1c;
    if (iVar2 < 0) {
      *(uint *)(iVar3 + 4) = uVar5 & 0xfffffff7;
      FUN_0e0812d0(param_1,iVar2,0,0,param_4);
    }
    *(undefined4 *)(iVar6 + 0x308) = 0x1000;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar4);
    }
    InstructionSynchronizationBarrier(0xf);
  }
  return;
}

