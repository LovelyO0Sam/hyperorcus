
void FUN_0e082796(int param_1,undefined4 param_2)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  undefined4 extraout_r2;
  int iVar5;
  undefined4 uVar6;
  
  iVar3 = FUN_0e075e6c(*(undefined1 *)(param_1 + 10));
  iVar5 = *(int *)(iVar3 + 0x1c);
  iVar3 = *(int *)(iVar5 + 4);
  uVar6 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar6 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e080844(iVar3,param_2);
  iVar4 = FUN_0e085b9c(iVar3 + 0xc);
  if (iVar4 != 0) {
    FUN_0e07e0d0(iVar3 + 0x14,uVar6,extraout_r2,iVar5);
    return;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

