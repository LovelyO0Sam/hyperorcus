
void FUN_0e0be5f8(void)

{
  bool bVar1;
  int iVar2;
  
  disableIRQinterrupts();
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(0);
  }
  InstructionSynchronizationBarrier(0xf);
  iVar2 = FUN_0e0be782();
  if (iVar2 != 0) {
    DataSynchronizationBarrier(0xf);
    WaitForInterrupt();
  }
  enableIRQinterrupts();
  InstructionSynchronizationBarrier(0xf);
  return;
}

