
void FUN_0e0b6f8c(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  bool bVar1;
  uint uVar2;
  undefined4 *puVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 *puVar6;
  undefined4 *local_14 [2];
  
  iVar4 = FUN_0e0bb314(DAT_0e0b6ff0,local_14,0,0);
  if (iVar4 == 0) {
    local_14[0][1] = param_1;
    local_14[0][2] = param_2;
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
    puVar3 = DAT_0e0b6ff4;
    puVar6 = (undefined4 *)DAT_0e0b6ff4[1];
    if (puVar6 == (undefined4 *)0x0) {
      *DAT_0e0b6ff4 = local_14[0];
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
    FUN_0e0bbaec(DAT_0e0b6ff8,puVar6,0,0);
  }
  return;
}

