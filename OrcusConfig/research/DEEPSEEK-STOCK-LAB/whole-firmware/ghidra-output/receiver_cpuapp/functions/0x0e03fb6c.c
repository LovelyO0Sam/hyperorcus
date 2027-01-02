
void FUN_0e03fb6c(int *param_1)

{
  bool bVar1;
  uint uVar2;
  int *piVar3;
  int iVar4;
  int *piVar5;
  undefined4 uVar6;
  
  uVar6 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar6 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x20 < uVar2)) {
    setBasePriority(0x20);
  }
  InstructionSynchronizationBarrier(0xf);
  piVar5 = (int *)*param_1;
  if ((param_1 != piVar5) && (piVar5 != (int *)0x0)) {
    iVar4 = *piVar5;
    piVar3 = (int *)piVar5[1];
    *piVar3 = iVar4;
    *(int **)(iVar4 + 4) = piVar3;
    *piVar5 = 0;
    piVar5[1] = 0;
    *(byte *)((int)piVar5 + 0xd) = *(byte *)((int)piVar5 + 0xd) & 0xfd;
    piVar5[2] = 0;
    FUN_0e042e64(piVar5 + 6);
    piVar5[0x22] = 0;
    FUN_0e042cd8(piVar5);
    FUN_0e040370(DAT_0e03fbd0,uVar6);
    return;
  }
  iVar4 = param_1[2];
  if (param_1[3] != iVar4) {
    iVar4 = iVar4 + 1;
  }
  param_1[2] = iVar4;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

