
undefined4 FUN_0e085af4(int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  int *piVar3;
  uint uVar4;
  longlong lVar5;
  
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
  piVar3 = (int *)*param_1;
  if (param_1 == piVar3) {
    lVar5 = (ulonglong)uVar4 << 0x20;
  }
  else {
    lVar5 = (ulonglong)uVar4 << 0x20;
    if (piVar3 != (int *)0x0) {
      lVar5 = FUN_0e085a02(piVar3,uVar4,0x60,param_1,param_4);
    }
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority((int)((ulonglong)lVar5 >> 0x20));
  }
  InstructionSynchronizationBarrier(0xf);
  return (int)lVar5;
}

