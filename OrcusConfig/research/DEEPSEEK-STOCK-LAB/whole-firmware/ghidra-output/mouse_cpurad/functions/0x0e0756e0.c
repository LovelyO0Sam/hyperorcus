
void FUN_0e0756e0(void)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  
  disableIRQinterrupts();
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    enableFIQinterrupts(0);
  }
  FUN_0e0756bc();
  iVar4 = DAT_0e075728;
  iVar3 = 0;
  do {
    iVar2 = iVar3 + 0x20;
    iVar3 = iVar3 + 1;
    *(undefined4 *)(iVar4 + iVar2 * 4) = 0xffffffff;
    iVar2 = DAT_0e075728;
  } while (iVar3 != 0x10);
  iVar4 = 0;
  do {
    iVar3 = iVar4 + 0x60;
    iVar4 = iVar4 + 1;
    *(undefined4 *)(iVar2 + iVar3 * 4) = 0xffffffff;
  } while (iVar4 != 0x10);
  enableIRQinterrupts();
  DataSynchronizationBarrier(0xf);
  InstructionSynchronizationBarrier(0xf);
  return;
}

