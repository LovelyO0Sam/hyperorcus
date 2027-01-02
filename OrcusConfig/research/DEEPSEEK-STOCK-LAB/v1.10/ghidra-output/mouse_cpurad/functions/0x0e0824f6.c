
void FUN_0e0824f6(int param_1,undefined1 param_2,undefined4 param_3)

{
  bool bVar1;
  uint uVar2;
  undefined4 *puVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 *puVar6;
  undefined4 *local_14 [2];
  undefined4 in_stack_fffffff8;
  
  if (*(int *)(param_1 + 0x1c) == 0) {
    return;
  }
  iVar4 = FUN_0e07d384(DAT_0e0776a4,local_14,0,0);
  if (iVar4 == 0) {
    local_14[0][1] = param_1;
    local_14[0][2] = CONCAT31((int3)((uint)in_stack_fffffff8 >> 8),param_2);
    local_14[0][3] = param_3;
    uVar5 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar5 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    *local_14[0] = 0;
    puVar3 = DAT_0e0776a8;
    puVar6 = (undefined4 *)DAT_0e0776a8[1];
    if (puVar6 == (undefined4 *)0x0) {
      *DAT_0e0776a8 = local_14[0];
      puVar3[1] = local_14[0];
    }
    else {
      *puVar6 = local_14[0];
      puVar3[1] = local_14[0];
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar5);
    }
    InstructionSynchronizationBarrier(0xf);
    FUN_0e07db94(DAT_0e0776ac,puVar6,0,0);
  }
  return;
}

