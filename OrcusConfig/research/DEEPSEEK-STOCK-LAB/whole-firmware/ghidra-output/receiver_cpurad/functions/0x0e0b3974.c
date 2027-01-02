
void FUN_0e0b3974(void)

{
  bool bVar1;
  uint uVar2;
  undefined2 *puVar3;
  undefined2 uVar4;
  undefined4 uVar5;
  
  puVar3 = DAT_0e0b39c8;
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
  *DAT_0e0b39c8 = 0x60;
  uVar4 = FUN_0e0bd060(puVar3,0x14,0);
  puVar3[0x28] = uVar4;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e0b3958(0x116000,puVar3,0x60);
  *DAT_0e0b39cc = *DAT_0e0b39cc & 0xfffffffd;
  if (*DAT_0e0b39d0 != '\0') {
    FUN_0e0b390c();
  }
  return;
}

