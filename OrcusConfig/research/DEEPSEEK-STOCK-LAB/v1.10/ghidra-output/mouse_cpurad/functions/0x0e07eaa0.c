
undefined4 * FUN_0e07eaa0(uint param_1)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  undefined4 *puVar4;
  undefined4 uVar5;
  
  uVar3 = DAT_0e07eab0;
  if (param_1 < 0xfffffffc) {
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
    puVar4 = (undefined4 *)(*DAT_0e07eaac)(DAT_0e07eab0,4,param_1 + 4);
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar5);
    }
    InstructionSynchronizationBarrier(0xf);
    if (puVar4 != (undefined4 *)0x0) {
      *puVar4 = uVar3;
      return puVar4 + 1;
    }
  }
  return (undefined4 *)0x0;
}

