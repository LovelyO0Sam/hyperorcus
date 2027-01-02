
undefined4 FUN_0e07d724(uint *param_1,undefined4 param_2,int param_3,int param_4)

{
  bool bVar1;
  undefined4 uVar2;
  int iVar3;
  uint *puVar4;
  uint uVar5;
  uint *puVar6;
  undefined4 uVar7;
  
  uVar7 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar7 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar5 = getBasePriority(), uVar5 == 0 || 0x60 < uVar5)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  puVar6 = (uint *)*param_1;
  if (puVar6 == (uint *)0x0) {
    uVar2 = 0;
    if (param_3 != 0 || param_4 != 0) {
      iVar3 = FUN_0e07dfa8(param_1 + 2,uVar7,param_1 + 2,param_4,param_3,param_4,param_3);
      if (iVar3 == 0) {
        return *(undefined4 *)(*(int *)(DAT_0e07d784 + 8) + 0x10);
      }
      return 0;
    }
  }
  else {
    puVar4 = (uint *)param_1[1];
    uVar5 = *puVar6 & 0xfffffffc;
    *param_1 = uVar5;
    if (puVar6 == puVar4) {
      param_1[1] = uVar5;
    }
    uVar2 = FUN_0e085814(puVar6,1,puVar4,uVar5,param_1,param_2);
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar7);
  }
  InstructionSynchronizationBarrier(0xf);
  return uVar2;
}

