
void FUN_0e0b5584(void)

{
  char cVar1;
  bool bVar2;
  char cVar3;
  char cVar4;
  int iVar5;
  uint uVar6;
  int iVar7;
  undefined4 uVar8;
  undefined4 extraout_s1;
  undefined8 extraout_d4;
  undefined8 unaff_d14;
  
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
    setMainStackPointer(uRam0e0b55d8);
  }
  FUN_0e0b9310(uRam0e0b55d8);
  *puRam0e0b55dc = 0;
  DataSynchronizationBarrier(0xf);
  FUN_0e0b5608();
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setBasePriority(0x60);
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setProcessStackPointer(iRam0e0b55e0 + 0x800);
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
  uVar8 = FUN_0e0b57b4((cVar1 != '\x01') << 1 | cVar3 != '\x01' | 2);
  iVar5 = DAT_0e0b5604;
  vcx3(5,2,unaff_d14,extraout_d4,CONCAT44(extraout_s1,uVar8),0,0x40,0);
  uVar6 = *(uint *)(DAT_0e0b5604 + 0x90);
  for (iVar7 = 0; iVar7 < (int)((uVar6 & 0xffff) >> 8); iVar7 = iVar7 + 1) {
    *(int *)(iVar5 + 0x98) = iVar7;
    *(undefined4 *)(iVar5 + 0xa0) = 0;
  }
  return;
}

