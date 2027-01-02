
void FUN_0e0b86e4(int param_1)

{
  short sVar1;
  bool bVar2;
  uint uVar3;
  
  uVar3 = 0;
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    uVar3 = isIRQinterruptsEnabled();
  }
  disableIRQinterrupts();
  sVar1 = *(short *)(param_1 + 0x5c);
  if ((sVar1 != 0) && (*(short *)(param_1 + 0x5c) = sVar1 + -1, sVar1 == 1)) {
    *(undefined4 *)(DAT_0e0b8714 + 0x54) = 1;
    FUN_0e0b603c(param_1 + 0x58);
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    enableIRQinterrupts((uVar3 & 1) == 1);
  }
  return;
}

