
undefined4 FUN_0e08b810(int param_1)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  byte bVar5;
  undefined4 uVar6;
  
  iVar3 = DAT_0e08b860;
  iVar4 = param_1 * 0x280 + DAT_0e08b860;
  if (*(char *)(iVar4 + 1) == '\0') {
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
    bVar5 = *(char *)(iVar4 + 3) + 1;
    if (*(byte *)(iVar4 + 4) <= bVar5) {
      bVar5 = 0;
    }
    *(byte *)(iVar4 + 3) = bVar5;
    if (*(byte *)(iVar4 + 2) == bVar5) {
      *(undefined1 *)(iVar4 + 1) = 1;
    }
    *(undefined1 *)(iVar3 + param_1 * 0x280) = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar6);
    }
    InstructionSynchronizationBarrier(0xf);
    uVar6 = 1;
  }
  else {
    uVar6 = 0;
  }
  return uVar6;
}

