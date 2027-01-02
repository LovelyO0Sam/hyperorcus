
void FUN_0e0c234c(void)

{
  bool bVar1;
  undefined4 unaff_r5;
  
  FUN_0e0c21b4();
  FUN_0e0c21e0();
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(unaff_r5);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

