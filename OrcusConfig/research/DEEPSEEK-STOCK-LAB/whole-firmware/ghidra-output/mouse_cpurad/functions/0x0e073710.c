
void FUN_0e073710(void)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined2 uVar4;
  undefined4 in_r3;
  undefined4 uVar5;
  
  iVar3 = DAT_0e07375c;
  uVar5 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar5 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  uVar4 = FUN_0e08059e(DAT_0e07375c,0x15a,0,0x60,in_r3);
  *(undefined2 *)(iVar3 + 0x56a) = uVar4;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e0735b8(0x1a8000,iVar3,0x570);
  *DAT_0e073760 = *DAT_0e073760 & 0xfffffff7;
  return;
}

