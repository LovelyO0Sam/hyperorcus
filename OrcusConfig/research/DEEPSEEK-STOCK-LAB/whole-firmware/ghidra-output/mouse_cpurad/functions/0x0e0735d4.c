
void FUN_0e0735d4(void)

{
  bool bVar1;
  uint uVar2;
  undefined2 *puVar3;
  undefined2 uVar4;
  undefined4 uVar5;
  
  puVar3 = DAT_0e073638;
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
  *DAT_0e073638 = 0x50;
  uVar4 = FUN_0e08059e(puVar3,0x11,0);
  puVar3[0x23] = uVar4;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e0735b8(0x1a6000,puVar3,0x50);
  *DAT_0e07363c = *DAT_0e07363c & 0xfffffffd;
  if (*DAT_0e073640 != '\0') {
    *(uint *)(DAT_0e073648 + 0xfec) = *DAT_0e073644 | 0xa500;
    FUN_0e073564();
  }
  return;
}

