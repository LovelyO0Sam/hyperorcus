
void FUN_0e0b39d4(void)

{
  bool bVar1;
  uint uVar2;
  undefined2 *puVar3;
  undefined2 uVar4;
  undefined4 uVar5;
  
  puVar3 = DAT_0e0b3a28;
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
  *DAT_0e0b3a28 = 0x10;
  uVar4 = FUN_0e0bd060(puVar3,1,0);
  puVar3[2] = uVar4;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e0b3958(DAT_0e0b3a2c,puVar3,0x10);
  *DAT_0e0b3a30 = *DAT_0e0b3a30 & 0xfffffffe;
  if (*DAT_0e0b3a34 != '\0') {
    FUN_0e0b390c();
  }
  return;
}

