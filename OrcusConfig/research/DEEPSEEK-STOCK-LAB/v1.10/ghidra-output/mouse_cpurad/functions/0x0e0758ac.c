
void FUN_0e0758ac(void)

{
  uint uVar1;
  
  uVar1 = DAT_0e0758d4;
  thunk_FUN_0e088668(DAT_0e0758d4,DAT_0e0758d0,DAT_0e0758d8 - DAT_0e0758d0);
  *(uint *)(DAT_0e0758dc + 8) = uVar1 & 0xffffff80;
  DataSynchronizationBarrier(0xf);
  InstructionSynchronizationBarrier(0xf);
  return;
}

