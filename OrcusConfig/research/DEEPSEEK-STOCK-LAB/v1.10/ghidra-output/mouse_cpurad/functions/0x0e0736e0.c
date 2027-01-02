
void FUN_0e0736e0(void)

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
  iVar3 = iRam0e07372c;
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
  FUN_0e088668(iRam0e07372c,uRam0e073730,0x2d0);
  uVar4 = FUN_0e08060a(iVar3,0xb0,0);
  *(undefined2 *)(iVar3 + 0x2c2) = uVar4;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e0735e0(uRam0e073734,iVar3,0x2d0);
  FUN_0e07358c();
  *(char *)(extraout_r1 >> 0x18) = (char)(extraout_r1 >> 0x18);
  iVar3 = DAT_0e073784;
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
  uVar4 = FUN_0e08060a(DAT_0e073784,0x15a,0,0x60,0,unaff_r4,0x2d0,0xe07372d);
  *(undefined2 *)(iVar3 + 0x56a) = uVar4;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e0735e0(0x1a8000,iVar3,0x570);
  *DAT_0e073788 = *DAT_0e073788 & 0xfffffff7;
  return;
}

