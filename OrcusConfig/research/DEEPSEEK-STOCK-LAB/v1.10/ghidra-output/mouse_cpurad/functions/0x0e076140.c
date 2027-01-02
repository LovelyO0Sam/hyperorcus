
undefined4 FUN_0e076140(void)

{
  bool bVar1;
  int iVar2;
  
  iVar2 = DAT_0e07616c;
  *(undefined4 *)(DAT_0e07616c + 0x4a4) = 0x10;
  *(undefined4 *)(iVar2 + 0x4c0) = 1;
  FUN_0e076114();
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(0);
  }
  InstructionSynchronizationBarrier(0xf);
  DataSynchronizationBarrier(0xf);
  WaitForInterrupt();
  return 0xfffffff0;
}

