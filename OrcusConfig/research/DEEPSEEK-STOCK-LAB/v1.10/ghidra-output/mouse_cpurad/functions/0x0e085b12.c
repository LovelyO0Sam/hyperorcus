
void FUN_0e085b12(int param_1,int param_2)

{
  char cVar1;
  bool bVar2;
  uint uVar3;
  undefined4 uVar4;
  
  uVar4 = 0;
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    uVar4 = getBasePriority();
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if ((bVar2) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
    setBasePriority(0x60);
  }
  InstructionSynchronizationBarrier(0xf);
  cVar1 = *(char *)(param_1 + 0x6c);
  *(undefined1 *)(param_1 + 0x6c) = 0;
  if (((cVar1 == '\0') || (param_2 == 0)) && ((*(byte *)(param_1 + 0xd) & 0x28) == 0)) {
    if (*(int *)(param_1 + 8) != 0) {
      param_1 = FUN_0e085a6e();
    }
    *(byte *)(param_1 + 0xd) = *(byte *)(param_1 + 0xd) & 0xfb;
    FUN_0e07dd34();
  }
  bVar2 = (bool)isCurrentModePrivileged();
  if (bVar2) {
    setBasePriority(uVar4);
  }
  InstructionSynchronizationBarrier(0xf);
  return;
}

