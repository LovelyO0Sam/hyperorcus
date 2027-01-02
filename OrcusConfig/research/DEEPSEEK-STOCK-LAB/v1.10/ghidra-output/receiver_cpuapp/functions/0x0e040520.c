
uint FUN_0e040520(int param_1,int param_2)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  
  iVar4 = DAT_0e04058c;
  if (param_1 == 0 && param_2 == 0) {
    FUN_0e040498();
  }
  else {
    uVar5 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar5 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x20 < uVar2)) {
      setBasePriority(0x20);
    }
    InstructionSynchronizationBarrier(0xf);
    *DAT_0e040590 = *(undefined4 *)(DAT_0e04058c + 8);
    FUN_0e040058();
    iVar3 = FUN_0e040944(*(int *)(iVar4 + 8) + 0x18,DAT_0e040594,param_1,param_2);
    *(byte *)(*(int *)(iVar4 + 8) + 0xd) = *(byte *)(*(int *)(iVar4 + 8) + 0xd) | 4;
    FUN_0e03ffa0(uVar5);
    if (*(int *)(*(int *)(iVar4 + 8) + 0x2c) == -0x80000000 &&
        *(int *)(*(int *)(iVar4 + 8) + 0x28) == 0) {
      iVar4 = FUN_0e042eb4();
      return iVar3 - iVar4 & ~(iVar3 - iVar4 >> 0x1f);
    }
  }
  return 0;
}

