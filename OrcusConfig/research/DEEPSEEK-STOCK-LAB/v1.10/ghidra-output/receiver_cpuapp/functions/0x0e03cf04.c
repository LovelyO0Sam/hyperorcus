
void FUN_0e03cf04(void)

{
  *(uint *)(DAT_0e03cf1c + 8) = DAT_0e03cf18 & 0xffffff80;
  DataSynchronizationBarrier(0xf);
  InstructionSynchronizationBarrier(0xf);
  return;
}

