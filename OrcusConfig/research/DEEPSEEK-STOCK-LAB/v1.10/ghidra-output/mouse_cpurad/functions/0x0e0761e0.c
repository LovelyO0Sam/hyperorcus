
void FUN_0e0761e0(int param_1,int param_2)

{
  bool bVar1;
  int iVar2;
  
  if (param_1 == 2) {
    disableIRQinterrupts();
    FUN_0e08131c();
    iVar2 = DAT_0e0762bc;
    if (param_2 == 1) {
      FUN_0e076538(DAT_0e0762c0,0x10);
      *(uint *)(iVar2 + 0x508) = *(uint *)(iVar2 + 0x508) | 0xc0;
      *(uint *)(iVar2 + 0x518) = *(uint *)(iVar2 + 0x518) | 0xc0;
      *(uint *)(iVar2 + 0x50c) = *(uint *)(iVar2 + 0x50c) | 0xc0;
      *(uint *)(iVar2 + 0x51c) = *(uint *)(iVar2 + 0x51c) | 0xc0;
      FUN_0e076170();
      *(uint *)(iVar2 + 0x508) = *(uint *)(iVar2 + 0x508) & 0xffffff3f;
      *(uint *)(iVar2 + 0x518) = *(uint *)(iVar2 + 0x518) & 0xffffff3f;
      *(uint *)(iVar2 + 0x50c) = *(uint *)(iVar2 + 0x50c) & 0xffffff3f;
      *(uint *)(iVar2 + 0x51c) = *(uint *)(iVar2 + 0x51c) & 0xffffff3f;
    }
    else if (param_2 == 2) {
      FUN_0e076114();
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(0);
      }
      InstructionSynchronizationBarrier(0xf);
      DataSynchronizationBarrier(0xf);
      WaitForInterrupt();
      FUN_0e0761c0();
    }
    else {
      if (param_2 != 0) goto LAB_0e076280;
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(0);
      }
      InstructionSynchronizationBarrier(0xf);
      DataSynchronizationBarrier(0xf);
      WaitForInterrupt();
    }
  }
  else {
    if (param_1 != 4) {
      FUN_0e08137e();
      return;
    }
    disableIRQinterrupts();
    FUN_0e08131c();
    FUN_0e0762c8(DAT_0e0762c4);
  }
  FUN_0e0764b8(DAT_0e0762c0,0x10);
LAB_0e076280:
  FUN_0e08131e();
  enableIRQinterrupts();
  return;
}

