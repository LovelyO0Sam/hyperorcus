
void FUN_0e0761b8(int param_1,int param_2)

{
  bool bVar1;
  int iVar2;
  
  if (param_1 == 2) {
    disableIRQinterrupts();
    FUN_0e0812b0();
    iVar2 = DAT_0e076294;
    if (param_2 == 1) {
      FUN_0e076510(DAT_0e076298,0x10);
      *(uint *)(iVar2 + 0x508) = *(uint *)(iVar2 + 0x508) | 0xc0;
      *(uint *)(iVar2 + 0x518) = *(uint *)(iVar2 + 0x518) | 0xc0;
      *(uint *)(iVar2 + 0x50c) = *(uint *)(iVar2 + 0x50c) | 0xc0;
      *(uint *)(iVar2 + 0x51c) = *(uint *)(iVar2 + 0x51c) | 0xc0;
      FUN_0e076148();
      *(uint *)(iVar2 + 0x508) = *(uint *)(iVar2 + 0x508) & 0xffffff3f;
      *(uint *)(iVar2 + 0x518) = *(uint *)(iVar2 + 0x518) & 0xffffff3f;
      *(uint *)(iVar2 + 0x50c) = *(uint *)(iVar2 + 0x50c) & 0xffffff3f;
      *(uint *)(iVar2 + 0x51c) = *(uint *)(iVar2 + 0x51c) & 0xffffff3f;
    }
    else if (param_2 == 2) {
      FUN_0e0760ec();
      bVar1 = (bool)isCurrentModePrivileged();
      if (bVar1) {
        setBasePriority(0);
      }
      InstructionSynchronizationBarrier(0xf);
      DataSynchronizationBarrier(0xf);
      WaitForInterrupt();
      FUN_0e076198();
    }
    else {
      if (param_2 != 0) goto LAB_0e076258;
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
      FUN_0e081312();
      return;
    }
    disableIRQinterrupts();
    FUN_0e0812b0();
    FUN_0e0762a0(DAT_0e07629c);
  }
  FUN_0e076490(DAT_0e076298,0x10);
LAB_0e076258:
  FUN_0e0812b2();
  enableIRQinterrupts();
  return;
}

