
void FUN_0e085db4(int param_1)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined4 uVar4;
  
  iVar3 = FUN_0e085c94();
  if (iVar3 == 0) {
    if (*(code **)(param_1 + 0x24) != (code *)0x0) {
      (**(code **)(param_1 + 0x24))(param_1);
    }
    iVar3 = FUN_0e085b60(param_1 + 0x18);
    if (iVar3 != 0) {
      FUN_0e085ad2();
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
      FUN_0e07e130(uVar4);
      return;
    }
  }
  return;
}

