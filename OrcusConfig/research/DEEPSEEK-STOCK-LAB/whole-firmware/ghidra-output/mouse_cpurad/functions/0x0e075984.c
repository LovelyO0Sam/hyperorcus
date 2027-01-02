
void FUN_0e075984(void)

{
  bool bVar1;
  uint uVar2;
  undefined4 uVar3;
  
  uVar3 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar3 = getBasePriority();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  if (*(int *)(DAT_0e0759c8 + 0x14) != 0) {
    *(undefined4 *)(DAT_0e0759c8 + 0x14) = 0;
    FUN_0e074d24();
  }
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    setBasePriority(uVar3);
  }
  InstructionSynchronizationBarrier(0xf);
  uVar2 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar2 = getCurrentExceptionNumber();
    uVar2 = uVar2 & 0x1ff;
  }
  (**(code **)(DAT_0e0759cc + (uVar2 - 0x10) * 8 + 4))
            (*(undefined4 *)(DAT_0e0759cc + (uVar2 - 0x10) * 8));
  FUN_0e075398();
  return;
}

