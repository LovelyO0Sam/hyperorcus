
undefined4 FUN_0e085bdc(int *param_1,undefined4 param_2,undefined4 param_3)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  int *piVar4;
  undefined4 uVar5;
  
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
  piVar4 = (int *)*param_1;
  if (param_1 == piVar4) {
    uVar3 = 0;
  }
  else if (piVar4 == (int *)0x0) {
    uVar3 = 0;
  }
  else {
    piVar4[0x22] = param_2;
    piVar4[4] = param_3;
    FUN_0e085a6e(piVar4);
    FUN_0e085c94(piVar4 + 6);
    FUN_0e07dd34(piVar4);
    uVar3 = 1;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  return uVar3;
}

