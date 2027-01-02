
void FUN_0e068e04(void)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  int *piVar5;
  undefined4 uVar6;
  
  uVar6 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar6 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  iVar3 = 0;
  iVar4 = DAT_0e068e50;
  piVar5 = DAT_0e068e54;
  do {
    FUN_0e07ff78(iVar4);
    iVar3 = iVar3 + 1;
    *piVar5 = *piVar5 + 1;
    iVar4 = iVar4 + 0x1c;
    piVar5 = piVar5 + 1;
  } while (iVar3 != 3);
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
  *DAT_0e068e58 = 0;
  *DAT_0e068e5c = 0;
  *DAT_0e068e60 = 0;
  FUN_0e068c18();
  return;
}

