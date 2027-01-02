
undefined4 FUN_0e084e82(void)

{
  bool bVar1;
  int iVar2;
  undefined4 uVar3;
  
  iVar2 = FUN_0e084e7e();
  uVar3 = 0;
  if (iVar2 != 0) {
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(0);
    }
    InstructionSynchronizationBarrier(0xf);
    software_interrupt(2);
    uVar3 = 0xfffffffb;
  }
  return uVar3;
}

