
int * FUN_0e07ea88(uint param_1)

{
  bool bVar1;
  uint uVar2;
  code *pcVar3;
  int iVar4;
  int *piVar5;
  undefined4 unaff_r4;
  undefined4 unaff_r5;
  undefined4 uVar6;
  undefined4 unaff_r6;
  undefined4 unaff_lr;
  
  pcVar3 = DAT_0e07ea94;
  iVar4 = FUN_0e0859e0();
  if (iVar4 == 0) {
    iVar4 = *(int *)(*(int *)(DAT_0e07ea60 + 8) + 0x7c);
    if (iVar4 == 0) {
      return (int *)0x0;
    }
  }
  else {
    iVar4 = DAT_0e07ea64;
  }
  if (param_1 < 0xfffffffc) {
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
    piVar5 = (int *)(*pcVar3)(iVar4,4,param_1 + 4,pcVar3,unaff_r4,unaff_r5,unaff_r6,unaff_lr);
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar6);
    }
    InstructionSynchronizationBarrier(0xf);
    if (piVar5 != (int *)0x0) {
      *piVar5 = iVar4;
      return piVar5 + 1;
    }
  }
  return (int *)0x0;
}

