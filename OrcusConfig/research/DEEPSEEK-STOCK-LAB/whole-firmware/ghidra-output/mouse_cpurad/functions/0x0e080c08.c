
uint FUN_0e080c08(int param_1,int param_2)

{
  ushort uVar1;
  bool bVar2;
  int iVar3;
  uint uVar4;
  undefined4 uVar5;
  
  if ((param_1 == 0) || (param_2 == 0)) {
    uVar4 = 0xffffffea;
  }
  else {
    uVar5 = 0;
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      uVar5 = getBasePriority();
    }
    bVar2 = (bool)isCurrentModePrivileged();
    if ((bVar2) && (uVar4 = getBasePriority(), uVar4 == 0 || 0x60 < uVar4)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    uVar1 = *(ushort *)(param_1 + 0x18);
    iVar3 = FUN_0e0809b6();
    if (iVar3 == 0) {
      uVar4 = 0xffffff88;
    }
    else {
      uVar4 = uVar1 & 7;
    }
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      setBasePriority(uVar5);
    }
    InstructionSynchronizationBarrier(0xf);
  }
  return uVar4;
}

