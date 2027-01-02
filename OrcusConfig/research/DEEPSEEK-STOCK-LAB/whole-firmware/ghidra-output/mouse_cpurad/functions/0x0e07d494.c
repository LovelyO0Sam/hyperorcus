
undefined4 FUN_0e07d494(int *param_1,undefined4 param_2,int param_3,int param_4)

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
  if (param_1[8] == 0) {
    if (param_3 != 0 || param_4 != 0) {
      *(undefined4 *)(*(int *)(DAT_0e07d558 + 8) + 0x10) = param_2;
      uVar6 = FUN_0e07df70(param_1 + 2,uVar6,param_1,param_4,param_3,param_4,param_3);
      return uVar6;
    }
    uVar3 = 0xffffffdd;
  }
  else {
    FUN_0e0885fc(param_2,param_1[6],param_1[2],param_4,param_1,param_2);
    iVar4 = param_1[6];
    piVar5 = (int *)*param_1;
    param_1[6] = iVar4 + param_1[2];
    if (iVar4 + param_1[2] == param_1[5]) {
      param_1[6] = param_1[4];
    }
    param_1[8] = param_1[8] + -1;
    if (param_1 == piVar5) {
      uVar3 = 0;
    }
    else {
      uVar3 = 0;
      if (piVar5 != (int *)0x0) {
        FUN_0e0855e2(piVar5);
        FUN_0e085c28(piVar5 + 6);
        FUN_0e0885fc(param_1[7],piVar5[4],param_1[2]);
        iVar4 = param_1[7];
        param_1[7] = iVar4 + param_1[2];
        if (iVar4 + param_1[2] == param_1[5]) {
          param_1[7] = param_1[4];
        }
        param_1[8] = param_1[8] + 1;
        piVar5[0x22] = 0;
        FUN_0e085a66(piVar5);
        FUN_0e07e098(param_1 + 2,uVar6);
        return 0;
      }
    }
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  return uVar3;
}

