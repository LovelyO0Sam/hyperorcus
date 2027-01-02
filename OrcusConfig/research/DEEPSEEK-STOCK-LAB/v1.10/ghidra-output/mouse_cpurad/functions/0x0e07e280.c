
uint FUN_0e07e280(int param_1,int param_2)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  
  iVar4 = DAT_0e07e2ec;
  if (param_1 == 0 && param_2 == 0) {
    FUN_0e07e1f8();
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
    *DAT_0e07e2f0 = *(undefined4 *)(DAT_0e07e2ec + 8);
    FUN_0e07ddb8();
    iVar3 = FUN_0e07e6a8(*(int *)(iVar4 + 8) + 0x18,DAT_0e07e2f4,param_1,param_2);
    *(byte *)(*(int *)(iVar4 + 8) + 0xd) = *(byte *)(*(int *)(iVar4 + 8) + 0xd) | 4;
    FUN_0e07dd00(uVar5);
    if (*(int *)(*(int *)(iVar4 + 8) + 0x2c) == -0x80000000 &&
        *(int *)(*(int *)(iVar4 + 8) + 0x28) == 0) {
      iVar4 = FUN_0e085d06();
      return iVar3 - iVar4 & ~(iVar3 - iVar4 >> 0x1f);
    }
  }
  return 0;
}

