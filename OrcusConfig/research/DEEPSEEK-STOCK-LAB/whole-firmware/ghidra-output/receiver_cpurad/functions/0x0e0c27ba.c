
undefined4 * FUN_0e0c27ba(undefined4 param_1,uint param_2,uint param_3,code *param_4)

{
  bool bVar1;
  uint uVar2;
  undefined4 *puVar3;
  undefined4 uVar4;
  
  if (param_3 < 0xfffffffc) {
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
    puVar3 = (undefined4 *)(*param_4)(param_1,param_2 | 4,param_3 + 4);
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar4);
    }
    InstructionSynchronizationBarrier(0xf);
    if (puVar3 != (undefined4 *)0x0) {
      *puVar3 = param_1;
      return puVar3 + 1;
    }
  }
  return (undefined4 *)0x0;
}

