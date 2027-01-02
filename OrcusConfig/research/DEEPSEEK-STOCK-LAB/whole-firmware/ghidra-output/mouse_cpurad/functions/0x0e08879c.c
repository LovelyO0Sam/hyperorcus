
undefined4 FUN_0e08879c(undefined4 param_1)

{
  bool bVar1;
  char cVar2;
  int iVar3;
  
  iVar3 = FUN_0e076444();
  if (iVar3 != 1) {
    return param_1;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setMainStackPointer(*DAT_0e0887e8);
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setProcessStackPointer(DAT_0e0887e8[1]);
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    enableIRQinterrupts((DAT_0e0887e8[2] & 1) == 1);
  }
  setMainStackPointerLimit(DAT_0e0887e8[6]);
  setProcStackPointerLimit(DAT_0e0887e8[7]);
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    enableFIQinterrupts((DAT_0e0887e8[4] & 1) == 1);
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(DAT_0e0887e8[5]);
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setThreadModePrivileged((DAT_0e0887e8[3] & 1) == 0);
    bVar1 = (bool)isThreadMode();
    if (bVar1) {
      cVar2 = isUsingMainStack();
      setStackMode(cVar2 == '\x01');
    }
  }
  InstructionSynchronizationBarrier(0xf);
  return 0;
}

