
undefined4 thunk_FUN_0e07d3e0(int *param_1,undefined4 param_2,int param_3,int param_4)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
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
  if ((uint)param_1[8] < (uint)param_1[3]) {
    piVar5 = (int *)*param_1;
    if ((param_1 != piVar5) && (piVar5 != (int *)0x0)) {
      FUN_0e0855e2(piVar5);
      FUN_0e085c28(piVar5 + 6);
      FUN_0e0885fc(piVar5[4],param_2,param_1[2]);
      piVar5[0x22] = 0;
      FUN_0e085a66(piVar5);
      FUN_0e07e098(param_1 + 2,uVar6);
      return 0;
    }
    FUN_0e0885fc(param_1[7],param_2,param_1[2],param_4,param_1,param_2);
    uVar3 = 0;
    iVar4 = param_1[7];
    param_1[7] = iVar4 + param_1[2];
    if (iVar4 + param_1[2] == param_1[5]) {
      param_1[7] = param_1[4];
    }
    param_1[8] = param_1[8] + 1;
  }
  else {
    if (param_3 != 0 || param_4 != 0) {
      *(undefined4 *)(*(int *)(DAT_0e07d490 + 8) + 0x10) = param_2;
      uVar6 = FUN_0e07df70(param_1 + 2,uVar6,param_1,param_4,param_3,param_4);
      return uVar6;
    }
    uVar3 = 0xffffffdd;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  return uVar3;
}

