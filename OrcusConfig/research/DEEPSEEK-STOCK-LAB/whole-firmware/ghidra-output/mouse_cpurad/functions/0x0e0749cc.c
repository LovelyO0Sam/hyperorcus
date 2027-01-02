
int FUN_0e0749cc(undefined4 param_1,undefined4 param_2,int param_3)

{
  bool bVar1;
  uint uVar2;
  int iVar3;
  undefined4 uVar4;
  
  iVar3 = FUN_0e08592e(DAT_0e0749d8,param_3 + 0x28);
  if (0 < iVar3) {
    uVar4 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar4 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    FUN_0e07e0f8(uVar4);
  }
  return iVar3;
}

