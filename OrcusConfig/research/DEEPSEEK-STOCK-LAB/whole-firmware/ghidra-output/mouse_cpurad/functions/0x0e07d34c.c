
int FUN_0e07d34c(int param_1,undefined4 *param_2,int param_3,int param_4)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 *puVar5;
  
  uVar4 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar4 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  puVar5 = *(undefined4 **)(param_1 + 0xc);
  if (puVar5 == (undefined4 *)0x0) {
    if (param_3 != 0 || param_4 != 0) {
      iVar3 = FUN_0e07df70(param_1 + 8,uVar4,param_1,param_4,param_3,param_4);
      if (iVar3 == 0) {
        *param_2 = *(undefined4 *)(*(int *)(DAT_0e07d3a4 + 8) + 0x10);
        return 0;
      }
      return iVar3;
    }
    iVar3 = -0xc;
    *param_2 = 0;
  }
  else {
    *param_2 = puVar5;
    *(undefined4 *)(param_1 + 0xc) = *puVar5;
    *(int *)(param_1 + 0x18) = *(int *)(param_1 + 0x18) + 1;
    iVar3 = 0;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar4);
  }
  InstructionSynchronizationBarrier(0xf);
  return iVar3;
}

