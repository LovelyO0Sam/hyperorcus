
void FUN_0e075678(void)

{
  char cVar1;
  bool bVar2;
  char cVar3;
  char cVar4;
  int iVar5;
  undefined4 extraout_r1;
  int iVar6;
  uint uVar7;
  int iVar8;
  undefined4 extraout_s0;
  undefined4 extraout_s1;
  undefined8 extraout_d4;
  undefined8 unaff_d14;
  undefined1 auStack_7ffffffe [2147483646];
  
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setThreadModePrivileged(1);
    bVar2 = (bool)isThreadMode();
    if (bVar2) {
      cVar3 = isUsingMainStack();
      setStackMode(cVar3 == '\x01');
    }
  }
  InstructionSynchronizationBarrier(0xf);
  setMainStackPointerLimit(0);
  setProcStackPointerLimit(0);
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setMainStackPointer(uRam0e0756d4);
  }
  FUN_0e088808(uRam0e0756d4);
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setMainStackPointer(uRam0e0756d8);
  }
  FUN_0e07a4d8(uRam0e0756d8);
  *puRam0e0756dc = 0;
  DataSynchronizationBarrier(0xf);
  FUN_0e075708();
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setBasePriority(0x60);
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setProcessStackPointer(iRam0e0756e0 + 0x800);
  }
  cVar3 = isThreadModePrivileged();
  cVar1 = isUsingMainStack();
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setThreadModePrivileged(cVar3 == '\x01');
    bVar2 = (bool)isThreadMode();
    if (bVar2) {
      cVar4 = isUsingMainStack();
      setStackMode(cVar4 == '\x01');
    }
  }
  InstructionSynchronizationBarrier(0xf);
  iVar5 = FUN_0e0758e0((cVar1 != '\x01') << 1 | cVar3 != '\x01' | 2);
  iVar8 = DAT_0e075704;
  if (iVar5 == 0) {
    vcx3(5,2,unaff_d14,extraout_d4,CONCAT44(extraout_s1,extraout_s0),0,0x40,0);
    uVar7 = *(uint *)(DAT_0e075704 + 0x90);
    for (iVar5 = 0; iVar5 < (int)((uVar7 & 0xffff) >> 8); iVar5 = iVar5 + 1) {
      *(int *)(iVar8 + 0x98) = iVar5;
      *(undefined4 *)(iVar8 + 0xa0) = 0;
    }
    return;
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    enableFIQinterrupts(0);
  }
  FUN_0e0756e4(iVar5,extraout_r1,(int)register0x00000054 + 0x200,1);
  iVar8 = DAT_0e075750;
  iVar5 = 0;
  do {
    iVar6 = iVar5 + 0x20;
    iVar5 = iVar5 + 1;
    *(undefined4 *)(iVar8 + iVar6 * 4) = 0xffffffff;
    iVar6 = DAT_0e075750;
  } while (iVar5 != 0x10);
  iVar8 = 0;
  do {
    iVar5 = iVar8 + 0x60;
    iVar8 = iVar8 + 1;
    *(undefined4 *)(iVar6 + iVar5 * 4) = 0xffffffff;
  } while (iVar8 != 0x10);
  enableIRQinterrupts();
  DataSynchronizationBarrier(0xf);
  InstructionSynchronizationBarrier(0xf);
  return;
}

