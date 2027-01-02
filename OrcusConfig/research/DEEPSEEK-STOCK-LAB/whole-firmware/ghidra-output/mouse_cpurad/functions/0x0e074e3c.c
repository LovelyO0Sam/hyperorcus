
undefined8 FUN_0e074e3c(void)

{
  bool bVar1;
  int iVar2;
  uint uVar3;
  int iVar4;
  undefined4 uVar5;
  undefined8 uVar6;
  
  uVar5 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar5 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  iVar2 = *DAT_0e074e78;
  if (iVar2 == 0) {
    iVar2 = -1;
  }
  else {
    uVar3 = *(uint *)(iVar2 + 8);
    iVar4 = *(int *)(iVar2 + 0xc);
    uVar6 = thunk_FUN_0e07e850();
    iVar2 = uVar3 - (uint)uVar6;
    iVar4 = (iVar4 - (int)((ulonglong)uVar6 >> 0x20)) - (uint)(uVar3 < (uint)uVar6);
    if (-1 < iVar4) goto LAB_0e074e68;
    iVar2 = 0;
  }
  iVar4 = iVar2;
LAB_0e074e68:
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  return CONCAT44(iVar4,iVar2);
}

