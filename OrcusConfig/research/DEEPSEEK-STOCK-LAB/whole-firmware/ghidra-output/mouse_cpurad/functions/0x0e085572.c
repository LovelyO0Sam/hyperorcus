
void FUN_0e085572(int *param_1,int *param_2)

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
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  if (((param_1[3] == 0) && (piVar5 = (int *)*param_1, param_1 != piVar5)) && (piVar5 != (int *)0x0)
     ) {
    iVar4 = *piVar5;
    piVar3 = (int *)piVar5[1];
    *piVar3 = iVar4;
    *(int **)(iVar4 + 4) = piVar3;
    *piVar5 = 0;
    piVar5[1] = 0;
    *(byte *)((int)piVar5 + 0xd) = *(byte *)((int)piVar5 + 0xd) & 0xfd;
    piVar5[2] = 0;
    FUN_0e085c28(piVar5 + 6);
    piVar5[0x22] = 0;
    piVar5[4] = (int)param_2;
    FUN_0e085a66(piVar5);
    FUN_0e07e098(param_1 + 2,uVar6);
    return;
  }
  *param_2 = param_1[3];
  param_1[3] = (int)param_2;
  param_1[6] = param_1[6] + -1;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

