
void FUN_0e07e180(void)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  int *piVar5;
  undefined4 uVar6;
  
  iVar3 = DAT_0e07e1e4;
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
  iVar4 = *(int *)(DAT_0e07e1e4 + 8);
  *(char *)(iVar4 + 0xf) = *(char *)(iVar4 + 0xf) + '\x01';
  piVar5 = *(int **)(iVar3 + 0x1c);
  if ((piVar5 == (int *)(iVar3 + 0x1c)) || (piVar5 == (int *)0x0)) {
    piVar5 = *(int **)(iVar3 + 0xc);
  }
  if ((((*(byte *)(iVar4 + 0xd) & 0x1f) != 0) || (*(ushort *)(iVar4 + 0xe) < 0x80)) ||
     (*(int *)((int)piVar5 + 0x18) != 0)) {
    if ((int *)iVar4 != piVar5) {
      FUN_0e07e560(piVar5);
    }
    iVar4 = (int)piVar5;
  }
  *(int *)(iVar3 + 0x18) = iVar4;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar6);
  }
  InstructionSynchronizationBarrier(0xf);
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
  FUN_0e07e130(uVar6);
  return;
}

