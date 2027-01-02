
void FUN_0e07364c(void)

{
  bool bVar1;
  uint uVar2;
  undefined2 *puVar3;
  undefined2 uVar4;
  undefined4 uVar5;
  
  puVar3 = DAT_0e0736a8;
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
  *DAT_0e0736a8 = 0x2d0;
  uVar4 = FUN_0e08059e(puVar3,0xb0,0);
  puVar3[0x161] = uVar4;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e0735b8(DAT_0e0736ac,puVar3,0x2d0);
  FUN_0e0693f0();
  *DAT_0e0736b0 = *DAT_0e0736b0 & 0xfffffffe;
  if (*DAT_0e0736b4 != '\0') {
    FUN_0e073564();
  }
  return;
}

