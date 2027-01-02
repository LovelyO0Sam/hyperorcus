
void FUN_0e085ef8(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  undefined4 extraout_r2;
  undefined4 uVar5;
  
  if (param_1 == 0) {
    return;
  }
  iVar4 = *(int *)(param_1 + -4);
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
  FUN_0e080844(iVar4,param_1 + -4);
  iVar3 = FUN_0e085b9c(iVar4 + 0xc);
  if (iVar3 != 0) {
    FUN_0e07e0d0(iVar4 + 0x14,uVar5,extraout_r2,param_4);
    return;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

