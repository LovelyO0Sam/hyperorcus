
undefined4 thunk_FUN_0e03facc(int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  int *piVar4;
  int iVar5;
  int *piVar6;
  
  if (param_1[2] == 0) {
    uVar3 = 0xffffffea;
  }
  else if (param_1[2] == *(int *)(DAT_0e03fb64 + 8)) {
    if ((uint)param_1[3] < 2) {
      uVar3 = 0;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        uVar3 = getBasePriority();
      }
      bVar1 = (bool)isCurrentModePrivileged();
      if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x20 < uVar2)) {
        setBasePriority(0x20);
      }
      InstructionSynchronizationBarrier(0xf);
      FUN_0e042af8(param_1[2],param_1[4],*(int *)(DAT_0e03fb64 + 8),0x20,param_4);
      piVar6 = (int *)*param_1;
      if ((param_1 == piVar6) || (piVar6 == (int *)0x0)) {
        param_1[2] = 0;
        param_1[3] = 0;
        bVar1 = (bool)isCurrentModePrivileged();
        if (bVar1) {
          setBasePriority(uVar3);
        }
        InstructionSynchronizationBarrier(0xf);
      }
      else {
        iVar5 = *piVar6;
        piVar4 = (int *)piVar6[1];
        *piVar4 = iVar5;
        *(int **)(iVar5 + 4) = piVar4;
        *piVar6 = 0;
        piVar6[1] = 0;
        *(byte *)((int)piVar6 + 0xd) = *(byte *)((int)piVar6 + 0xd) & 0xfd;
        piVar6[2] = 0;
        FUN_0e042e64(piVar6 + 6);
        param_1[2] = (int)piVar6;
        param_1[4] = (int)*(char *)((int)piVar6 + 0xe);
        piVar6[0x22] = 0;
        FUN_0e042cd8(piVar6);
        FUN_0e040370(DAT_0e03fb68,uVar3);
      }
    }
    else {
      param_1[3] = param_1[3] - 1;
    }
    uVar3 = 0;
  }
  else {
    uVar3 = 0xffffffff;
  }
  return uVar3;
}

