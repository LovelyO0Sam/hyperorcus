
int FUN_0e07c36c(int param_1,int param_2,uint param_3)

{
  uint uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  bool bVar5;
  
  if (param_1 == param_2) {
    iVar2 = FUN_0e07c0b4(*(undefined4 *)(param_1 + 4),param_3);
    bVar5 = iVar2 == DAT_0e07c414;
  }
  else {
    uVar4 = 0;
    bVar5 = (bool)isCurrentModePrivileged();
    if (bVar5) {
      uVar4 = getBasePriority();
    }
    bVar5 = (bool)isCurrentModePrivileged();
    if ((bVar5) && (uVar1 = getBasePriority(), uVar1 == 0 || 0x60 < uVar1)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    iVar2 = FUN_0e07c0b4(*(undefined4 *)(param_1 + 4),param_3);
    iVar3 = DAT_0e07c414;
    if ((iVar2 != DAT_0e07c414) ||
       (iVar2 = FUN_0e07c0b4(*(undefined4 *)(param_2 + 4),param_3), iVar2 != iVar3)) {
      bVar5 = (bool)isCurrentModePrivileged();
      if (bVar5) {
        setBasePriority(uVar4);
      }
      InstructionSynchronizationBarrier(0xf);
      return iVar2;
    }
    iVar2 = FUN_0e0851ec(param_1,param_2);
    if (iVar2 == 0) {
      bVar5 = (bool)isCurrentModePrivileged();
      if (bVar5) {
        setBasePriority(uVar4);
      }
      InstructionSynchronizationBarrier(0xf);
      goto LAB_0e07c3d2;
    }
    iVar2 = FUN_0e07c8d4();
    iVar2 = FUN_0e07c0b4(*(undefined4 *)(iVar2 + 4),param_3);
    bVar5 = (bool)isCurrentModePrivileged();
    if (bVar5) {
      setBasePriority(uVar4);
    }
    InstructionSynchronizationBarrier(0xf);
    bVar5 = iVar2 == iVar3;
  }
  if (!bVar5) {
    return iVar2;
  }
LAB_0e07c3d2:
  iVar3 = FUN_0e08526a(param_1);
  if ((iVar3 == 3) && (param_1 != param_2)) {
    *(undefined4 *)(*(int *)(param_1 + 0x10) + (param_3 & 0x3f) * 4 + 0x80) = 0;
    *(undefined4 *)(*(int *)(param_2 + 0x10) + param_3 * 4 + 0x180) = 0;
  }
  return DAT_0e07c414;
}

