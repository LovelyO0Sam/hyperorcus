
undefined4 FUN_0e088808(undefined4 param_1)

{
  bool bVar1;
  char cVar2;
  int iVar3;
  
  iVar3 = FUN_0e07646c();
  if (iVar3 != 1) {
    return param_1;
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setMainStackPointer(*DAT_0e088854);
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setProcessStackPointer(DAT_0e088854[1]);
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    enableIRQinterrupts((DAT_0e088854[2] & 1) == 1);
  }
  setMainStackPointerLimit(DAT_0e088854[6]);
  setProcStackPointerLimit(DAT_0e088854[7]);
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    enableFIQinterrupts((DAT_0e088854[4] & 1) == 1);
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(DAT_0e088854[5]);
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setThreadModePrivileged((DAT_0e088854[3] & 1) == 0);
    bVar1 = (bool)isThreadMode();
    if (bVar1) {
      cVar2 = isUsingMainStack();
      setStackMode(cVar2 == '\x01');
    }
  }
  InstructionSynchronizationBarrier(0xf);
  return 0;
}

