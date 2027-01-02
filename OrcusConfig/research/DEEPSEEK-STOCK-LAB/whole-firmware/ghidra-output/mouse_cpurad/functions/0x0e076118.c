
undefined4 FUN_0e076118(void)

{
  bool bVar1;
  int iVar2;
  
  iVar2 = DAT_0e076144;
  *(undefined4 *)(DAT_0e076144 + 0x4a4) = 0x10;
  *(undefined4 *)(iVar2 + 0x4c0) = 1;
  FUN_0e0760ec();
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(0);
  }
  InstructionSynchronizationBarrier(0xf);
  DataSynchronizationBarrier(0xf);
  WaitForInterrupt();
  return 0xfffffff0;
}

