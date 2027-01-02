
void FUN_0e0736b8(void)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined2 uVar4;
  uint extraout_r1;
  undefined4 unaff_r4;
  undefined4 uVar5;
  
  FUN_0e068e04();
  FUN_0e0693f0();
  iVar3 = iRam0e073704;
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
  FUN_0e0885fc(iRam0e073704,uRam0e073708,0x2d0);
  uVar4 = FUN_0e08059e(iVar3,0xb0,0);
  *(undefined2 *)(iVar3 + 0x2c2) = uVar4;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e0735b8(uRam0e07370c,iVar3,0x2d0);
  FUN_0e073564();
  *(char *)(extraout_r1 >> 0x18) = (char)(extraout_r1 >> 0x18);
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
  uVar4 = FUN_0e08059e(DAT_0e07375c,0x15a,0,0x60,0,unaff_r4,0x2d0,0xe073705);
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

