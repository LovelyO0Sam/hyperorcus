
void FUN_0e076148(void)

{
  bool bVar1;
  undefined4 *puVar2;
  undefined4 *puVar3;
  
  puVar3 = DAT_0e076194;
  puVar2 = DAT_0e076190;
  *DAT_0e076190 = 1;
  *puVar3 = 1;
  do {
    do {
    } while ((int)(puVar2[0x100] << 0x1f) < 0);
  } while ((puVar3[0x100] & 1) != 0);
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(0);
  }
  InstructionSynchronizationBarrier(0xf);
  DataSynchronizationBarrier(0xf);
  WaitForInterrupt();
  puVar3[1] = 1;
  puVar2[1] = 1;
  do {
    do {
    } while ((int)(DAT_0e076190[0x100] << 0x1f) < 0);
  } while ((int)(DAT_0e076194[0x100] << 0x1f) < 0);
  return;
}

