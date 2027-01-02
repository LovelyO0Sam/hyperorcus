
void FUN_0e0b5780(void)

{
  uint uVar1;
  
  uVar1 = DAT_0e0b57a8;
  thunk_FUN_0e0c27fa(DAT_0e0b57a8,DAT_0e0b57a4,DAT_0e0b57ac - DAT_0e0b57a4);
  *(uint *)(DAT_0e0b57b0 + 8) = uVar1 & 0xffffff80;
  DataSynchronizationBarrier(0xf);
  InstructionSynchronizationBarrier(0xf);
  return;
}

