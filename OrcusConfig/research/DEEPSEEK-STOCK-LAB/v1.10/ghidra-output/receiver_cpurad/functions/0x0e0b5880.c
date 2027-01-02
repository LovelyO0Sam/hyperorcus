
void FUN_0e0b5880(void)

{
  bool bVar1;
  uint uVar2;
  
  uVar2 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar2 = getCurrentExceptionNumber();
    uVar2 = uVar2 & 0x1ff;
  }
  (**(code **)(DAT_0e0b58a0 + (uVar2 - 0x10) * 8 + 4))
            (*(undefined4 *)(DAT_0e0b58a0 + (uVar2 - 0x10) * 8));
  FUN_0e0b52cc();
  return;
}

