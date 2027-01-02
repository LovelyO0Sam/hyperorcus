
void FUN_0e0b86a8(int param_1,undefined4 param_2,undefined4 param_3)

{
  bool bVar1;
  int iVar2;
  uint uVar3;
  
  iVar2 = DAT_0e0b86e0;
  uVar3 = 0;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    uVar3 = isIRQinterruptsEnabled();
  }
  disableIRQinterrupts();
  if (*(short *)(param_1 + 0x5c) == 0) {
    *(undefined4 *)(DAT_0e0b86e0 + 0x120) = 0;
    FUN_0e0b5fbc(param_1 + 0x58,1,param_3,*(undefined4 *)(iVar2 + 0x120));
    *(undefined4 *)(iVar2 + 0x50) = 1;
  }
  *(short *)(param_1 + 0x5c) = *(short *)(param_1 + 0x5c) + 1;
  bVar1 = (bool)isCurrentModePrivileged();
  if (bVar1) {
    enableIRQinterrupts((uVar3 & 1) == 1);
  }
  return;
}

