
void FUN_0e07d83c(int *param_1)

{
  uint uVar1;
  int *piVar2;
  bool bVar3;
  int iVar4;
  int *piVar5;
  undefined4 uVar6;
  
  uVar6 = 0;
  bVar3 = (bool)isCurrentModePrivileged();
  if (bVar3) {
    uVar6 = getBasePriority();
  }
  bVar3 = (bool)isCurrentModePrivileged();
  if ((bVar3) && (uVar1 = getBasePriority(), uVar1 == 0 || 0x60 < uVar1)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  bVar3 = false;
  while ((piVar5 = (int *)*param_1, param_1 != piVar5 && (piVar5 != (int *)0x0))) {
    iVar4 = *piVar5;
    piVar2 = (int *)piVar5[1];
    *piVar2 = iVar4;
    *(int **)(iVar4 + 4) = piVar2;
    *piVar5 = 0;
    piVar5[1] = 0;
    *(byte *)((int)piVar5 + 0xd) = *(byte *)((int)piVar5 + 0xd) & 0xfd;
    piVar5[2] = 0;
    FUN_0e085c94(piVar5 + 6);
    piVar5[0x22] = -0xb;
    FUN_0e085ad2(piVar5);
    bVar3 = true;
  }
  param_1[2] = 0;
  if (bVar3) {
    FUN_0e07e0d0(DAT_0e07d8ac,uVar6);
    return;
  }
  bVar3 = (bool)isCurrentModePrivileged();
  if (bVar3) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

