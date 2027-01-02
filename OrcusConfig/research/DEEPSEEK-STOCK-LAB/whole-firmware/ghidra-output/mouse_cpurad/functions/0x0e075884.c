
void FUN_0e075884(void)

{
  uint uVar1;
  
  uVar1 = DAT_0e0758ac;
  thunk_FUN_0e0885fc(DAT_0e0758ac,DAT_0e0758a8,DAT_0e0758b0 - DAT_0e0758a8);
  *(uint *)(DAT_0e0758b4 + 8) = uVar1 & 0xffffff80;
  DataSynchronizationBarrier(0xf);
  InstructionSynchronizationBarrier(0xf);
  return;
}

