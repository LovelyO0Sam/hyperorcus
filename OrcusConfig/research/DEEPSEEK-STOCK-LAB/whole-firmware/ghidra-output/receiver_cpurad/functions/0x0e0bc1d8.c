
uint FUN_0e0bc1d8(int param_1,int param_2)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  
  iVar4 = DAT_0e0bc244;
  if (param_1 == 0 && param_2 == 0) {
    FUN_0e0bc150();
  }
  else {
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
    *DAT_0e0bc248 = *(undefined4 *)(DAT_0e0bc244 + 8);
    FUN_0e0bbd10();
    iVar3 = FUN_0e0bc600(*(int *)(iVar4 + 8) + 0x18,DAT_0e0bc24c,param_1,param_2);
    *(byte *)(*(int *)(iVar4 + 8) + 0xd) = *(byte *)(*(int *)(iVar4 + 8) + 0xd) | 4;
    FUN_0e0bbc58(uVar5);
    if (*(int *)(*(int *)(iVar4 + 8) + 0x2c) == -0x80000000 &&
        *(int *)(*(int *)(iVar4 + 8) + 0x28) == 0) {
      iVar4 = FUN_0e0c25f8();
      return iVar3 - iVar4 & ~(iVar3 - iVar4 >> 0x1f);
    }
  }
  return 0;
}

