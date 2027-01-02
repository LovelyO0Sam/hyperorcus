
void FUN_0e0735fc(void)

{
  bool bVar1;
  uint uVar2;
  undefined2 *puVar3;
  undefined2 uVar4;
  undefined4 uVar5;
  
  puVar3 = DAT_0e073660;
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
  *DAT_0e073660 = 0x50;
  uVar4 = FUN_0e08060a(puVar3,0x11,0);
  puVar3[0x23] = uVar4;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar5);
  }
  InstructionSynchronizationBarrier(0xf);
  FUN_0e0735e0(0x1a6000,puVar3,0x50);
  *DAT_0e073664 = *DAT_0e073664 & 0xfffffffd;
  if (*DAT_0e073668 != '\0') {
    *(uint *)(DAT_0e073670 + 0xfec) = *DAT_0e07366c | 0xa500;
    FUN_0e07358c();
  }
  return;
}

