
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e075650(void)

{
  char cVar1;
  bool bVar2;
  char cVar3;
  char cVar4;
  int iVar5;
  int iVar6;
  uint uVar7;
  undefined4 extraout_s0;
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
    setMainStackPointer(uRam0e0756ac);
  }
  FUN_0e08879c(uRam0e0756ac);
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setMainStackPointer(uRam0e0756b0);
  }
  FUN_0e07a4a0(uRam0e0756b0);
  *puRam0e0756b4 = 0;
  DataSynchronizationBarrier(0xf);
  FUN_0e0756e0();
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setBasePriority(0x60);
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setProcessStackPointer(iRam0e0756b8 + 0x800);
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
  iVar6 = FUN_0e0758b8((cVar1 != '\x01') << 1 | cVar3 != '\x01' | 2);
  iVar5 = DAT_0e0756dc;
  if (iVar6 != 0) {
                    /* WARNING: Bad instruction - Truncating control flow here */
    halt_baddata();
  }
  vcx3(5,2,unaff_d14,extraout_d4,CONCAT44(extraout_s1,extraout_s0),0,0x40,0);
  uVar7 = *(uint *)(DAT_0e0756dc + 0x90);
  for (iVar6 = 0; iVar6 < (int)((uVar7 & 0xffff) >> 8); iVar6 = iVar6 + 1) {
    *(int *)(iVar5 + 0x98) = iVar6;
    *(undefined4 *)(iVar5 + 0xa0) = 0;
  }
  return;
}

